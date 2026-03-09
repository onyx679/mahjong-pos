from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
import time

from app.database import get_db
from app.models.order import Order
from app.models.payment import Payment
from app.models.member import Member
from app.models.member_transaction import MemberTransaction
from app.schemas.payment import PaymentRequest
from app.utils.barcode import detect_payment_type
from app.services.alipay_service import alipay_service
from app.services.wechat_service import wechat_service

router = APIRouter()

SUPPORTED_PAYMENT_METHODS = {"cash", "wechat", "alipay", "member_balance"}
THIRD_PARTY_METHODS = {"wechat", "alipay"}


def _as_float(value) -> float:
    return float(value or 0)


@router.post("/pay")
def process_payment(req: PaymentRequest, db: Session = Depends(get_db)):
    """处理一笔支付请求（B扫C 或 现金/余额）"""
    order = db.query(Order).filter(Order.id == req.order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")

    order_pay_amount = _as_float(order.pay_amount)
    paid_sum = _as_float(
        db.query(func.sum(Payment.amount)).filter(
            Payment.order_id == order.id,
            Payment.status == "success"
        ).scalar()
    )

    # 兼容历史状态不一致：以支付流水汇总为准。
    if paid_sum >= order_pay_amount:
        if order.status != "paid":
            order.status = "paid"
            db.commit()
        return {
            "message": "订单已全额支付",
            "order_id": order.id,
            "payment_method": None,
            "amount": 0,
            "paid_amount": paid_sum,
            "remaining_amount": 0,
            "is_completed": True
        }

    payment_method = (req.payment_method or "").strip()
    auth_code = (req.auth_code or "").strip()

    # 有付款码时自动识别支付类型。
    if auth_code:
        detected = detect_payment_type(auth_code)
        if detected == "unknown":
            raise HTTPException(status_code=400, detail="无法识别的付款码类型")
        payment_method = detected

    if not payment_method:
        raise HTTPException(status_code=400, detail="请提供 payment_method 或有效付款码")
    if payment_method not in SUPPORTED_PAYMENT_METHODS:
        raise HTTPException(status_code=400, detail=f"不支持的支付方式: {payment_method}")
    if payment_method in THIRD_PARTY_METHODS and not auth_code:
        raise HTTPException(status_code=400, detail=f"{payment_method} 支付必须提供 auth_code")

    remaining_before = max(order_pay_amount - paid_sum, 0)
    if req.amount > remaining_before:
        raise HTTPException(
            status_code=400,
            detail=f"支付金额超出待付金额，待付: {remaining_before:.2f}"
        )

    trade_no = ""

    if payment_method == "wechat":
        res = wechat_service.pay_with_auth_code(
            out_trade_no=f"{order.order_no}_{int(time.time())}",
            auth_code=auth_code,
            total_amount=req.amount,
            description=f"收银订单:{order.order_no}"
        )
        if res["status"] != "success":
            raise HTTPException(status_code=400, detail=res["msg"])
        trade_no = res["trade_no"]

    elif payment_method == "alipay":
        res = alipay_service.pay_with_auth_code(
            out_trade_no=f"{order.order_no}_{int(time.time())}",
            auth_code=auth_code,
            total_amount=req.amount,
            subject=f"收银订单:{order.order_no}"
        )
        if res["status"] != "success":
            raise HTTPException(status_code=400, detail=res["msg"])
        trade_no = res["trade_no"]

    elif payment_method == "member_balance":
        if not order.member_id:
            raise HTTPException(status_code=400, detail="非会员无法使用余额支付")
        member = db.query(Member).filter(Member.id == order.member_id).first()
        if not member:
            raise HTTPException(status_code=404, detail="会员不存在")
        if _as_float(member.balance) < req.amount:
            raise HTTPException(status_code=400, detail=f"余额不足 (余额: {member.balance})")

        member.balance = _as_float(member.balance) - req.amount
        member.total_consume = _as_float(member.total_consume) + req.amount
        db.add(MemberTransaction(
            member_id=member.id,
            type="consume",
            amount=req.amount,
            balance_after=member.balance,
            order_id=order.id,
            payment_method="member_balance",
            remark=f"支付订单:{order.order_no}"
        ))

    # cash 为店内手工记账，不需要第三方调用。

    pay_record = Payment(
        order_id=order.id,
        payment_method=payment_method,
        amount=req.amount,
        trade_no=trade_no,
        auth_code=auth_code,
        status="success"
    )
    db.add(pay_record)
    db.flush()

    paid_sum_after = _as_float(
        db.query(func.sum(Payment.amount)).filter(
            Payment.order_id == order.id,
            Payment.status == "success"
        ).scalar()
    )
    remaining_after = max(order_pay_amount - paid_sum_after, 0)
    is_completed = remaining_after <= 0

    if is_completed:
        order.status = "paid"

    db.commit()
    return {
        "message": "支付成功",
        "order_id": order.id,
        "payment_method": payment_method,
        "amount": req.amount,
        "paid_amount": paid_sum_after,
        "remaining_amount": remaining_after,
        "is_completed": is_completed
    }
