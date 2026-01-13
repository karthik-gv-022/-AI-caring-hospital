"""
Integration instructions and example for Flask backend
Add this to your backend/main.py file
"""

# ============================================================================
# INTEGRATION WITH FLASK BACKEND
# ============================================================================

# In backend/main.py, add the following:

"""
from flask import Flask
from flask_cors import CORS
from routes.ml import register_ml_routes  # Add this import

app = Flask(__name__)
CORS(app)

# Existing routes
from routes.auth import auth_bp
from routes.patients import patients_bp
from routes.doctors import doctors_bp
from routes.appointments import appointments_bp
from routes.pharmacy import pharmacy_bp
from routes.chatbot import chatbot_bp
from routes.queue import queue_bp

# Register existing routes
app.register_blueprint(auth_bp)
app.register_blueprint(patients_bp)
app.register_blueprint(doctors_bp)
app.register_blueprint(appointments_bp)
app.register_blueprint(pharmacy_bp)
app.register_blueprint(chatbot_bp)
app.register_blueprint(queue_bp)

# Register ML routes (ADD THIS)
register_ml_routes(app)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
"""

# ============================================================================
# EXAMPLE USAGE IN FRONTEND
# ============================================================================

"""
// In frontend/src/api/mlService.js

import axios from 'axios';
import { getApiUrl } from './config';

const API_URL = getApiUrl();

export const mlService = {
  // Predict disease risk
  predictDiseaseRisk: (patientData) => {
    return axios.post(`${API_URL}/ml/predict/disease-risk`, patientData);
  },

  // Predict appointment no-show
  predictNoShow: (appointmentData) => {
    return axios.post(`${API_URL}/ml/predict/noshow`, appointmentData);
  },

  // Predict queue wait time
  predictQueueWait: (queueData) => {
    return axios.post(`${API_URL}/ml/predict/queue-wait`, queueData);
  },

  // Comprehensive patient analysis
  analyzePatient: (patientAnalysis) => {
    return axios.post(`${API_URL}/ml/analyze/patient`, patientAnalysis);
  },

  // Check ML health
  healthCheck: () => {
    return axios.get(`${API_URL}/ml/health`);
  },
};
"""

# ============================================================================
# EXAMPLE USAGE IN REACT COMPONENT
# ============================================================================

"""
// In frontend/src/components/dashboard/AIRecommendation.jsx

import React, { useState, useEffect } from 'react';
import { mlService } from '../../api/mlService';

export function AIRecommendation({ patient, appointment }) {
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (patient && appointment) {
      analyzePatient();
    }
  }, [patient, appointment]);

  const analyzePatient = async () => {
    setLoading(true);
    try {
      const patientData = {
        patient_id: patient.id,
        health_data: {
          age: patient.age,
          blood_pressure: patient.blood_pressure,
          glucose: patient.glucose,
          cholesterol: patient.cholesterol,
          bmi: patient.bmi,
          heart_rate: patient.heart_rate,
          smoking: patient.smoking,
          diabetes: patient.diabetes,
        },
        appointment_data: {
          age: patient.age,
          appointment_hour: appointment.time.getHours(),
          days_until_appointment: Math.ceil(
            (appointment.date - new Date()) / (1000 * 60 * 60 * 24)
          ),
          previous_noshow: patient.previous_noshow || 0,
          distance_km: patient.distance_km,
          appointment_type: appointment.type,
        },
      };

      const response = await mlService.analyzePatient(patientData);
      setPrediction(response.data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div>Analyzing patient data...</div>;
  if (error) return <div>Error: {error}</div>;
  if (!prediction) return null;

  return (
    <div className="ai-recommendation">
      <h3>AI Analysis</h3>
      
      {prediction.patient_analysis.disease_risk && (
        <div className="risk-section">
          <h4>Disease Risk Assessment</h4>
          <p>Risk Level: {prediction.patient_analysis.disease_risk.risk_level}</p>
          <p>Risk Score: {prediction.patient_analysis.disease_risk.risk_score}</p>
          <ul>
            {prediction.patient_analysis.disease_risk.recommendations.map(
              (rec, idx) => <li key={idx}>{rec}</li>
            )}
          </ul>
        </div>
      )}

      {prediction.patient_analysis.noshow_risk && (
        <div className="noshow-section">
          <h4>Appointment No-Show Risk</h4>
          <p>Risk Level: {prediction.patient_analysis.noshow_risk.risk_level}</p>
          <p>Probability: {(prediction.patient_analysis.noshow_risk.noshow_probability * 100).toFixed(1)}%</p>
          <h5>Recommended Actions:</h5>
          <ul>
            {prediction.patient_analysis.noshow_risk.interventions.map(
              (intervention, idx) => <li key={idx}>{intervention}</li>
            )}
          </ul>
        </div>
      )}
    </div>
  );
}
"""

# ============================================================================
# SETUP CHECKLIST
# ============================================================================

"""
INTEGRATION CHECKLIST:

1. [ ] Install ML dependencies:
   $ pip install -r ml/requirements.txt

2. [ ] Generate sample datasets:
   $ python ml/scripts/generate_datasets.py

3. [ ] Train all models:
   $ python ml/scripts/train_all.py

4. [ ] Verify setup:
   $ python ml/setup.py verify

5. [ ] Update backend/main.py:
   - Add: from routes.ml import register_ml_routes
   - Add: register_ml_routes(app)

6. [ ] Create frontend/src/api/mlService.js

7. [ ] Update React components to use ML predictions

8. [ ] Test API endpoints:
   $ curl http://localhost:5000/api/ml/health

9. [ ] Monitor performance metrics

10. [ ] Deploy to production
"""

# ============================================================================
# TESTING THE INTEGRATION
# ============================================================================

"""
Test Disease Risk Prediction:
curl -X POST http://localhost:5000/api/ml/predict/disease-risk \\
  -H "Content-Type: application/json" \\
  -d '{
    "age": 55,
    "blood_pressure": "130/85",
    "glucose": 125,
    "cholesterol": 210,
    "bmi": 28.5,
    "heart_rate": 75,
    "smoking": "yes",
    "diabetes": "no"
  }'

Test No-Show Prediction:
curl -X POST http://localhost:5000/api/ml/predict/noshow \\
  -H "Content-Type: application/json" \\
  -d '{
    "age": 45,
    "appointment_hour": 14,
    "days_until_appointment": 5,
    "previous_noshow": 0,
    "distance_km": 15.5,
    "appointment_type": "checkup"
  }'

Test Queue Wait Prediction:
curl -X POST http://localhost:5000/api/ml/predict/queue-wait \\
  -H "Content-Type: application/json" \\
  -d '{
    "patients_in_queue": 8,
    "avg_service_time": 25.5,
    "hour_of_day": 14,
    "day_of_week": 2,
    "doctor_experience": 10,
    "appointment_type": "regular"
  }'

Check Health:
curl http://localhost:5000/api/ml/health
"""

print("""
ML Module Integration Guide
==========================

For complete integration instructions, see:
- backend/routes/ml.py - ML API endpoints
- ml/README.md - ML module documentation
- frontend/src/api/mlService.js - Frontend integration

Quick Start:
1. pip install -r ml/requirements.txt
2. python ml/scripts/train_all.py
3. Update backend/main.py with register_ml_routes(app)
4. Create mlService.js in frontend
5. Test endpoints with curl commands above
""")
