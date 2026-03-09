from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class MemberCreate(BaseModel):
    phone: str
    name: str = ""
    discount: int = 100


class MemberUpdate(BaseModel):
    name: Optional[str] = None
    discount: Optional[int] = None
    status: Optional[str] = None


class MemberRecharge(BaseModel):
    amount: float
    payment_method: str = "wechat"
    remark: str = ""


class MemberOut(BaseModel):
    id: int
    phone: str
    name: str
    balance: float
    total_recharge: float
    total_consume: float
    discount: int
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
