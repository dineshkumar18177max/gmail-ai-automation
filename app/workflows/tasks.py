import httpx
from celery import Celery
from app.core.config import settings
from app.core.database import SessionLocal
from app.models.email import Email
from app.models.log import WorkflowLog
from app.ai.processor import analyze_email
from app.gmail.client import GmailClient

celery_app = Celery(
    "gmail_ai_worker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

@celery_app.task(name="process_incoming_email")
def process_incoming_email(email_id: str, user_email: str):
    db = SessionLocal()
    try:
        # Fetch from DB to ensure it exists
        email_record = db.query(Email).filter(Email.id == email_id).first()
        if not email_record or email_record.is_processed:
            return
        
        # 1. AI Analysis
        analysis = analyze_email(email_record.subject, email_record.body_text)
        
        email_record.classification = analysis.get("classification")
        email_record.summary = analysis.get("summary")
        email_record.auto_reply = analysis.get("reply_draft")
        email_record.is_processed = True
        db.commit()
        
        # 2. Automated Action Logic
        if email_record.classification in ["important", "customer_query"]:
            try:
                # Draft an auto-reply using Gmail API
                client = GmailClient(db, user_email)
                client.create_draft_reply(
                    thread_id=email_record.thread_id,
                    to=email_record.sender,
                    subject=email_record.subject,
                    reply_text=email_record.auto_reply
                )
                
                log = WorkflowLog(
                    email_id=email_id,
                    action_type="auto_reply_draft",
                    status="success",
                    details="Draft created successfully."
                )
                db.add(log)
            except Exception as e:
                log = WorkflowLog(
                    email_id=email_id,
                    action_type="auto_reply_draft",
                    status="failed",
                    details=str(e)
                )
                db.add(log)
        
        keywords = ["invoice", "urgent", "payment"]
        if any(kw in email_record.subject.lower() or kw in email_record.body_text.lower() for kw in keywords):
            # 3. Trigger Webhook
            if settings.WEBHOOK_URL:
                try:
                    httpx.post(settings.WEBHOOK_URL, json={
                        "event": "urgent_email",
                        "email_id": email_id,
                        "subject": email_record.subject,
                        "summary": email_record.summary
                    }, timeout=10)
                    
                    log = WorkflowLog(email_id=email_id, action_type="webhook_trigger", status="success")
                except Exception as e:
                    log = WorkflowLog(email_id=email_id, action_type="webhook_trigger", status="failed", details=str(e))
                
                db.add(log)

        db.commit()

    except Exception as e:
        db.rollback()
        print(f"Error processing email {email_id}: {e}")
    finally:
        db.close()
