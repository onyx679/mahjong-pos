from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


class OrderItemCreate(BaseModel):
    product_id: Optional[int] = None
    name: str
    barcode: str = ""
    price: float
    quantity: int


class OrderCreate(BaseModel):
    type: str = "retail"  # retail / table
    table_session_id: Optional[int] = None
    member_id: Optional[int] = None
    member_phone: str = ""
    # payment_method: str = "cash"
    remark: str = ""
    items: List[OrderItemCreate]


class OrderItemOut(BaseModel):
    id: int
    product_id: Optional[int] = None
    name: str
    barcode: str
    price: float
    quantity: int
    subtotal: float

    model_config = {"from_attributes": True}


class OrderOut(BaseModel):
    id: int
    order_no: str
    type: str
    table_session_id: Optional[int] = None
    member_id: Optional[int] = None
    member_phone: str
    total_amount: float
    discount_amount: float
    pay_amount: float
    status: str
    remark: str
    created_at: datetime
    items: List[OrderItemOut] = []

    model_config = {"from_attributes": True}
