from sqlalchemy import DateTime, func, JSON
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from .base import Base


class TimestampedModel(Base):
    """Base model with timestamp fields."""
    
    __abstract__ = True
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
