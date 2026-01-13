"""Pharmacy routes"""
from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
import json

from database import get_db
from models import Medicine, PharmacyOrder

router = APIRouter(prefix="/api", tags=["pharmacy"])


# Request/Response Models
class MedicineResponse(BaseModel):
    id: str
    name: str
    dosage: str
    price: float
    stock: int
    description: str

    class Config:
        from_attributes = True


class OrderItem(BaseModel):
    medicine_id: str
    quantity: int


class PharmacyOrderRequest(BaseModel):
    items: List[OrderItem]
    patient_id: str
    delivery_address: Optional[str] = None


class OrderResponse(BaseModel):
    id: str
    patient_id: str
    items: list
    total_price: float
    status: str
    created_at: str
    estimated_delivery: Optional[str] = None


# Helper functions
def medicine_to_dict(med: Medicine) -> dict:
    return {
        "id": med.id,
        "name": med.name,
        "dosage": med.dosage or "",
        "price": float(med.price) if med.price else 0.0,
        "stock": med.stock or 0,
        "description": med.description or ""
    }


def order_to_dict(order: PharmacyOrder) -> dict:
    return {
        "id": order.id,
        "patient_id": order.patient_id,
        "items": json.loads(order.items_json) if order.items_json else [],
        "total_price": float(order.total_price) if order.total_price else 0.0,
        "status": order.status,
        "created_at": order.created_at.isoformat() if order.created_at else None,
        "estimated_delivery": order.estimated_delivery,
        "delivery_address": order.delivery_address
    }


def seed_medicines(db: Session):
    """Seed initial medicines if table is empty"""
    if db.query(Medicine).count() == 0:
        sample_medicines = [
            Medicine(id="med_1", name="Aspirin", dosage="500mg", price="5.99", stock=100, description="Pain reliever and fever reducer"),
            Medicine(id="med_2", name="Ibuprofen", dosage="200mg", price="7.99", stock=80, description="Anti-inflammatory pain reliever"),
            Medicine(id="med_3", name="Amoxicillin", dosage="250mg", price="12.99", stock=50, description="Antibiotic for bacterial infections"),
            Medicine(id="med_4", name="Cetirizine", dosage="10mg", price="8.99", stock=120, description="Allergy relief"),
            Medicine(id="med_5", name="Omeprazole", dosage="20mg", price="10.99", stock=60, description="Acid reflux treatment"),
        ]
        for med in sample_medicines:
            db.add(med)
        db.commit()


@router.get("/medicines", response_model=List[MedicineResponse])
async def get_medicines(search: Optional[str] = None, db: Session = Depends(get_db)):
    """Get all available medicines"""
    seed_medicines(db)
    
    query = db.query(Medicine)
    
    if search:
        query = query.filter(
            Medicine.name.ilike(f"%{search}%") | 
            Medicine.description.ilike(f"%{search}%")
        )
    
    medicines = query.all()
    return [medicine_to_dict(m) for m in medicines]


@router.get("/medicines/{medicine_id}", response_model=MedicineResponse)
async def get_medicine(medicine_id: str, db: Session = Depends(get_db)):
    """Get single medicine details"""
    medicine = db.query(Medicine).filter(Medicine.id == medicine_id).first()
    if not medicine:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Medicine not found"
        )
    return medicine_to_dict(medicine)


@router.get("/pharmacy/orders", response_model=List[OrderResponse])
async def get_orders(patient_id: Optional[str] = None, db: Session = Depends(get_db)):
    """Get pharmacy orders"""
    query = db.query(PharmacyOrder)
    
    if patient_id:
        query = query.filter(PharmacyOrder.patient_id == patient_id)
    
    orders = query.all()
    return [order_to_dict(o) for o in orders]


@router.post("/pharmacy/orders", response_model=OrderResponse)
async def create_order(request: PharmacyOrderRequest, db: Session = Depends(get_db)):
    """Create pharmacy order"""
    seed_medicines(db)
    
    total_price = 0.0
    order_items = []
    
    # Validate and process items
    for item in request.items:
        medicine = db.query(Medicine).filter(Medicine.id == item.medicine_id).first()
        if not medicine:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Medicine {item.medicine_id} not found"
            )
        
        if medicine.stock < item.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient stock for {medicine.name}"
            )
        
        # Deduct from stock
        medicine.stock -= item.quantity
        
        price = float(medicine.price) if medicine.price else 0.0
        item_total = price * item.quantity
        total_price += item_total
        
        order_items.append({
            "medicine_id": item.medicine_id,
            "medicine_name": medicine.name,
            "quantity": item.quantity,
            "price": price,
            "subtotal": item_total
        })
    
    # Calculate estimated delivery (3 days from now)
    estimated_delivery = (datetime.utcnow() + timedelta(days=3)).strftime("%Y-%m-%d")
    
    new_order = PharmacyOrder(
        patient_id=request.patient_id,
        items_json=json.dumps(order_items),
        total_price=str(total_price),
        status="pending",
        delivery_address=request.delivery_address,
        estimated_delivery=estimated_delivery
    )
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    
    return order_to_dict(new_order)


@router.get("/pharmacy/orders/{order_id}")
async def track_order(order_id: str, db: Session = Depends(get_db)):
    """Track pharmacy order"""
    order = db.query(PharmacyOrder).filter(PharmacyOrder.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    return order_to_dict(order)


@router.post("/pharmacy/orders/{order_id}/cancel")
async def cancel_order(order_id: str, db: Session = Depends(get_db)):
    """Cancel pharmacy order"""
    order = db.query(PharmacyOrder).filter(PharmacyOrder.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    if order.status not in ["pending", "processing"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel order with status {order.status}"
        )
    
    # Restore stock
    items = json.loads(order.items_json) if order.items_json else []
    for item in items:
        medicine = db.query(Medicine).filter(Medicine.id == item["medicine_id"]).first()
        if medicine:
            medicine.stock += item["quantity"]
    
    order.status = "cancelled"
    db.commit()
    
    return {
        "message": "Order cancelled successfully",
        "order": order_to_dict(order)
    }
