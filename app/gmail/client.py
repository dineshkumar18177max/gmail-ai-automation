import base64
from bs4 import BeautifulSoup
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.auth.service import get_credentials
from typing import List, Dict

class GmailClient:
    def __init__(self, db: Session, user_email: str):
        self.db = db
        self.user_email = user_email
        creds = get_credentials(db, user_email)
        self.service = build('gmail', 'v1', credentials=creds)

    def fetch_unread_emails(self, max_results: int = 10) -> List[Dict]:
        try:
            results = self.service.users().messages().list(
                userId='me', q="is:unread", maxResults=max_results
            ).execute()
            
            messages = results.get('messages', [])
            emails = []
            
            for msg in messages:
                msg_id = msg['id']
                email_data = self._get_email_details(msg_id)
                if email_data:
                    emails.append(email_data)
                    
            return emails
        except HttpError as error:
            raise HTTPException(status_code=500, detail=f"Gmail API error: {error}")

    def _get_email_details(self, msg_id: str) -> Dict:
        msg = self.service.users().messages().get(userId='me', id=msg_id, format='full').execute()
        
        payload = msg.get('payload', {})
        headers = payload.get('headers', [])
        
        subject = next((header['value'] for header in headers if header['name'] == 'Subject'), "No Subject")
        sender = next((header['value'] for header in headers if header['name'] == 'From'), "Unknown")
        
        body_text = self._extract_body(payload)
        
        return {
            "id": msg_id,
            "thread_id": msg.get('threadId'),
            "subject": subject,
            "sender": sender,
            "body_text": body_text[:2000] # truncate to avoid huge texts
        }
        
    def _extract_body(self, payload: dict) -> str:
        body_text = ""
        if 'parts' in payload:
            for part in payload['parts']:
                if part.get('mimeType') == 'text/plain':
                    data = part.get('body', {}).get('data', '')
                    if data:
                        body_text += base64.urlsafe_b64decode(data).decode('utf-8')
                elif part.get('mimeType') == 'text/html':
                    data = part.get('body', {}).get('data', '')
                    if data:
                        html = base64.urlsafe_b64decode(data).decode('utf-8')
                        body_text += BeautifulSoup(html, "html.parser").get_text(separator="\n")
        else:
            data = payload.get('body', {}).get('data', '')
            if data:
                if payload.get('mimeType') == 'text/html':
                    html = base64.urlsafe_b64decode(data).decode('utf-8')
                    body_text += BeautifulSoup(html, "html.parser").get_text(separator="\n")
                else:
                    body_text += base64.urlsafe_b64decode(data).decode('utf-8')
                    
        return body_text.strip()

    def create_draft_reply(self, thread_id: str, to: str, subject: str, reply_text: str):
        message = (
            f"To: {to}\n"
            f"Subject: Re: {subject}\n"
            f"In-Reply-To: {thread_id}\n"
            f"References: {thread_id}\n\n"
            f"{reply_text}"
        )
        b64_msg = base64.urlsafe_b64encode(message.encode('utf-8')).decode('utf-8')
        
        draft_body = {
            'message': {
                'threadId': thread_id,
                'raw': b64_msg
            }
        }
        
        try:
            draft = self.service.users().drafts().create(userId='me', body=draft_body).execute()
            return draft
        except HttpError as error:
            raise HTTPException(status_code=500, detail=f"Failed to create draft: {error}")
            
    def apply_label(self, msg_id: str, label_name: str):
        # Implementation for adding labels like 'Important'
        pass
