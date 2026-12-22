from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from vidgen.core.rate_limit import RateLimiter
from vidgen.core.security import create_access_token
from vidgen.modules.auth.constants import LOGIN_MAX_ATTEMPTS, LOGIN_WINDOW_S
from vidgen.modules.auth import repository
from vidgen.modules.auth.models import User
from vidgen.modules.auth.password import hash_password, verify_password
from vidgen.modules.auth.schemas import LoginRequest, RegisterRequest

login_limiter = RateLimiter(LOGIN_MAX_ATTEMPTS, LOGIN_WINDOW_S)


def register_user(session: Session, data: RegisterRequest) -> User:
    email_taken = HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")
    if repository.get_by_email(session, data.email) is not None:
        raise email_taken

    user = User(email=data.email.lower(), name=data.name, password_hash=hash_password(data.password))
    repository.add(session, user)
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise email_taken from error
    return user


def authenticate_user(session: Session, data: LoginRequest) -> User:
    login_limiter.check(data.email.lower())
    user = repository.get_by_email(session, data.email)
    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    return user


def issue_access_token(user: User) -> str:
    return create_access_token({"sub": user.id, "email": user.email})


def get_user_by_id(session: Session, user_id: str) -> User:
    user = repository.get_by_id(session, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user
