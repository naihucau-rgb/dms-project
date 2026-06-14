from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from starlette import status

from cloud.api import schemas
from cloud.api.dependencies import get_current_user
from cloud.database.db_config import get_db
from cloud.database.models import User
from cloud.services import vehicle_service

router = APIRouter()

@router.post("", response_model=schemas.VehicleResponse, status_code=status.HTTP_201_CREATED)
def add_vehicle(
        vehicle_data: schemas.VehicleCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    try:
        new_vehicle = vehicle_service.register_new_vehicle(
            db=db,
            plate_number=vehicle_data.plate_number,
            user_id=current_user.id
        )
        return new_vehicle

    except vehicle_service.VehicleAlreadyExistsError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception:
        raise HTTPException(status_code=500, detail="Lỗi máy chủ nội bộ")


@router.get("", response_model=List[schemas.VehicleResponse], status_code=status.HTTP_200_OK)
def get_registered_vehicles(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    try:
        vehicles = vehicle_service.get_user_vehicles(db, user_id=current_user.id)
        return vehicles
    except Exception:
        raise HTTPException(status_code=500, detail="Lỗi máy chủ nội bộ")

@router.put("/{vehicle_id}/status", response_model=schemas.VehicleResponse, status_code=status.HTTP_200_OK)
def update_vehicle_status(
        vehicle_id: int,
        status_data: schemas.VehicleStatusUpdate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    try:
        updated_vehicle = vehicle_service.update_operational_status(
            db=db,
            vehicle_id=vehicle_id,
            is_active=status_data.is_active,
            user_id=current_user.id
        )
        return updated_vehicle

    except vehicle_service.VehicleNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except vehicle_service.VehiclePermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
    except Exception:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Lỗi máy chủ nội bộ")