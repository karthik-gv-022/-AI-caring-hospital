from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(String(50), primary_key=True, index=True)
    email = Column(String(100), unique=True, nullable=False)
    full_name = Column(String(100))
    password = Column(String(255), nullable=False)
    created_at = Column(DateTime, server_default=func.now())


class Doctor(Base):
    __tablename__ = "doctors"

    id = Column(String(50), primary_key=True, index=True)
    email = Column(String(100), unique=True)
    full_name = Column(String(100))
    specialization = Column(String(100))
    phone = Column(String(20))
    available_slots = Column(String(500))  # JSON array stored as string
    created_at = Column(DateTime, server_default=func.now())


class Patient(Base):
    __tablename__ = "patients"

    id = Column(String(50), primary_key=True, index=True)
    email = Column(String(100), unique=True)
    full_name = Column(String(100))
    phone = Column(String(20))
    date_of_birth = Column(String(20))
    created_at = Column(DateTime, server_default=func.now())


class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(String(50), primary_key=True, index=True)
    patient_id = Column(String(50), ForeignKey("patients.id"))
    doctor_id = Column(String(50))
    scheduled_date = Column(String(20))
    scheduled_time = Column(String(20))
    status = Column(String(20))
    created_at = Column(DateTime, server_default=func.now())


class Medicine(Base):
    __tablename__ = "medicines"

    id = Column(String(50), primary_key=True, index=True)
    name = Column(String(100))
    description = Column(String(500))
    price = Column(String(20))
    stock = Column(String(20))
    created_at = Column(DateTime, server_default=func.now())


class PharmacyOrder(Base):
    __tablename__ = "pharmacy_orders"

    id = Column(String(50), primary_key=True, index=True)
    patient_id = Column(String(50), ForeignKey("patients.id"))
    medicine_id = Column(String(50), ForeignKey("medicines.id"))
    quantity = Column(String(20))
    status = Column(String(20))
    created_at = Column(DateTime, server_default=func.now())


class QueueEntry(Base):
    __tablename__ = "queue_entries"

    id = Column(String(50), primary_key=True, index=True)
    patient_id = Column(String(50), ForeignKey("patients.id"))
    doctor_id = Column(String(50))
    position = Column(String(20))
    status = Column(String(20))
    created_at = Column(DateTime, server_default=func.now())


class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(String(50), primary_key=True, index=True)
    user_id = Column(String(50), ForeignKey("users.id"))
    message = Column(String(1000))
    response = Column(String(1000))
    created_at = Column(DateTime, server_default=func.now())
