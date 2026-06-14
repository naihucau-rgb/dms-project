from sqlalchemy.orm import Session

from cloud.crud import crud_vehicle


class VehicleAlreadyExistsError(Exception):
    pass

class VehicleNotFoundError(Exception):
    pass

class VehiclePermissionError(Exception):
    pass

def register_new_vehicle(db: Session, plate_number: str, user_id: int):
    clean_plate = plate_number.strip().upper()

    existing_vehicle = crud_vehicle.get_vehicle_by_plate(db, clean_plate)
    if existing_vehicle:
        raise VehicleAlreadyExistsError(f"Biển số xe '{clean_plate}' đã được đăng ký trên hệ thống!")

    return crud_vehicle.create_vehicle(db, plate_number=clean_plate, user_id=user_id)

def get_user_vehicles(db: Session, user_id: int):
    return crud_vehicle.get_vehicles_by_user(db, user_id=user_id)

def update_operational_status(db: Session, vehicle_id: int, is_active: bool, user_id: int):
    vehicle = crud_vehicle.get_vehicle_by_id(db, vehicle_id)
    if not vehicle:
        raise VehicleNotFoundError(f"Không tìm thấy phương tiện nào có ID: {vehicle_id}")

    if vehicle.user_id != user_id:
        raise VehiclePermissionError("Bạn không có quyền chỉnh sửa phương tiện này!")

    return crud_vehicle.update_vehicle_status(db, db_vehicle=vehicle, is_active=is_active)