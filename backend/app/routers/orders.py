from typing import List
import time
import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.product import Product
from app.models.member import Member
from app.models.table_session import TableSession
from app.models.table_consumption import TableConsumption
from app.schemas.order import OrderCreate, OrderOut

router = APIRouter()

def generate_order_no(prefix="R"):
    """生成订单号: 前缀 + 年月日时分秒 + 4位随机数字"""
    return f"{prefix}{time.strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:4].upper()}"

@router.get("/", response_model=List[OrderOut])
def get_orders(date: str = None, status: str = None, keyword: str = None, db: Session = Depends(get_db)):
    """获取订单列表"""
    query = db.query(Order)
    if status:
        query = query.filter(Order.status == status)
    if keyword:
        query = query.filter((Order.order_no.like(f"%{keyword}%")) | (Order.member_phone.like(f"%{keyword}%")))
    
    # 因为要嵌套返回 items, 这里采用 eager load 或简单遍历 (简化起见暂用遍历查)
    orders = query.order_by(Order.created_at.desc()).limit(100).all()
    
    result = []
    for order in orders:
        order_dict = order.__dict__.copy()
        items = db.query(OrderItem).filter(OrderItem.order_id == order.id).all()
        order_dict["items"] = items
        result.append(order_dict)
        
    return result

@router.post("/retail", response_model=OrderOut)
def create_retail_order(order_in: OrderCreate, db: Session = Depends(get_db)):
    """创建零售结账订单（前台直接扫码购买）"""
    if not order_in.items:
        raise HTTPException(status_code=400, detail="订单不能为空")

    member = None
    member_phone = order_in.member_phone
    discount = 1.0
    if order_in.member_id:
        member = db.query(Member).filter(Member.id == order_in.member_id).first()
        if member:
            discount = member.discount / 100.0
            member_phone = member.phone

    try:
        total_amount = 0.0
        pay_amount = 0.0

        # 建立主订单记录 (金额先填0，后续计算后更新)
        new_order = Order(
            order_no=generate_order_no("RT"),
            type="retail",
            member_id=order_in.member_id,
            member_phone=member_phone,
            total_amount=0,
            discount_amount=0,
            pay_amount=0,
            status="pending",
            remark=order_in.remark
        )
        db.add(new_order)
        db.flush()  # 仅获取 order_id，不提前提交事务

        for item_in in order_in.items:
            product = None
            if item_in.product_id:
                product = db.query(Product).filter(Product.id == item_in.product_id).first()
                if not product:
                    raise HTTPException(status_code=404, detail=f"商品不存在: {item_in.product_id}")
                if product.stock < item_in.quantity:
                    raise HTTPException(status_code=400, detail=f"商品 {product.name} 库存不足")
                product.stock -= item_in.quantity

            subtotal = float(item_in.price) * item_in.quantity
            total_amount += subtotal

            # 会员实付：优先商品级会员价，其次全局折扣
            if member and product and product.member_price is not None:
                item_pay = float(product.member_price) * item_in.quantity
            elif member:
                item_pay = subtotal * discount
            else:
                item_pay = subtotal
            pay_amount += item_pay

            db.add(OrderItem(
                order_id=new_order.id,
                product_id=item_in.product_id,
                name=item_in.name,
                barcode=item_in.barcode,
                price=item_in.price,
                quantity=item_in.quantity,
                subtotal=subtotal
            ))

        new_order.total_amount = total_amount
        new_order.discount_amount = round(total_amount - pay_amount, 2)
        new_order.pay_amount = round(pay_amount, 2)

        db.commit()
        db.refresh(new_order)
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise

    order_dict = new_order.__dict__.copy()
    order_dict["items"] = db.query(OrderItem).filter(OrderItem.order_id == new_order.id).all()
    return order_dict

@router.post("/table", response_model=OrderOut)
def create_table_order(session_id: int, db: Session = Depends(get_db)):
    """把桌台场次转为订单（准备支付）"""
    session = db.query(TableSession).filter(TableSession.id == session_id).first()
    if not session or session.status != "active":
        raise HTTPException(status_code=400, detail="场次无效或已结账")

    total_amount = float(session.rental_fee) + float(session.total_consumption)

    # 防重：如果已有未支付订单，校验金额是否一致
    if session.order_id:
        existing_order = db.query(Order).filter(Order.id == session.order_id).first()
        if existing_order:
            if existing_order.status == "paid":
                raise HTTPException(status_code=400, detail="该场次订单已支付，不可重复生成")
            # 金额一致 → 直接复用
            if float(existing_order.pay_amount) == total_amount:
                order_dict = existing_order.__dict__.copy()
                order_dict["items"] = db.query(OrderItem).filter(OrderItem.order_id == existing_order.id).all()
                return order_dict
            # 金额不一致（中途加了消费）→ 作废旧订单，重新生成
            existing_order.status = "cancelled"
            session.order_id = None
            db.flush()

    try:
        new_order = Order(
            order_no=generate_order_no("TB"),
            type="table",
            table_session_id=session.id,
            member_id=session.member_id,
            total_amount=total_amount,
            discount_amount=0,
            pay_amount=total_amount,
            status="pending"
        )
        db.add(new_order)
        db.flush()

        # 记录明细 - 桌台费
        if session.rental_fee > 0:
            db.add(OrderItem(
                order_id=new_order.id,
                name="桌台/包间费",
                price=session.rental_fee,
                quantity=1,
                subtotal=session.rental_fee
            ))

        # 记录明细 - 消费项（库存已在加消费时扣减，此处不重复扣）
        consumptions = db.query(TableConsumption).filter(TableConsumption.session_id == session.id).all()
        for c in consumptions:
            db.add(OrderItem(
                order_id=new_order.id,
                product_id=c.product_id,
                name=c.name,
                price=c.price,
                quantity=c.quantity,
                subtotal=c.subtotal
            ))

        session.order_id = new_order.id
        db.commit()
        db.refresh(new_order)
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise

    order_dict = new_order.__dict__.copy()
    order_dict["items"] = db.query(OrderItem).filter(OrderItem.order_id == new_order.id).all()
    return order_dict

