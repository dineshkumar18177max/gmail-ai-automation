from fastapi import APIRouter, Depends, BackgroundTasks
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.auth.service import get_oauth_flow, save_credentials

router = APIRouter(prefix="/auth", tags=["auth"])

@router.get("/login")
def login():
    """Starts Google OAuth2 flow"""
    flow = get_oauth_flow()
    auth_url, _ = flow.authorization_url(prompt='consent', access_type='offline')
    return RedirectResponse(auth_url)

@router.get("/callback")
def auth_callback(code: str, db: Session = Depends(get_db)):
    """OAuth2 callback to save tokens"""
    flow = get_oauth_flow()
    flow.fetch_token(code=code)
    
    creds = flow.credentials
    user_info_service = flow.authorized_session()
    user_info = user_info_service.get('https://www.googleapis.com/oauth2/v2/userinfo').json()
    
    email = user_info.get('email')
    name = user_info.get('name', 'Unknown')
    
    save_credentials(db, creds, email, name)
    return {"message": "Successfully authenticated with Gmail API", "user": email}
