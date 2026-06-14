from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class UserCreateRequest(BaseModel):
    username: str
    password: str
    phone: Optional[str] = None
    telegram_chat_id: Optional[str] = None


class UserResponse(BaseModel):
    id: int
    username: str
    phone: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class UserLoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    username: str

class FriendRequestCreate(BaseModel):
    target_username: str

class PendingRequestResponse(BaseModel):
    sender_id: int
    sender_username: str
    model_config = ConfigDict(from_attributes=True)

class VehicleCreate(BaseModel):
    plate_number: str

class VehicleResponse(BaseModel):
    id: int
    plate_number: str
    user_id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class VehicleStatusUpdate(BaseModel):
    is_active: bool