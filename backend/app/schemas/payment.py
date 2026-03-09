from pydantic import BaseModel, Field
from typing import Optional


class PaymentRequest(BaseModel):
    order_id: int
    payment_method: Optional[str] = None  # cash / wechat / alipay / member_balance
    amount: float = Field(gt=0)
    auth_code: str = ""  # 扫码枪扫出的付款码


class MixedPaymentRequest(BaseModel):
    order_id: int
    payments: list[PaymentRequest]  # 支持多笔组合支付
