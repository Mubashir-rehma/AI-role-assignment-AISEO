from sqlalchemy import Column, String, Integer, JSON, DateTime, Enum
from app.db import Base
from app.schemas import JobStatus
from datetime import datetime

class JobModel(Base):
    __tablename__ = "jobs"

    id = Column(String, primary_key=True, index=True)
    status = Column(String, default=JobStatus.PENDING.value)
    input_data = Column(JSON)
    result = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
