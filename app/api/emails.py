from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
from app.core.database import get_db
from app.gmail.client import GmailClient
from app.models.email import Email
from app.workflows.tasks import process_incoming_email

router = APIRouter(prefix="/emails", tags=["emails"])

class FetchRequest(BaseModel):
    user_email: str
    max_results: int = 10

class ResponseMessage(BaseModel):
    message: str

@router.post("/fetch", response_model=ResponseMessage)
def fetch_emails(req: FetchRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Fetches unread emails from Gmail and stores them in Postgres"""
    try:
        client = GmailClient(db, req.user_email)
        fetched_emails = client.fetch_unread_emails(max_results=req.max_results)
        
        saved_count = 0
        for data in fetched_emails:
            exists = db.query(Email).filter(Email.id == data["id"]).first()
            if not exists:
                new_email = Email(
                    id=data["id"],
                    user_email=req.user_email,
                    thread_id=data["thread_id"],
                    subject=data["subject"],
                    sender=data["sender"],
                    body_text=data["body_text"]
                )
                db.add(new_email)
                db.commit()
                saved_count += 1
                
                # Automatically queue for processing
                process_incoming_email.delay(new_email.id, req.user_email)

        return {"message": f"Successfully fetched and queued {saved_count} new emails for processing."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class ProcessRequest(BaseModel):
    email_id: str
    user_email: str

@router.post("/process", response_model=ResponseMessage)
def trigger_process(req: ProcessRequest):
    """Manually triggers background processing of an email"""
    process_incoming_email.delay(req.email_id, req.user_email)
    return {"message": "Processing task queued via Celery."}
    
class ReplyRequest(BaseModel):
    user_email: str
    email_id: str

@router.post("/reply", response_model=ResponseMessage)
def auto_reply(req: ReplyRequest, db: Session = Depends(get_db)):
    """Manually creates a draft reply based on the AI-generated reply_draft"""
    email_record = db.query(Email).filter(Email.id == req.email_id).first()
    if not email_record:
        raise HTTPException(status_code=404, detail="Email not found")
    if not email_record.auto_reply:
        raise HTTPException(status_code=400, detail="AI reply not generated yet.")
        
    try:
        client = GmailClient(db, req.user_email)
        client.create_draft_reply(
            thread_id=email_record.thread_id,
            to=email_record.sender,
            subject=email_record.subject,
            reply_text=email_record.auto_reply
        )
        return {"message": "Draft created successfully on Gmail"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
