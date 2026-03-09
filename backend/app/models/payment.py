from datetime import datetime
from sqlalchemy import String, Integer, Numeric, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(Integer, ForeignKey("orders.id"), nullable=False)
    payment_method: Mapped[str] = mapped_column(String(16), nullable=False)  # cash/wechat/alipay/member_balance
    amount: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    trade_no: Mapped[str] = mapped_column(String(64), default="")
    auth_code: Mapped[str] = mapped_column(String(32), default="")
    status: Mapped[str] = mapped_column(String(16), default="success")  # success / failed / refunded
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
