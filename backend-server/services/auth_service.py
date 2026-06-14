from sqlalchemy.orm import Session

from cloud.core.security import verify_password
from src.cloud.crud import crud_user
from src.cloud.api.schemas import UserCreateRequest
from src.cloud.core.security import get_password_hash


class UserAlreadyExistsError(Exception):
    pass

class InvalidCredentialsError(Exception):
    pass

def register_user(db: Session, user_data: UserCreateRequest):
    existing_user = crud_user.get_user_by_username(db, username=user_data.username)
    if existing_user:
        raise UserAlreadyExistsError("Username đã được sử dụng!")

    hashed_password = get_password_hash(user_data.password)

    new_user = crud_user.create_user(
        db=db,
        username=user_data.username,
        password_hash=hashed_password,
        phone=user_data.phone,
        telegram_chat_id=user_data.telegram_chat_id
    )

    return new_user

def authenticate_user(db: Session, username: str, password: str):
    user = crud_user.get_user_by_username(db, username=username)
    if not user:
        raise InvalidCredentialsError("Sai tài khoản hoặc mật khẩu!")
    if not verify_password(password, user.password):
        raise InvalidCredentialsError("Sai tài khoản hoặc mật khẩu!")

    return user