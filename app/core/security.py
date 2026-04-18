from cryptography.fernet import Fernet
from app.core.config import settings

def get_fernet_instance() -> Fernet:
    if not settings.ENCRYPTION_KEY:
        # Fallback for development if not provided, though it's dangerous
        fallback_key = Fernet.generate_key()
        return Fernet(fallback_key)
    return Fernet(settings.ENCRYPTION_KEY.encode())

fernet = get_fernet_instance()

def encrypt_token(plain_token: str) -> str:
    if not plain_token:
        return ""
    return fernet.encrypt(plain_token.encode()).decode()

def decrypt_token(encrypted_token: str) -> str:
    if not encrypted_token:
        return ""
    return fernet.decrypt(encrypted_token.encode()).decode()
