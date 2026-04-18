from sqlalchemy import Column, String, Integer, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from app.models.base import Base

class WorkflowLog(Base):
    __tablename__ = "workflow_logs"

    id = Column(Integer, primary_key=True, index=True)
    email_id = Column(String, ForeignKey("emails.id"), nullable=True)
    action_type = Column(String) # e.g., 'summarize', 'auto_reply_draft', 'webhook_trigger'
    status = Column(String) # 'success', 'failed'
    details = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
