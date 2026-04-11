"""
数据库模型定义
使用 SQLAlchemy ORM + Supabase
"""
from sqlalchemy import BigInteger, Boolean, DateTime, Float, Index, Integer, String, Text, JSON, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from typing import Optional
from datetime import datetime

# 使用 SQLAlchemy 自己的 DeclarativeBase
class Base(DeclarativeBase):
    pass


class HealthCheck(Base):
    """系统健康检查表"""
    __tablename__ = "health_check"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


class TicketProcessingLog(Base):
    """工单处理日志表"""
    __tablename__ = "ticket_processing_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)  # UUID as string
    ticket_id: Mapped[str] = mapped_column(String(36), nullable=False)
    original_text: Mapped[str] = mapped_column(Text, nullable=False)
    category_result: Mapped[dict] = mapped_column(JSON, nullable=False)
    draft_reply: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    suggested_actions: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    tone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    need_human_review: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    processing_time_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    __table_args__ = (
        Index("idx_logs_ticket_id", "ticket_id"),
        Index("idx_logs_created_at", "created_at"),
        Index("idx_logs_need_human_review", "need_human_review"),
    )
