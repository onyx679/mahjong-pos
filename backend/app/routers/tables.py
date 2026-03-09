from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models.table import Table
from app.models.table_session import TableSession
from app.models.table_consumption import TableConsumption
from app.models.product import Product
from app.models.order import Order
from app.schemas.table import TableCreate, TableUpdate, TableOut, TableOpenRequest, AddConsumptionRequest

router = APIRouter()


@router.get("/", response_model=List[TableOut])
def get_tables(db: Session = Depends(get_db)):
    """获取所有桌台及其当前状态（如果有使用中的场次会附加信息）"""
    tables = db.query(Table).order_by(Table.sort_order).all()

    result = []
    for table in tables:
        table_dict = table.__dict__.copy()
        if table.status == "in_use":
            session = db.query(TableSession).filter(
                TableSession.table_id == table.id,
                TableSession.status == "active",
            ).first()
            if session:
                table_dict["current_session"] = {
                    "session_id": session.id,
                    "start_time": session.start_time,
                    "rental_fee": float(session.rental_fee),
                    "total_consumption": float(session.total_consumption),
                }
        result.append(table_dict)

    return result


@router.post("/", response_model=TableOut)
def create_table(table_in: TableCreate, db: Session = Depends(get_db)):
    """新增桌台"""
    db_table = Table(**table_in.model_dump())
    db.add(db_table)
    db.commit()
    db.refresh(db_table)
    return db_table


@router.put("/{table_id}", response_model=TableOut)
def update_table(table_id: int, table_in: TableUpdate, db: Session = Depends(get_db)):
    """修改桌台信息"""
    db_table = db.query(Table).filter(Table.id == table_id).first()
    if not db_table:
        raise HTTPException(status_code=404, detail="桌台不存在")

    update_data = table_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_table, key, value)

    db.commit()
    db.refresh(db_table)
    return db_table


@router.post("/{table_id}/open")
def open_table(table_id: int, req: TableOpenRequest, db: Session = Depends(get_db)):
    """桌台开台"""
    table = db.query(Table).filter(Table.id == table_id).first()
    if not table:
        raise HTTPException(status_code=404, detail="桌台不存在")
    if table.status == "in_use":
        raise HTTPException(status_code=400, detail="桌台正在使用中，无法重复开台")

    rental_fee = float(table.rental_price) if table.type == "billing" else 0
    session = TableSession(
        table_id=table.id,
        member_id=req.member_id,
        type=table.type,
        rental_fee=rental_fee,
        total_consumption=0,
        total_amount=rental_fee,
        start_time=datetime.now(),
        remark=req.remark,
    )
    db.add(session)
    table.status = "in_use"

    db.commit()
    db.refresh(session)
    return {"message": f"{table.name} 已开台", "session_id": session.id}


# ---------- 场次级接口（前端通过 session_id 操作） ----------


@router.post("/sessions/{session_id}/consume")
def add_consumption(session_id: int, req: AddConsumptionRequest, db: Session = Depends(get_db)):
    """记账桌增加消费项"""
    session = db.query(TableSession).filter(
        TableSession.id == session_id,
        TableSession.status == "active",
    ).first()
    if not session:
        raise HTTPException(status_code=400, detail="场次无效或已结账")

    # 如果关联了商品，立即扣减库存（"拿走就扣"）
    if req.product_id:
        product = db.query(Product).filter(Product.id == req.product_id).first()
        if product:
            if product.stock < req.quantity:
                raise HTTPException(status_code=400, detail=f"商品 {product.name} 库存不足")
            product.stock -= req.quantity

    subtotal = round(req.price * req.quantity, 2)
    consumption = TableConsumption(
        session_id=session.id,
        product_id=req.product_id,
        name=req.name,
        price=req.price,
        quantity=req.quantity,
        subtotal=subtotal,
    )
    db.add(consumption)

    session.total_consumption = float(session.total_consumption) + subtotal
    session.total_amount = float(session.rental_fee) + float(session.total_consumption)

    db.commit()
    return {"message": "记账成功", "subtotal": subtotal, "total_amount": float(session.total_amount)}


@router.get("/sessions/{session_id}/summary")
def get_session_summary(session_id: int, db: Session = Depends(get_db)):
    """获取场次结算汇总（用于结账前预览）"""
    session = db.query(TableSession).filter(TableSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="场次不存在")

    consumptions = db.query(TableConsumption).filter(
        TableConsumption.session_id == session.id
    ).all()

    return {
        "session_id": session.id,
        "start_time": session.start_time.isoformat(),
        "rental_fee": float(session.rental_fee),
        "total_consumption": float(session.total_consumption),
        "total_amount": float(session.total_amount),
        "consumptions": [
            {
                "id": c.id,
                "name": c.name,
                "price": float(c.price),
                "quantity": c.quantity,
                "subtotal": float(c.subtotal),
            }
            for c in consumptions
        ],
    }


@router.post("/sessions/{session_id}/settle")
def settle_session(session_id: int, db: Session = Depends(get_db)):
    """关闭场次（支付完成后调用），释放桌台"""
    session = db.query(TableSession).filter(
        TableSession.id == session_id,
        TableSession.status == "active",
    ).first()
    if not session:
        raise HTTPException(status_code=400, detail="场次无效或已结账")

    # 安全校验：有费用的场次必须先生成订单并完成支付
    if float(session.total_amount) > 0:
        if not session.order_id:
            raise HTTPException(status_code=400, detail="该场次尚未生成结算订单，请先去结算")
        order = db.query(Order).filter(Order.id == session.order_id).first()
        if not order or order.status != "paid":
            raise HTTPException(status_code=400, detail="关联订单尚未支付，无法关闭桌台")

    session.status = "settled"
    session.end_time = datetime.now()

    table = db.query(Table).filter(Table.id == session.table_id).first()
    if table:
        table.status = "idle"

    db.commit()
    return {"message": "结账完成，桌台已释放", "total_amount": float(session.total_amount)}
