from sqlalchemy import func, select
from sqlalchemy.orm import Session

from vidgen.modules.auth.models import User


def get_by_email(session: Session, email: str) -> User | None:
    return session.scalar(select(User).where(func.lower(User.email) == email.lower()))


def get_by_id(session: Session, user_id: str) -> User | None:
    return session.get(User, user_id)


def add(session: Session, user: User) -> None:
    session.add(user)
