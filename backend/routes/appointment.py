"""Appointment routes"""
from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from typing import List, Optional
from datetime import date, time
from sqlalchemy.orm import Session
import uuid

from database import get_db
from models import Appointment, AppointmentStatus

router = APIRouter(prefix="/api", tags=["appointments"])


# Request/Response Models
class AppointmentRequest(BaseModel):
    patient_id: Optional[str] = None
    patient_name: str
    patient_phone: str
    patient_email: Optional[str] = None
    doctor_id: str
    department: Optional[str] = None
    appointment_date: date
    appointment_time: time
    symptoms: Optional[str] = None
    status: Optional[str] = "booked"


class AppointmentResponse(BaseModel):
    id: str
    patient_id: Optional[str]
    patient_name: str
    patient_phone: str
    patient_email: Optional[str]
    doctor_id: str
    department: Optional[str]
    appointment_date: date
    appointment_time: time
    symptoms: Optional[str]
    status: str
    created_at: Optional[str] = None

    class Config:
        from_attributes = True


# Helper to convert ORM model to response dict
def appointment_to_dict(apt: Appointment) -> dict:
    return {
        "id": apt.id,
        "patient_id": apt.patient_id,
        "patient_name": apt.patient_name,
        "patient_phone": apt.patient_phone,
        "patient_email": apt.patient_email,
        "doctor_id": apt.doctor_id,
        "department": apt.department,
        "appointment_date": apt.appointment_date.isoformat() if apt.appointment_date else None,
        "appointment_time": apt.appointment_time.isoformat() if apt.appointment_time else None,
        "symptoms": apt.symptoms or "",
        "status": apt.status.value if isinstance(apt.status, AppointmentStatus) else apt.status,
        "created_at": apt.created_at.isoformat() if apt.created_at else None
    }


@router.get("/appointments", response_model=List[AppointmentResponse])
async def get_appointments(
    patient_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all appointments or filter by patient"""
    query = db.query(Appointment)
    
    if patient_id:
        query = query.filter(Appointment.patient_id == patient_id)
    
    appointments = query.all()
    return [appointment_to_dict(a) for a in appointments]


@router.get("/appointments/{appointment_id}", response_model=AppointmentResponse)
async def get_appointment(appointment_id: str, db: Session = Depends(get_db)):
    """Get single appointment"""
    apt = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not apt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found"
        )
    return appointment_to_dict(apt)


@router.post("/appointments", response_model=AppointmentResponse)
async def book_appointment(request: AppointmentRequest, db: Session = Depends(get_db)):
    """Book a new appointment - works for both authenticated and unauthenticated patients"""
    # Validate: patient_name and patient_phone are required
    if not request.patient_name or not request.patient_phone:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="patient_name and patient_phone are required"
        )
    
    new_apt = Appointment(
        id=str(uuid.uuid4()),
        patient_id=request.patient_id,
        patient_name=request.patient_name,
        patient_phone=request.patient_phone,
        patient_email=request.patient_email,
        doctor_id=request.doctor_id,
        department=request.department,
        appointment_date=request.appointment_date,
        appointment_time=request.appointment_time,
        symptoms=request.symptoms or "",
        status=AppointmentStatus(request.status) if request.status else AppointmentStatus.booked
    )
    db.add(new_apt)
    db.commit()
    db.refresh(new_apt)
    
    return appointment_to_dict(new_apt)


@router.post("/appointments/{appointment_id}/cancel")
async def cancel_appointment(appointment_id: str, db: Session = Depends(get_db)):
    """Cancel an appointment"""
    apt = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not apt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found"
        )
    
    apt.status = AppointmentStatus.cancelled
    db.commit()
    db.refresh(apt)
    
    return {
        "message": "Appointment cancelled",
        "appointment": appointment_to_dict(apt)
    }


@router.get("/available-slots/{doctor_id}/{date}")
async def get_available_slots(doctor_id: str, date: str, db: Session = Depends(get_db)):
    """Get available appointment slots for a doctor"""
    # Define available time slots
    time_slots = ["09:00", "10:00", "11:00", "14:00", "15:00", "16:00"]
    
    # Get booked slots from database
    booked_apts = db.query(Appointment).filter(
        Appointment.doctor_id == doctor_id,
        Appointment.scheduled_date == date,
        Appointment.status != "cancelled"
    ).all()
    
    booked_slots = [apt.scheduled_time for apt in booked_apts]
    available_slots = [slot for slot in time_slots if slot not in booked_slots]
    
    return {
        "doctor_id": doctor_id,
        "date": date,
        "available_slots": available_slots,
        "total_slots": len(available_slots),
    }
