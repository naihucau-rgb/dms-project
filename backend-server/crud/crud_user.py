from sqlalchemy.orm import Session
from src.cloud.database.models import User


def get_user_by_id(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_username(db: Session, username: str):
    return db.query(User).filter(User.username == username).first()

def create_user(db: Session, username: str, password_hash: str, phone: str | None = None, telegram_chat_id: str | None = None):
    db_user = User(
        username=username,
        password=password_hash,
        phone=phone,
        telegram_chat_id=telegram_chat_id
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return db_user