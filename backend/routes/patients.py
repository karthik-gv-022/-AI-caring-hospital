"""Patient routes"""
from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from sqlalchemy.orm import Session

from database import get_db
from models import Patient, User
from routes.auth import get_current_user

router = APIRouter(prefix="/api", tags=["patients"])


# Request/Response Models
class PatientCreate(BaseModel):
    email: EmailStr
    full_name: str
    phone: str
    date_of_birth: str
    blood_type: Optional[str] = None
    allergies: Optional[str] = ""


class PatientResponse(BaseModel):
    id: str
    email: str
    full_name: str
    phone: str
    date_of_birth: str
    blood_type: Optional[str] = None
    allergies: Optional[str] = ""
    created_at: Optional[str] = None

    class Config:
        from_attributes = True  # Allows ORM model conversion


class PatientUpdate(BaseModel):
    phone: Optional[str] = None
    blood_type: Optional[str] = None
    allergies: Optional[str] = None


# Helper to convert ORM model to response dict
def patient_to_dict(patient: Patient) -> dict:
    return {
        "id": patient.id,
        "email": patient.email,
        "full_name": patient.full_name,
        "phone": patient.phone,
        "date_of_birth": patient.date_of_birth,
        "blood_type": patient.blood_type,
        "allergies": patient.allergies or "",
        "created_at": patient.created_at.isoformat() if patient.created_at else None
    }


@router.get("/patients", response_model=List[PatientResponse])
async def get_patients(db: Session = Depends(get_db)):
    """Get all patients (admin only)"""
    patients = db.query(Patient).all()
    return [patient_to_dict(p) for p in patients]


@router.get("/patients/profile")
async def get_patient_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current patient's profile"""
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    # Find patient by email
    patient = db.query(Patient).filter(Patient.email == current_user.email).first()
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient profile not found"
        )
    
    return patient_to_dict(patient)


@router.get("/patients/{patient_id}", response_model=PatientResponse)
async def get_patient(patient_id: str, db: Session = Depends(get_db)):
    """Get single patient details"""
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    return patient_to_dict(patient)


@router.post("/patients", response_model=PatientResponse)
async def create_patient(request: PatientCreate, db: Session = Depends(get_db)):
    """Create new patient"""
    # Check if patient already exists
    existing = db.query(Patient).filter(Patient.email == request.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Patient already registered"
        )
    
    # Create new patient
    new_patient = Patient(
        email=request.email,
        full_name=request.full_name,
        phone=request.phone,
        date_of_birth=request.date_of_birth,
        blood_type=request.blood_type,
        allergies=request.allergies or ""
    )
    db.add(new_patient)
    db.commit()
    db.refresh(new_patient)
    
    return patient_to_dict(new_patient)


@router.put("/patients/{patient_id}", response_model=PatientResponse)
async def update_patient(
    patient_id: str,
    request: PatientUpdate,
    db: Session = Depends(get_db)
):
    """Update patient information"""
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    # Update fields if provided
    if request.phone is not None:
        patient.phone = request.phone
    if request.blood_type is not None:
        patient.blood_type = request.blood_type
    if request.allergies is not None:
        patient.allergies = request.allergies
    
    db.commit()
    db.refresh(patient)
    
    return patient_to_dict(patient)


@router.get("/patients/{patient_id}/medical-records")
async def get_medical_records(patient_id: str, db: Session = Depends(get_db)):
    """Get patient's medical records"""
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    # TODO: Replace with real medical records from database
    return {
        "patient_id": patient_id,
        "records": [
            {
                "date": "2025-01-05",
                "doctor": "Dr. John Smith",
                "diagnosis": "Common Cold",
                "notes": "Rest and hydration recommended",
                "prescription": ["Cough syrup", "Throat lozenges"]
            }
        ]
    }
