from fastapi import APIRouter, status

from vidgen.core.security import CurrentUserId
from vidgen.external.database.database_client import DbSession
from vidgen.modules.auth import service
from vidgen.modules.auth.schemas import LoginRequest, RegisterRequest, TokenOut, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])


def _token_out(user) -> TokenOut:
    return TokenOut(access_token=service.issue_access_token(user), user=UserOut.model_validate(user))


@router.post("/register", response_model=TokenOut, status_code=status.HTTP_201_CREATED)
def register(data: RegisterRequest, session: DbSession) -> TokenOut:
    return _token_out(service.register_user(session, data))


@router.post("/login", response_model=TokenOut)
def login(data: LoginRequest, session: DbSession) -> TokenOut:
    return _token_out(service.authenticate_user(session, data))


@router.get("/me", response_model=UserOut)
def get_me(user_id: CurrentUserId, session: DbSession) -> UserOut:
    return UserOut.model_validate(service.get_user_by_id(session, user_id))
