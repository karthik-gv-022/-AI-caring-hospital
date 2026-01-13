"""
ML API Endpoints Integration
Add these routes to your Flask backend (backend/routes/ml.py)
"""

from flask import Blueprint, request, jsonify
import joblib
import os
import numpy as np
from datetime import datetime
import sys

# Create blueprint
ml_bp = Blueprint('ml', __name__, url_prefix='/api/ml')

# Model paths
MODELS_DIR = os.path.join(os.path.dirname(__file__), '../../ml/models')

# Load models
try:
    disease_risk_model = joblib.load(os.path.join(MODELS_DIR, 'disease_risk_model.pkl'))
    disease_risk_preprocessor = joblib.load(os.path.join(MODELS_DIR, 'disease_risk_preprocessor.pkl'))
    
    noshow_model = joblib.load(os.path.join(MODELS_DIR, 'noshow_prediction_model.pkl'))
    
    queue_wait_model = joblib.load(os.path.join(MODELS_DIR, 'queue_wait_model.pkl'))
    
    print("✅ All ML models loaded successfully")
except Exception as e:
    print(f"⚠️ Warning: Could not load ML models: {e}")
    print("    Train models first using: python ml/scripts/train_all.py")


# ============================================================================
# DISEASE RISK PREDICTION ENDPOINT
# ============================================================================

@ml_bp.route('/predict/disease-risk', methods=['POST'])
def predict_disease_risk():
    """
    Predict disease risk based on patient health metrics
    
    Expected JSON:
    {
        "age": 55,
        "blood_pressure": "130/85",
        "glucose": 125,
        "cholesterol": 210,
        "bmi": 28.5,
        "heart_rate": 75,
        "smoking": "yes",
        "diabetes": "no"
    }
    
    Returns:
    {
        "risk_level": "Medium",
        "risk_score": 55,
        "risk_factors": ["age", "glucose", "cholesterol"],
        "recommendations": ["Increase exercise", "Monitor glucose levels"]
    }
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['age', 'blood_pressure', 'glucose', 'cholesterol', 
                          'bmi', 'heart_rate', 'smoking', 'diabetes']
        
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing field: {field}'}), 400
        
        # Preprocess input
        import pandas as pd
        
        input_df = pd.DataFrame([data])
        X = disease_risk_preprocessor.preprocess_patient_data(input_df)
        X_normalized = disease_risk_preprocessor.normalize_features(X, fit=False)
        
        # Predict
        prediction = disease_risk_model.predict(X_normalized)[0]
        probabilities = disease_risk_model.predict_proba(X_normalized)[0]
        
        # Map to risk levels
        risk_levels = ['Low Risk', 'Medium Risk', 'High Risk']
        risk_level = risk_levels[prediction]
        
        # Calculate risk score (0-100)
        max_prob = np.max(probabilities)
        risk_score = int(max_prob * 100)
        
        # Generate recommendations
        recommendations = get_disease_risk_recommendations(
            age=data['age'],
            glucose=data['glucose'],
            cholesterol=data['cholesterol'],
            bmi=data['bmi'],
            smoking=data['smoking'],
            diabetes=data['diabetes']
        )
        
        return jsonify({
            'success': True,
            'risk_level': risk_level,
            'risk_score': risk_score,
            'confidence': float(max_prob),
            'probabilities': {
                'low': float(probabilities[0]),
                'medium': float(probabilities[1]),
                'high': float(probabilities[2])
            },
            'recommendations': recommendations,
            'timestamp': datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@ml_bp.route('/predict/disease-risk-batch', methods=['POST'])
def predict_disease_risk_batch():
    """
    Predict disease risk for multiple patients
    
    Expected JSON:
    {
        "patients": [
            {
                "patient_id": "P1001",
                "age": 55,
                ...
            },
            ...
        ]
    }
    """
    try:
        data = request.get_json()
        patients = data.get('patients', [])
        
        results = []
        for patient in patients:
            # Reuse single prediction logic
            request.json = patient
            response = predict_disease_risk()
            
            if response[1] == 200:
                result = response[0].get_json()
                result['patient_id'] = patient.get('patient_id')
                results.append(result)
        
        return jsonify({
            'success': True,
            'total': len(patients),
            'results': results
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# APPOINTMENT NO-SHOW PREDICTION ENDPOINT
# ============================================================================

@ml_bp.route('/predict/noshow', methods=['POST'])
def predict_noshow():
    """
    Predict if patient will miss appointment
    
    Expected JSON:
    {
        "age": 45,
        "appointment_hour": 14,
        "days_until_appointment": 5,
        "previous_noshow": 0,
        "distance_km": 15.5,
        "appointment_type": "checkup"
    }
    
    Returns:
    {
        "will_noshow": false,
        "noshow_probability": 0.25,
        "risk_level": "Low",
        "interventions": ["Send reminder SMS", "Confirm appointment"]
    }
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['age', 'appointment_hour', 'days_until_appointment',
                          'previous_noshow', 'distance_km', 'appointment_type']
        
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing field: {field}'}), 400
        
        # Map appointment type
        appt_type_map = {'follow_up': 0, 'checkup': 1, 'specialist': 2}
        appointment_type_encoded = appt_type_map.get(data['appointment_type'].lower(), 1)
        
        # Prepare features in correct order
        features = np.array([[
            data['age'],
            data['appointment_hour'],
            data['days_until_appointment'],
            data['previous_noshow'],
            data['distance_km'],
            appointment_type_encoded
        ]])
        
        # Predict
        prediction = noshow_model.predict(features)[0]
        probability = noshow_model.predict_proba(features)[0]
        
        noshow_prob = float(probability[1])
        will_noshow = bool(prediction == 1)
        
        # Determine risk level
        if noshow_prob < 0.3:
            risk_level = 'Low'
        elif noshow_prob < 0.6:
            risk_level = 'Medium'
        else:
            risk_level = 'High'
        
        # Generate interventions
        interventions = get_noshow_interventions(
            noshow_prob=noshow_prob,
            days_until=data['days_until_appointment'],
            distance=data['distance_km'],
            previous_noshow=data['previous_noshow']
        )
        
        return jsonify({
            'success': True,
            'will_noshow': will_noshow,
            'noshow_probability': noshow_prob,
            'risk_level': risk_level,
            'interventions': interventions,
            'timestamp': datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# QUEUE WAIT TIME PREDICTION ENDPOINT
# ============================================================================

@ml_bp.route('/predict/queue-wait', methods=['POST'])
def predict_queue_wait():
    """
    Predict queue wait time
    
    Expected JSON:
    {
        "patients_in_queue": 8,
        "avg_service_time": 25.5,
        "hour_of_day": 14,
        "day_of_week": 2,
        "doctor_experience": 10,
        "appointment_type": "regular"
    }
    
    Returns:
    {
        "estimated_wait_minutes": 32,
        "confidence": 0.85,
        "factors": {
            "queue_length": "high_impact",
            "service_time": "medium_impact"
        }
    }
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['patients_in_queue', 'avg_service_time', 'hour_of_day',
                          'day_of_week', 'doctor_experience', 'appointment_type']
        
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing field: {field}'}), 400
        
        # Map appointment type
        appt_type_map = {'regular': 0, 'urgent': 1, 'follow_up': 2}
        appointment_type_encoded = appt_type_map.get(data['appointment_type'].lower(), 0)
        
        # Prepare features in correct order
        features = np.array([[
            data['patients_in_queue'],
            data['avg_service_time'],
            data['hour_of_day'],
            data['day_of_week'],
            data['doctor_experience'],
            appointment_type_encoded
        ]])
        
        # Predict
        predicted_wait = queue_wait_model.predict(features)[0]
        predicted_wait = max(predicted_wait, 0)  # Ensure non-negative
        
        return jsonify({
            'success': True,
            'estimated_wait_minutes': float(round(predicted_wait, 2)),
            'estimated_wait_formatted': format_minutes(predicted_wait),
            'timestamp': datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# COMBINED ANALYSIS ENDPOINT
# ============================================================================

@ml_bp.route('/analyze/patient', methods=['POST'])
def analyze_patient():
    """
    Comprehensive patient analysis combining all models
    
    Expected JSON:
    {
        "patient_id": "P1001",
        "health_data": { ... },
        "appointment_data": { ... }
    }
    """
    try:
        data = request.get_json()
        
        # Extract data
        health_data = data.get('health_data', {})
        appointment_data = data.get('appointment_data', {})
        
        # Combine analyses
        results = {
            'patient_id': data.get('patient_id'),
            'analysis_timestamp': datetime.now().isoformat()
        }
        
        # Disease risk
        if health_data:
            health_response = predict_disease_risk()
            if health_response[1] == 200:
                results['disease_risk'] = health_response[0].get_json()
        
        # No-show risk
        if appointment_data:
            noshow_response = predict_noshow()
            if noshow_response[1] == 200:
                results['noshow_risk'] = noshow_response[0].get_json()
        
        return jsonify({
            'success': True,
            'patient_analysis': results
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_disease_risk_recommendations(age, glucose, cholesterol, bmi, smoking, diabetes):
    """Generate recommendations based on risk factors"""
    recommendations = []
    
    if age > 60:
        recommendations.append("Schedule regular health checkups")
    
    if glucose > 150:
        recommendations.append("Monitor glucose levels regularly")
        recommendations.append("Consult endocrinologist for diabetes management")
    
    if cholesterol > 200:
        recommendations.append("Reduce saturated fat intake")
        recommendations.append("Increase physical activity")
    
    if bmi > 30:
        recommendations.append("Engage in regular exercise program")
        recommendations.append("Consult nutrition specialist for weight management")
    
    if smoking.lower() == 'yes':
        recommendations.append("Consider smoking cessation program")
    
    if diabetes.lower() == 'yes':
        recommendations.append("Regular diabetes monitoring and medication")
    
    if not recommendations:
        recommendations.append("Maintain current healthy lifestyle")
    
    return recommendations


def get_noshow_interventions(noshow_prob, days_until, distance, previous_noshow):
    """Generate interventions to reduce no-show rate"""
    interventions = []
    
    if noshow_prob > 0.6:
        interventions.append("Send SMS reminder 48 hours before")
        interventions.append("Call patient 24 hours before appointment")
        interventions.append("Offer video consultation as alternative")
    
    if noshow_prob > 0.3:
        interventions.append("Send SMS reminder 24 hours before")
        interventions.append("Confirm appointment via email")
    
    if previous_noshow == 1:
        interventions.append("Mark as high-risk patient")
        interventions.append("Require pre-appointment confirmation")
    
    if distance > 20:
        interventions.append("Provide transportation assistance")
        interventions.append("Offer free parking or ride-sharing")
    
    if days_until < 3:
        interventions.append("Send urgent reminder")
    
    if not interventions:
        interventions.append("Standard appointment confirmation")
    
    return interventions


def format_minutes(minutes):
    """Format minutes to human-readable string"""
    minutes = int(minutes)
    if minutes < 60:
        return f"{minutes} minutes"
    else:
        hours = minutes // 60
        mins = minutes % 60
        if mins == 0:
            return f"{hours} hour{'s' if hours > 1 else ''}"
        else:
            return f"{hours}h {mins}m"


# ============================================================================
# HEALTH CHECK ENDPOINT
# ============================================================================

@ml_bp.route('/health', methods=['GET'])
def health_check():
    """Check if ML models are loaded and healthy"""
    
    models_status = {
        'disease_risk_model': 'loaded' if 'disease_risk_model' in globals() else 'not_loaded',
        'noshow_model': 'loaded' if 'noshow_model' in globals() else 'not_loaded',
        'queue_wait_model': 'loaded' if 'queue_wait_model' in globals() else 'not_loaded',
    }
    
    all_loaded = all(status == 'loaded' for status in models_status.values())
    
    return jsonify({
        'status': 'healthy' if all_loaded else 'degraded',
        'models': models_status,
        'timestamp': datetime.now().isoformat()
    }), 200 if all_loaded else 206


# Export blueprint
def register_ml_routes(app):
    """Register ML routes with Flask app"""
    app.register_blueprint(ml_bp)
