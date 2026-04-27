from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime, timezone
from app.extensions import Base


class ProductRequest(Base):
    __tablename__ = "product_requests"

    id = Column(Integer, primary_key=True)
    product_name = Column(String(200), nullable=False)
    features = Column(Text, nullable=False)      # disimpan sebagai string JSON / koma-separated
    platform = Column(String(100), nullable=False)
    tone = Column(String(50), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
