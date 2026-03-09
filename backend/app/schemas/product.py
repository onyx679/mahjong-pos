from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class CategoryBase(BaseModel):
    name: str
    icon: str = ""
    sort_order: int = 0


class CategoryCreate(CategoryBase):
    pass


class CategoryOut(CategoryBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class ProductBase(BaseModel):
    category_id: Optional[int] = None
    barcode: str
    name: str
    pinyin: str = ""
    unit: str = "个"
    purchase_price: float = 0
    sale_price: float
    member_price: Optional[float] = None
    stock: int = 0
    status: str = "on_sale"


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    category_id: Optional[int] = None
    barcode: Optional[str] = None
    name: Optional[str] = None
    pinyin: Optional[str] = None
    unit: Optional[str] = None
    purchase_price: Optional[float] = None
    sale_price: Optional[float] = None
    member_price: Optional[float] = None
    stock: Optional[int] = None
    status: Optional[str] = None


class ProductOut(ProductBase):
    id: int
    created_at: datetime
    updated_at: datetime
    category: Optional[CategoryOut] = None

    model_config = {"from_attributes": True}
