"""
ML API Endpoints - FastAPI Integration
Converted from Flask to FastAPI for compatibility with FastAPI backend
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import joblib
import os
import numpy as np
from datetime import datetime

# Create FastAPI router
router = APIRouter(prefix="/api/ml", tags=["ml"])

# Model paths
MODELS_DIR = os.path.join(os.path.dirname(__file__), '../../ml/models')

# Load models
disease_risk_model = None
disease_risk_preprocessor = None
noshow_model = None
queue_wait_model = None

try:
    if os.path.exists(os.path.join(MODELS_DIR, 'disease_risk_model.pkl')):
        disease_risk_model = joblib.load(os.path.join(MODELS_DIR, 'disease_risk_model.pkl'))
    if os.path.exists(os.path.join(MODELS_DIR, 'disease_risk_preprocessor.pkl')):
        disease_risk_preprocessor = joblib.load(os.path.join(MODELS_DIR, 'disease_risk_preprocessor.pkl'))
    
    if os.path.exists(os.path.join(MODELS_DIR, 'noshow_prediction_model.pkl')):
        noshow_model = joblib.load(os.path.join(MODELS_DIR, 'noshow_prediction_model.pkl'))
    
    if os.path.exists(os.path.join(MODELS_DIR, 'queue_wait_model.pkl')):
        queue_wait_model = joblib.load(os.path.join(MODELS_DIR, 'queue_wait_model.pkl'))
    
    print("✅ ML models loaded successfully")
except Exception as e:
    print(f"⚠️ Warning: Could not load ML models: {e}")
    print("    Train models first using: python ml/scripts/train_all.py")


# ============================================================================
# PYDANTIC MODELS (Request/Response Schemas)
# ============================================================================

class DiseaseRiskRequest(BaseModel):
    """Request model for disease risk prediction"""
    age: int
    blood_pressure: str  # Format: "130/85"
    glucose: float
    cholesterol: float
    bmi: float
    heart_rate: float
    smoking: str  # "yes" or "no"
    diabetes: str  # "yes" or "no"


class DiseaseRiskResponse(BaseModel):
    """Response model for disease risk prediction"""
    risk_level: str
    risk_score: int
    confidence: float
    probabilities: Dict[str, float]
    risk_factors: List[str]
    recommendations: List[str]
    timestamp: str


class NoShowRequest(BaseModel):
    """Request model for no-show prediction"""
    age: int
    appointment_hour: int
    days_until_appointment: int
    previous_noshow: int
    distance_km: float
    appointment_type: Optional[str] = "checkup"


class NoShowResponse(BaseModel):
    """Response model for no-show prediction"""
    will_noshow: bool
    noshow_probability: float
    risk_level: str
    interventions: List[str]


class QueueWaitRequest(BaseModel):
    """Request model for queue wait prediction"""
    current_queue_size: int
    doctor_specialty: str
    time_of_day: str  # "morning", "afternoon", "evening"


class QueueWaitResponse(BaseModel):
    """Response model for queue wait prediction"""
    estimated_wait_minutes: float
    queue_position: int
    recommendation: str


class HealthCheckResponse(BaseModel):
    """Response model for health check"""
    status: str
    models: Dict[str, str]


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_disease_risk_recommendations(age, glucose, cholesterol, bmi, smoking, diabetes):
    """Generate personalized health recommendations based on metrics"""
    recommendations = []
    
    if age > 50:
        recommendations.append("Regular health checkups recommended due to age group")
    if glucose > 120:
        recommendations.append("Monitor glucose levels - consult with endocrinologist")
    if cholesterol > 200:
        recommendations.append("Reduce cholesterol intake - increase cardiovascular exercise")
    if bmi > 25:
        recommendations.append("Weight management program recommended - consult nutritionist")
    if smoking.lower() == "yes":
        recommendations.append("Smoking cessation support recommended")
    if diabetes.lower() == "yes":
        recommendations.append("Regular diabetes management and monitoring needed")
    
    if not recommendations:
        recommendations.append("Maintain current healthy lifestyle and regular checkups")
    
    return recommendations


def get_noshow_interventions(probability):
    """Generate interventions to reduce no-show based on probability"""
    interventions = []
    
    if probability > 0.6:
        interventions.append("Send reminder SMS 24 hours before")
        interventions.append("Call patient 2 hours before appointment")
        interventions.append("Consider video consultation option")
    elif probability > 0.4:
        interventions.append("Send reminder SMS 24 hours before")
        interventions.append("Send email reminder")
    else:
        interventions.append("Standard reminder email")
    
    return interventions


# ============================================================================
# DISEASE RISK PREDICTION ENDPOINT
# ============================================================================

@router.post("/predict/disease-risk", response_model=DiseaseRiskResponse)
async def predict_disease_risk(request: DiseaseRiskRequest):
    """
    Predict disease risk based on patient health metrics
    
    Returns risk level (Low/Medium/High), risk score, and personalized recommendations.
    """
    if not disease_risk_model:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Disease risk model not loaded. Train models first with: python ml/scripts/train_all.py"
        )
    
    try:
        # Extract features for prediction
        bp_systolic = float(request.blood_pressure.split('/')[0])
        bp_diastolic = float(request.blood_pressure.split('/')[1])
        
        features = np.array([
            request.age,
            bp_systolic,
            bp_diastolic,
            request.glucose,
            request.cholesterol,
            request.bmi,
            request.heart_rate,
            1 if request.smoking.lower() == "yes" else 0,
            1 if request.diabetes.lower() == "yes" else 0
        ]).reshape(1, -1)
        
        # Make prediction
        X = features
        if disease_risk_preprocessor:
            try:
                X = disease_risk_preprocessor.normalize_features(X, fit=False)
            except:
                pass  # Use raw features if preprocessing fails
        
        prediction = disease_risk_model.predict(X)[0]
        
        try:
            probabilities = disease_risk_model.predict_proba(X)[0]
            max_prob = np.max(probabilities)
        except:
            probabilities = [0.33, 0.33, 0.34]
            max_prob = 0.34
        
        # Map to risk levels
        risk_levels = ["Low Risk", "Medium Risk", "High Risk"]
        risk_level = risk_levels[int(prediction)] if int(prediction) < 3 else "High Risk"
        risk_score = int(max_prob * 100)
        
        # Identify risk factors
        risk_factors = []
        if request.age > 50:
            risk_factors.append("age")
        if request.glucose > 120:
            risk_factors.append("glucose")
        if request.cholesterol > 200:
            risk_factors.append("cholesterol")
        if request.bmi > 25:
            risk_factors.append("bmi")
        if request.smoking.lower() == "yes":
            risk_factors.append("smoking")
        if request.diabetes.lower() == "yes":
            risk_factors.append("diabetes")
        
        recommendations = get_disease_risk_recommendations(
            request.age, request.glucose, request.cholesterol,
            request.bmi, request.smoking, request.diabetes
        )
        
        return DiseaseRiskResponse(
            risk_level=risk_level,
            risk_score=risk_score,
            confidence=float(max_prob),
            probabilities={
                "low": float(probabilities[0] if len(probabilities) > 0 else 0.33),
                "medium": float(probabilities[1] if len(probabilities) > 1 else 0.33),
                "high": float(probabilities[2] if len(probabilities) > 2 else 0.34)
            },
            risk_factors=risk_factors,
            recommendations=recommendations,
            timestamp=datetime.now().isoformat()
        )
    
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=f"Invalid input format: {str(ve)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


# ============================================================================
# NO-SHOW PREDICTION ENDPOINT
# ============================================================================

@router.post("/predict/no-show", response_model=NoShowResponse)
async def predict_no_show(request: NoShowRequest):
    """
    Predict if patient will miss their appointment (no-show probability)
    
    Returns probability, risk level, and interventions to reduce no-shows.
    """
    if not noshow_model:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="No-show model not loaded. Train models first."
        )
    
    try:
        features = np.array([
            request.age,
            request.appointment_hour,
            request.days_until_appointment,
            request.previous_noshow,
            request.distance_km
        ]).reshape(1, -1)
        
        prediction = noshow_model.predict(features)[0]
        
        try:
            probability = noshow_model.predict_proba(features)[0][1]
        except:
            probability = 0.5
        
        # Determine risk level
        if probability > 0.6:
            risk_level = "High"
        elif probability > 0.4:
            risk_level = "Medium"
        else:
            risk_level = "Low"
        
        will_noshow = probability > 0.5
        interventions = get_noshow_interventions(probability)
        
        return NoShowResponse(
            will_noshow=will_noshow,
            noshow_probability=float(probability),
            risk_level=risk_level,
            interventions=interventions
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


# ============================================================================
# QUEUE WAIT TIME PREDICTION ENDPOINT
# ============================================================================

@router.post("/predict/queue-wait", response_model=QueueWaitResponse)
async def predict_queue_wait(request: QueueWaitRequest):
    """
    Predict estimated queue wait time in minutes
    
    Returns estimated wait time, queue position, and recommendation.
    """
    if not queue_wait_model:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Queue wait model not loaded. Train models first."
        )
    
    try:
        # Map time of day to numeric value
        time_mapping = {"morning": 1, "afternoon": 2, "evening": 3}
        time_numeric = time_mapping.get(request.time_of_day.lower(), 2)
        
        features = np.array([
            request.current_queue_size,
            time_numeric
        ]).reshape(1, -1)
        
        wait_time = queue_wait_model.predict(features)[0]
        
        # Generate recommendation based on wait time
        if wait_time < 15:
            recommendation = "Short wait expected - proceed with appointment"
        elif wait_time < 30:
            recommendation = "Moderate wait expected - you can proceed or reschedule"
        else:
            recommendation = "Long wait expected - consider rescheduling for better time"
        
        return QueueWaitResponse(
            estimated_wait_minutes=float(wait_time),
            queue_position=request.current_queue_size,
            recommendation=recommendation
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


# ============================================================================
# HEALTH CHECK ENDPOINT
# ============================================================================

@router.get("/health", response_model=HealthCheckResponse)
async def ml_health():
    """
    Check ML service health and model availability
    """
    return HealthCheckResponse(
        status="operational",
        models={
            "disease_risk": "loaded" if disease_risk_model else "not_loaded",
            "noshow": "loaded" if noshow_model else "not_loaded",
            "queue_wait": "loaded" if queue_wait_model else "not_loaded"
        }
    )
