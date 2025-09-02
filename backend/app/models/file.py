from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.core.db import Base

class FileRecord(Base):
    __tablename__ = "files"
    id = Column(Integer, primary_key=True, index=True)
    original_name = Column(String, nullable=False)
    saved_path = Column(String, nullable=False)
    status = Column(String, default="uploaded")   # uploaded / processing / done / error
    result_path = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    celery_task_id = Column(String, nullable=True)
    error_msg = Column(Text, nullable=True)