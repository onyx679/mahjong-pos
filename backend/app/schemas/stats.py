from pydantic import BaseModel


class DailySummary(BaseModel):
    date: str
    total_revenue: float
    cash_amount: float
    wechat_amount: float
    alipay_amount: float
    member_balance_amount: float
    order_count: int
    table_session_count: int
    retail_order_count: int
    member_recharge_amount: float
