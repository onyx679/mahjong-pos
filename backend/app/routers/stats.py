from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta

from app.database import get_db
from app.models.order import Order
from app.models.payment import Payment

router = APIRouter()

@router.get("/dashboard")
def get_dashboard_stats(db: Session = Depends(get_db)):
    """获取首页统计看板数据（简易版：总营业额、今日订单数等）"""
    today = datetime.now().date()
    
    # 1. 成功订单总数量
    total_orders = db.query(func.count(Order.id)).filter(Order.status == 'paid').scalar() or 0

    # 2. 今日成功订单数量
    today_orders = db.query(func.count(Order.id)).filter(
        Order.status == 'paid',
        func.date(Order.created_at) == today
    ).scalar() or 0
    
    # 3. 成功支付总金额
    total_revenue = db.query(func.sum(Payment.amount)).filter(Payment.status == 'success').scalar() or 0.0
    
    # 4. 今日营业额
    today_revenue = db.query(func.sum(Payment.amount)).filter(
        Payment.status == 'success',
        func.date(Payment.created_at) == today
    ).scalar() or 0.0

    # 5. 最近7天趋势
    trend = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_revenue = db.query(func.sum(Payment.amount)).filter(
            Payment.status == 'success',
            func.date(Payment.created_at) == day
        ).scalar() or 0.0
        day_orders = db.query(func.count(Order.id)).filter(
            Order.status == 'paid',
            func.date(Order.created_at) == day
        ).scalar() or 0
        trend.append({
            "date": str(day),
            "revenue": float(day_revenue),
            "orders": day_orders
        })

    return {
        "today_date": str(today),
        "total_revenue": float(total_revenue),
        "today_revenue": float(today_revenue),
        "today_orders": today_orders,
        "total_orders": total_orders,
        "trend": trend
    }

@router.get("/orders")
def get_order_history(db: Session = Depends(get_db)):
    """获取所有历史订单及明细"""
    orders = db.query(Order).order_by(Order.created_at.desc()).limit(100).all()
    res = []
    for o in orders:
        o_dict = {c.name: getattr(o, c.name) for c in o.__table__.columns}
        # 简单附加支付方式 (取第一笔)
        pay = db.query(Payment).filter(Payment.order_id == o.id).first()
        o_dict["payment_method"] = pay.payment_method if pay else "unknown"
        res.append(o_dict)
    return res

