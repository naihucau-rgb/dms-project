import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from starlette import status

from cloud.core.security import SECRET_KEY, ALGORITHM
from cloud.crud import crud_user
from cloud.database.db_config import get_db
from cloud.database.models import User
from cloud.services.auth_service import InvalidCredentialsError

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Không thể xác thực thông tin (Token không hợp lệ hoặc đã hết hạn)",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except InvalidCredentialsError as e:
        print(f"Lỗi giải mã Token: {e}")
        raise credentials_exception

    user = crud_user.get_user_by_id(db, user_id=int(user_id))
    if user is None:
        print("Không tìm thấy User trong Database!")
        raise credentials_exception

    return user