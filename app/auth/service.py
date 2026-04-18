import os
from google_auth_oauthlib.flow import Flow
from google.oauth2.credentials import Credentials
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.core.config import settings
from app.core.security import encrypt_token, decrypt_token
from app.models.token import Token
from app.models.user import User

SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
    "https://www.googleapis.com/auth/gmail.modify",
]

def get_oauth_flow():
    # A temporary client secrets structure to bypass file requirement
    client_config = {
        "web": {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "project_id": "gmail-ai-bot",
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "redirect_uris": [settings.GOOGLE_REDIRECT_URI]
        }
    }
    
    flow = Flow.from_client_config(
        client_config,
        scopes=SCOPES,
        redirect_uri=settings.GOOGLE_REDIRECT_URI
    )
    return flow

def save_credentials(db: Session, creds: Credentials, email: str, name: str = ""):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        user = User(email=email, name=name)
        db.add(user)
        db.commit()
    
    token = db.query(Token).filter(Token.user_email == email).first()
    if not token:
        token = Token(user_email=email)
        db.add(token)
    
    token.access_token = encrypt_token(creds.token)
    if creds.refresh_token:
        token.refresh_token = encrypt_token(creds.refresh_token)
    token.expires_at = creds.expiry
    
    db.commit()

def get_credentials(db: Session, email: str) -> Credentials:
    token_record = db.query(Token).filter(Token.user_email == email).first()
    if not token_record:
        raise HTTPException(status_code=404, detail="Credentials not found")
        
    return Credentials(
        token=decrypt_token(token_record.access_token),
        refresh_token=decrypt_token(token_record.refresh_token) if token_record.refresh_token else None,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=settings.GOOGLE_CLIENT_ID,
        client_secret=settings.GOOGLE_CLIENT_SECRET,
        scopes=SCOPES
    )
