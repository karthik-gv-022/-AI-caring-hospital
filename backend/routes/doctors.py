"""Doctor routes"""
from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy.orm import Session
import json

from database import get_db
from models import Doctor

router = APIRouter(prefix="/api", tags=["doctors"])


# Response Model
class DoctorResponse(BaseModel):
    id: str
    name: str
    specialty: str
    phone: str | None = None
    email: str | None = None
    is_available: bool
    available_slots: int | None = None
    next_available: str | None = None
    rating: float | None = None
    experience_years: int | None = None

    class Config:
        from_attributes = True


# Helper to convert ORM model to response dict
def doctor_to_dict(doc: Doctor) -> dict:
    slots = []
    try:
        if doc.available_slots:
            slots = json.loads(doc.available_slots)
            if not isinstance(slots, list):
                slots = []
    except Exception:
        slots = []

    return {
        "id": doc.id,
        "name": doc.full_name or "",
        "specialty": doc.specialization or "",
        "phone": doc.phone or "",
        "email": doc.email or "",
        "is_available": len(slots) > 0,
        "available_slots": len(slots) if slots else None,
        "next_available": slots[0] if slots else None,
        "rating": None,
        "experience_years": None,
    }


def seed_doctors(db: Session):
    """Seed initial doctors if table is empty"""
    if db.query(Doctor).count() == 0:
        sample_doctors = [
            Doctor(
                id="doc_1",
                full_name="Dr. John Smith",
                specialization="Cardiology",
                phone="+1 555-0101",
                email="john.smith@hospital.com",
                available_slots=json.dumps([
                    "2026-01-12 10:00",
                    "2026-01-12 11:00",
                    "2026-01-12 14:00",
                ]),
            ),
            Doctor(
                id="doc_2",
                full_name="Dr. Sarah Johnson",
                specialization="Neurology",
                phone="+1 555-0102",
                email="sarah.johnson@hospital.com",
                available_slots=json.dumps(["2026-01-12 09:30", "2026-01-12 13:00"]),
            ),
            Doctor(
                id="doc_3",
                full_name="Dr. Michael Chen",
                specialization="Orthopedics",
                phone="+1 555-0103",
                email="michael.chen@hospital.com",
                available_slots=json.dumps([]),
            ),
            Doctor(
                id="doc_4",
                full_name="Dr. Emma Wilson",
                specialization="Pediatrics",
                phone="+1 555-0104",
                email="emma.wilson@hospital.com",
                available_slots=json.dumps(["2026-01-13 10:00"]),
            ),
            Doctor(
                id="doc_5",
                full_name="Dr. Robert Brown",
                specialization="General Practice",
                phone="+1 555-0105",
                email="robert.brown@hospital.com",
                available_slots=json.dumps(["2026-01-12 16:00"]),
            ),
        ]
        for doc in sample_doctors:
            db.add(doc)
        db.commit()


@router.get("/doctors/specialties")
async def get_specialties(db: Session = Depends(get_db)):
    """Get list of available specialties"""
    seed_doctors(db)  # Ensure doctors exist
    doctors = db.query(Doctor).all()
    specialties = list(set(d.specialty for d in doctors))
    return {"specialties": sorted(specialties)}


@router.get("/doctors", response_model=List[DoctorResponse])
async def get_doctors(
    specialty: Optional[str] = None,
    name: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all doctors with optional filtering"""
    seed_doctors(db)  # Ensure doctors exist
    
    query = db.query(Doctor)
    
    if specialty:
        query = query.filter(Doctor.specialization.ilike(f"%{specialty}%"))
    
    if name:
        query = query.filter(Doctor.full_name.ilike(f"%{name}%"))
    
    doctors = query.all()
    return [doctor_to_dict(d) for d in doctors]


@router.get("/doctors/{doctor_id}", response_model=DoctorResponse)
async def get_doctor(doctor_id: str, db: Session = Depends(get_db)):
    """Get single doctor details"""
    doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doctor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor not found"
        )
    return doctor_to_dict(doctor)
