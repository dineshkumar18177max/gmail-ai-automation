from sqlalchemy import Column, String, Integer, Text, ForeignKey, DateTime, Boolean
from sqlalchemy.sql import func
from app.models.base import Base

class Email(Base):
    __tablename__ = "emails"

    id = Column(String, primary_key=True, index=True) # Gmail Message ID
    user_email = Column(String, ForeignKey("users.email"), index=True)
    
    thread_id = Column(String, index=True)
    sender = Column(String)
    subject = Column(String)
    body_text = Column(Text)
    
    classification = Column(String, nullable=True) # e.g. important, spam, work, personal
    summary = Column(Text, nullable=True)
    auto_reply = Column(Text, nullable=True)
    
    is_processed = Column(Boolean, default=False)
    
    received_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
