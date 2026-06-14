from sqlalchemy.orm import Session

from cloud.database.models import Vehicle


def get_vehicle_by_plate(db: Session, plate_number: str):
    return db.query(Vehicle).filter(Vehicle.plate_number == plate_number).first()

def create_vehicle(db: Session, plate_number: str, user_id: int):
    db_vehicle = Vehicle(
        plate_number=plate_number,
        user_id=user_id,
    )
    db.add(db_vehicle)
    db.commit()
    db.refresh(db_vehicle)
    return db_vehicle

def get_vehicles_by_user(db: Session, user_id: int):
    return db.query(Vehicle).filter(Vehicle.user_id == user_id).all()

def get_vehicle_by_id(db: Session, vehicle_id: int):
    return db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()

def update_vehicle_status(db: Session, db_vehicle: Vehicle, is_active: bool):
    db_vehicle.is_active = is_active
    db.commit()
    db.refresh(db_vehicle)
    return db_vehicle