from sqlalchemy import Column, String, DateTime
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid

from app.db.base import Base

class Incident(Base):
    __tablename__ = "incidents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String)
    status = Column(String, default="open", index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # 🔹 AI cache fields
    severity = Column(String, nullable=True)
    analyzed_at = Column(DateTime, nullable=True)
