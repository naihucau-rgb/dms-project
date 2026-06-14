from sqlalchemy import Column, Integer, String, Boolean, Float, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    phone: str | None = Column(String(20), nullable=True)
    telegram_chat_id: str | None = Column(String(50), unique=True, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    vehicles = relationship("Vehicle", back_populates="owner")


class Friendship(Base):
    __tablename__ = "friendships"
    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    friend_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    status = Column(String(20), default="PENDING")
    created_at = Column(DateTime, server_default=func.now())


class Vehicle(Base):
    __tablename__ = "vehicles"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    plate_number = Column(String(20), unique=True, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    owner = relationship("User", back_populates="vehicles")
    alert_logs = relationship("AlertLog", back_populates="vehicle")


class AlertLog(Base):
    __tablename__ = "alert_logs"
    id = Column(Integer, primary_key=True, autoincrement=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"))
    alert_type = Column(String(50))
    severity_level = Column(String(20))
    duration_seconds = Column(Float)
    gps_location = Column(String(100))
    image_path = Column(String(255))
    created_at = Column(DateTime, server_default=func.now())
    vehicle = relationship("Vehicle", back_populates="alert_logs")