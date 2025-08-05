from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any, Union
from jose import JWTError, jwt
from passlib.context import CryptContext
import secrets
import string

from app.core.config import settings

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against a hash.
    """
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """
    Hash a password.
    """
    return pwd_context.hash(password)

def create_access_token(
    data: Dict[str, Any], 
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a JWT access token.
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(
        to_encode, 
        settings.SECRET_KEY, 
        algorithm=settings.ALGORITHM
    )
    return encoded_jwt

def create_refresh_token(
    data: Dict[str, Any], 
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a JWT refresh token.
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(days=30)
    
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(
        to_encode, 
        settings.SECRET_KEY, 
        algorithm=settings.ALGORITHM
    )
    return encoded_jwt

def verify_token(token: str) -> Dict[str, Any]:
    """
    Verify a JWT token and return the payload.
    """
    try:
        payload = jwt.decode(
            token, 
            settings.SECRET_KEY, 
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        raise JWTError("Invalid token")

def generate_password_reset_token(email: str) -> str:
    """
    Generate a password reset token.
    """
    expires = timedelta(hours=24)
    return create_access_token(
        data={"sub": email, "type": "reset"}, 
        expires_delta=expires
    )

def verify_password_reset_token(token: str) -> Optional[str]:
    """
    Verify a password reset token and return the email if valid.
    """
    try:
        payload = verify_token(token)
        if payload.get("type") != "reset":
            return None
        email: str = payload.get("sub")
        if email is None:
            return None
        return email
    except JWTError:
        return None

def generate_email_verification_token(email: str) -> str:
    """
    Generate an email verification token.
    """
    expires = timedelta(days=7)
    return create_access_token(
        data={"sub": email, "type": "verify_email"}, 
        expires_delta=expires
    )

def verify_email_verification_token(token: str) -> Optional[str]:
    """
    Verify an email verification token and return the email if valid.
    """
    try:
        payload = verify_token(token)
        if payload.get("type") != "verify_email":
            return None
        email: str = payload.get("sub")
        if email is None:
            return None
        return email
    except JWTError:
        return None

def generate_random_password(length: int = 12) -> str:
    """
    Generate a random password with the specified length.
    """
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    return ''.join(secrets.choice(alphabet) for _ in range(length))

def get_password_strength(password: str) -> Dict[str, Any]:
    """
    Check password strength and return a score and suggestions.
    """
    score = 0
    suggestions = []
    
    # Check length
    if len(password) >= 12:
        score += 2
    elif len(password) >= 8:
        score += 1
        suggestions.append("Use a longer password (at least 12 characters)")
    else:
        suggestions.append("Password is too short (minimum 8 characters)")
    
    # Check for numbers
    if any(char.isdigit() for char in password):
        score += 1
    else:
        suggestions.append("Add numbers to your password")
    
    # Check for uppercase letters
    if any(char.isupper() for char in password):
        score += 1
    else:
        suggestions.append("Add uppercase letters to your password")
    
    # Check for lowercase letters
    if any(char.islower() for char in password):
        score += 1
    else:
        suggestions.append("Add lowercase letters to your password")
    
    # Check for special characters
    special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"
    if any(char in special_chars for char in password):
        score += 1
    else:
        suggestions.append("Add special characters to your password")
    
    # Determine strength level
    if score >= 5:
        strength = "strong"
    elif score >= 3:
        strength = "moderate"
    else:
        strength = "weak"
    
    return {
        "score": score,
        "strength": strength,
        "suggestions": suggestions
    }
