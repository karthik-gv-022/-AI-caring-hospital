"""Appointment routes"""
from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy.orm import Session

from database import get_db
from models import Appointment

router = APIRouter(prefix="/api", tags=["appointments"])


# Request/Response Models
class AppointmentRequest(BaseModel):
    patient_id: str
    doctor_id: str
    scheduled_date: str
    scheduled_time: str
    symptoms: Optional[str] = ""


class AppointmentResponse(BaseModel):
    id: str
    patient_id: str
    doctor_id: str
    scheduled_date: str
    scheduled_time: str
    symptoms: str
    status: str
    created_at: Optional[str] = None

    class Config:
        from_attributes = True


# Helper to convert ORM model to response dict
def appointment_to_dict(apt: Appointment) -> dict:
    return {
        "id": apt.id,
        "patient_id": apt.patient_id,
        "doctor_id": apt.doctor_id,
        "scheduled_date": apt.scheduled_date,
        "scheduled_time": apt.scheduled_time,
        "symptoms": apt.symptoms or "",
        "status": apt.status,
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
    """Book a new appointment"""
    new_apt = Appointment(
        patient_id=request.patient_id,
        doctor_id=request.doctor_id,
        scheduled_date=request.scheduled_date,
        scheduled_time=request.scheduled_time,
        symptoms=request.symptoms or "",
        status="pending"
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
    
    apt.status = "cancelled"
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
