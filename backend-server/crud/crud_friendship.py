from sqlalchemy.orm import Session
from src.cloud.database.models import Friendship, User


def get_friendship_by_users(db: Session, user_id_1: int, user_id_2: int):
    return db.query(Friendship).filter(
        ((Friendship.user_id == user_id_1) & (Friendship.friend_id == user_id_2)) |
        ((Friendship.user_id == user_id_2) & (Friendship.friend_id == user_id_1))
    ).first()

def create_friend_request(db: Session, from_user_id: int, to_user_id: int):
    db_friendship = Friendship(
        user_id=from_user_id,
        friend_id=to_user_id,
        status="PENDING"
    )
    db.add(db_friendship)
    db.commit()
    db.refresh(db_friendship)
    return db_friendship

def get_pending_request_with_sender(db: Session, receiver_id: int):
    return db.query(Friendship, User).join(
        User, Friendship.user_id == User.id
    ).filter(
        Friendship.friend_id == receiver_id,
        Friendship.status == "PENDING"
    ).all()

def accept_friend_request(db: Session, from_user_id: int, to_user_id: int):
    db_friendship = db.query(Friendship).filter(
        Friendship.user_id == from_user_id,
        Friendship.friend_id == to_user_id,
        Friendship.status == "PENDING"
    ).first()

    if db_friendship:
        db_friendship.status = "ACCEPTED"
        db.commit()
        db.refresh(db_friendship)

    return db_friendship

def get_accepted_friends(db: Session, user_id: int):
    friends_initiated = db.query(User).join(
        Friendship, Friendship.friend_id == User.id
    ).filter(
        Friendship.user_id == user_id,
        Friendship.status == "ACCEPTED"
    ).all()

    friends_received = db.query(User).join(
        Friendship, Friendship.user_id == User.id
    ).filter(
        Friendship.friend_id == user_id,
        Friendship.status == "ACCEPTED"
    ).all()

    return friends_initiated + friends_received