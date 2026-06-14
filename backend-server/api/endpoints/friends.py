from http.client import HTTPException
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from starlette import status

from cloud.api import schemas
from cloud.api.dependencies import get_current_user
from cloud.database.db_config import get_db
from cloud.database.models import User
from cloud.services import friendship_service

router = APIRouter()

@router.post("/request", status_code=status.HTTP_201_CREATED)
def send_friend_request(
        request_data: schemas.FriendRequestCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    try:
        friendship_service.send_friend_request(
            db=db,
            current_user_id=current_user.id,
            current_username=current_user.username,
            target_username=request_data.target_username,
        )
        return {"message": f"Đã gửi lời mời kết bạn đến '{request_data.target_username}' thành công!"}

    except friendship_service.UserNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except friendship_service.FriendshipBusinessError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        raise HTTPException(status_code=500, detail="Lỗi máy chủ nội bộ")

@router.get("/pending", response_model=List[schemas.PendingRequestResponse], status_code=status.HTTP_200_OK)
def get_pending_requests(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    return friendship_service.get_pending_invitations(db, current_user.id)

@router.put("/accept/{friend_id}", status_code=status.HTTP_200_OK)
def accept_friend_request(
        friend_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    try:
        friendship_service.accept_invitation(
            db=db,
            current_user_id=current_user.id,
            sender_id=friend_id,
        )
        return {"message": "Đã chấp nhận lời mời kết bạn, hai người hiện đã là bạn bè!"}

    except friendship_service.FriendshipBusinessError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        raise HTTPException(status_code=500, detail="Lỗi máy chủ nội bộ")

@router.get("", response_model=List[schemas.UserResponse], status_code=status.HTTP_200_OK)
def get_friends_list(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    try:
        friends = friendship_service.get_all_friends(db, current_user.id)
        return friends
    except Exception:
        raise HTTPException(status_code=500, detail="Lỗi máy chủ nội bộ")