"""Queue management routes"""
from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db
from models import QueueEntry

router = APIRouter(prefix="/api", tags=["queue"])


# Request/Response Models
class QueueEntryResponse(BaseModel):
    patient_id: str
    doctor_id: str
    queue_number: int
    status: str
    joined_at: str
    estimated_wait_time: int

    class Config:
        from_attributes = True


class JoinQueueRequest(BaseModel):
    patient_id: str
    doctor_id: str


# Helper to convert ORM model to dict
def queue_entry_to_dict(entry: QueueEntry) -> dict:
    return {
        "patient_id": entry.patient_id,
        "doctor_id": entry.doctor_id,
        "queue_number": entry.queue_number,
        "status": entry.status,
        "joined_at": entry.joined_at.isoformat() if entry.joined_at else None,
        "estimated_wait_time": entry.estimated_wait_time or 0
    }


@router.get("/queue/{patient_id}")
async def get_queue_status(patient_id: str, db: Session = Depends(get_db)):
    """Get patient's queue status"""
    entry = db.query(QueueEntry).filter(
        QueueEntry.patient_id == patient_id,
        QueueEntry.status != "completed"
    ).first()
    
    if not entry:
        return {
            "success": False,
            "message": "Patient not in any queue"
        }
    
    # Calculate position in queue
    position = db.query(QueueEntry).filter(
        QueueEntry.doctor_id == entry.doctor_id,
        QueueEntry.queue_number < entry.queue_number,
        QueueEntry.status == "waiting"
    ).count() + 1
    
    return {
        "success": True,
        "queue_id": entry.id,
        "queue_number": entry.queue_number,
        "status": entry.status,
        "joined_at": entry.joined_at.isoformat() if entry.joined_at else None,
        "estimated_wait_time": entry.estimated_wait_time,
        "position": position
    }


@router.post("/queue/join")
async def join_queue(request: JoinQueueRequest, db: Session = Depends(get_db)):
    """Join doctor's queue"""
    # Check if patient is already in an active queue
    existing = db.query(QueueEntry).filter(
        QueueEntry.patient_id == request.patient_id,
        QueueEntry.status.notin_(["completed", "cancelled"])
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Patient already in a queue"
        )
    
    # Get next queue number for this doctor
    max_queue = db.query(func.max(QueueEntry.queue_number)).filter(
        QueueEntry.doctor_id == request.doctor_id
    ).scalar() or 0
    queue_number = max_queue + 1
    
    # Create new queue entry
    new_entry = QueueEntry(
        patient_id=request.patient_id,
        doctor_id=request.doctor_id,
        queue_number=queue_number,
        status="waiting",
        estimated_wait_time=queue_number * 15  # 15 minutes per patient
    )
    db.add(new_entry)
    db.commit()
    db.refresh(new_entry)
    
    return {
        "success": True,
        "queue_id": new_entry.id,
        "queue_number": queue_number,
        "estimated_wait_time": new_entry.estimated_wait_time,
        "message": f"Joined queue. Your position: {queue_number}"
    }


@router.post("/queue/{patient_id}/leave")
async def leave_queue(patient_id: str, db: Session = Depends(get_db)):
    """Leave queue"""
    entry = db.query(QueueEntry).filter(
        QueueEntry.patient_id == patient_id,
        QueueEntry.status != "completed"
    ).first()
    
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not in queue"
        )
    
    entry.status = "cancelled"
    db.commit()
    
    return {
        "success": True,
        "message": "Left the queue"
    }


@router.get("/doctors/{doctor_id}/queue")
async def get_doctor_queue(doctor_id: str, db: Session = Depends(get_db)):
    """Get all patients in doctor's queue"""
    entries = db.query(QueueEntry).filter(
        QueueEntry.doctor_id == doctor_id,
        QueueEntry.status == "waiting"
    ).order_by(QueueEntry.queue_number).all()
    
    return {
        "doctor_id": doctor_id,
        "queue_count": len(entries),
        "queue": [queue_entry_to_dict(e) for e in entries]
    }
