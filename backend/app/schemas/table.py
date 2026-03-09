from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class TableCreate(BaseModel):
    name: str
    type: str  # billing / rental
    rental_price: float = 0
    sort_order: int = 0


class TableUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    rental_price: Optional[float] = None
    sort_order: Optional[int] = None


class TableOut(BaseModel):
    id: int
    name: str
    type: str
    rental_price: float
    status: str
    sort_order: int
    created_at: datetime
    # 当前场次信息（使用中时）
    current_session: Optional[dict] = None

    model_config = {"from_attributes": True}


class TableOpenRequest(BaseModel):
    member_id: Optional[int] = None
    remark: str = ""


class AddConsumptionRequest(BaseModel):
    product_id: Optional[int] = None
    name: str
    price: float
    quantity: int = 1
