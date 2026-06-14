from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from cloud.core.security import create_access_token
from src.cloud.api import schemas
from src.cloud.services import auth_service
from src.cloud.database.db_config import get_db

router = APIRouter()

@router.post("/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: schemas.UserCreateRequest, db: Session = Depends(get_db)):
    try:
        new_user = auth_service.register_user(db, user_data)
        return new_user
    except auth_service.UserAlreadyExistsError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        raise HTTPException(status_code=500, detail="Lỗi máy chủ nội bộ")

@router.post("/login", response_model=schemas.TokenResponse, status_code=status.HTTP_200_OK)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    try:
        user = auth_service.authenticate_user(db, form_data.username, form_data.password)
        access_token = create_access_token(data={"sub": str(user.id)})

        return schemas.TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user_id=user.id,
            username=user.username
        )

    except auth_service.InvalidCredentialsError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"}
        )