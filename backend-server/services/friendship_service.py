from sqlalchemy.orm import Session

from cloud.crud import crud_user, crud_friendship


class FriendshipBusinessError(Exception):
    pass

class UserNotFoundError(Exception):
    pass

def send_friend_request(db: Session, current_user_id: int, current_username: str, target_username: str):
    if current_username == target_username:
        raise FriendshipBusinessError("Bạn không thể tự kết bạn với chính mình!")

    target_user = crud_user.get_user_by_username(db, target_username)
    if not target_user:
        raise UserNotFoundError(f"Người dùng '{target_username}' không tồn tại trong hệ thống!")

    existing_relation = crud_friendship.get_friendship_by_users(db, current_user_id, target_user.id)
    if existing_relation:
        if existing_relation.status == "ACCEPTED":
            raise FriendshipBusinessError("Hai người đã là bạn bè của nhau rồi!")

        if existing_relation.status == "PENDING":
            if existing_relation.user_id == current_user_id:
                raise FriendshipBusinessError("Bạn đã gửi lời mời trước đó, vui lòng chờ họ chấp nhận!")
            else:
                raise FriendshipBusinessError("Người này đã gửi lời mời cho bạn trước đó, hãy kiểm tra lại danh sách chờ!")

    return crud_friendship.create_friend_request(db, current_user_id, target_user.id)

def get_pending_invitations(db: Session, user_id: int):
    raw_requests = crud_friendship.get_pending_request_with_sender(db, receiver_id=user_id)

    pending_list = []
    for friendship, sender in raw_requests:
        pending_list.append({
            "sender_id": sender.id,
            "sender_username": sender.username,
        })

    return pending_list

def accept_invitation(db: Session, current_user_id: int, sender_id: int):
    updated_friendship = crud_friendship.accept_friend_request(
        db,
        from_user_id=sender_id,
        to_user_id=current_user_id,
    )

    if not updated_friendship:
        raise FriendshipBusinessError("Không tìm thấy lời mời kết bạn đang chờ từ người dùng này!")

    return updated_friendship

def get_all_friends(db: Session, user_id: int):
    return crud_friendship.get_accepted_friends(db, user_id)