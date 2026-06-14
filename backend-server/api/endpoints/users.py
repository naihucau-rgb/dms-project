from fastapi import APIRouter, Depends
from cloud.api import schemas
from cloud.api.dependencies import get_current_user
from cloud.database.models import User

router = APIRouter()

@router.get("/me", response_model=schemas.UserResponse)
def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user