from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.member import Member
from app.models.member_transaction import MemberTransaction
from app.schemas.member import MemberCreate, MemberUpdate, MemberRecharge, MemberOut

router = APIRouter()

@router.get("/", response_model=List[MemberOut])
def get_members(keyword: str = None, db: Session = Depends(get_db)):
    """获取会员列表，支持手机号/姓名搜索"""
    query = db.query(Member)
    if keyword:
        search = f"%{keyword}%"
        query = query.filter((Member.phone.like(search)) | (Member.name.like(search)))
    return query.order_by(Member.created_at.desc()).all()

@router.get("/phone/{phone}", response_model=MemberOut)
def get_member_by_phone(phone: str, db: Session = Depends(get_db)):
    """根据手机号快速查找会员，用于收银台结账关联"""
    member = db.query(Member).filter(Member.phone == phone).first()
    if not member:
         raise HTTPException(status_code=404, detail="未找到该手机号的会员")
    return member

@router.post("/", response_model=MemberOut)
def create_member(member_in: MemberCreate, db: Session = Depends(get_db)):
    """新会员注册"""
    exist = db.query(Member).filter(Member.phone == member_in.phone).first()
    if exist:
        raise HTTPException(status_code=400, detail="该手机号已注册")
        
    db_member = Member(**member_in.model_dump())
    db.add(db_member)
    db.commit()
    db.refresh(db_member)
    return db_member

@router.post("/{member_id}/recharge")
def recharge_member(member_id: int, req: MemberRecharge, db: Session = Depends(get_db)):
    """会员充值"""
    member = db.query(Member).filter(Member.id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="会员不存在")
        
    if req.amount <= 0:
        raise HTTPException(status_code=400, detail="充值金额必须大于0")
        
    # 增加余额
    old_balance = float(member.balance)
    member.balance = old_balance + req.amount
    member.total_recharge = float(member.total_recharge) + req.amount
    
    # 记录流水
    transaction = MemberTransaction(
        member_id=member_id,
        type="recharge",
        amount=req.amount,
        balance_after=member.balance,
        payment_method=req.payment_method,
        remark=req.remark or "后台人工充值"
    )
    db.add(transaction)
    
    db.commit()
    return {"message": "充值成功", "new_balance": member.balance}

@router.get("/{member_id}/transactions")
def get_member_transactions(member_id: int, db: Session = Depends(get_db)):
    """获取会员资金流水记录"""
    return db.query(MemberTransaction).filter(MemberTransaction.member_id == member_id).order_by(MemberTransaction.created_at.desc()).all()

