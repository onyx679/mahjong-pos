from datetime import datetime
from sqlalchemy import String, Integer, Numeric, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Member(Base):
    __tablename__ = "members"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    phone: Mapped[str] = mapped_column(String(16), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(32), default="")
    balance: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    total_recharge: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    total_consume: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    discount: Mapped[int] = mapped_column(Integer, default=100)  # 100=无折扣, 90=9折
    status: Mapped[str] = mapped_column(String(16), default="active")  # active / disabled
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)
