import axios from 'axios';
import { API_ENDPOINTS } from './config';

const API_BASE = API_ENDPOINTS.base || 'http://localhost:8000/api';

export const mlService = {
  /**
   * Predict disease risk based on patient health metrics
   */
  predictDiseaseRisk: async (patientData) => {
    try {
      const response = await axios.post(`${API_BASE}/ml/predict/disease-risk`, {
        age: patientData.age,
        blood_pressure: patientData.blood_pressure, // Format: "130/85"
        glucose: patientData.glucose,
        cholesterol: patientData.cholesterol,
        bmi: patientData.bmi,
        heart_rate: patientData.heart_rate,
        smoking: patientData.smoking, // "yes" or "no"
        diabetes: patientData.diabetes, // "yes" or "no"
      });
      return response.data;
    } catch (error) {
      console.error('Disease risk prediction failed:', error);
      throw error;
    }
  },

  /**
   * Predict appointment no-show probability
   */
  predictNoShow: async (appointmentData) => {
    try {
      const response = await axios.post(`${API_BASE}/ml/predict/no-show`, {
        age: appointmentData.age,
        appointment_hour: appointmentData.appointment_hour,
        days_until_appointment: appointmentData.days_until_appointment,
        previous_noshow: appointmentData.previous_noshow || 0,
        distance_km: appointmentData.distance_km,
        appointment_type: appointmentData.appointment_type || 'checkup',
      });
      return response.data;
    } catch (error) {
      console.error('No-show prediction failed:', error);
      throw error;
    }
  },

  /**
   * Predict queue wait time
   */
  predictQueueWait: async (queueData) => {
    try {
      const response = await axios.post(`${API_BASE}/ml/predict/queue-wait`, {
        current_queue_size: queueData.current_queue_size,
        doctor_specialty: queueData.doctor_specialty,
        time_of_day: queueData.time_of_day, // "morning", "afternoon", "evening"
      });
      return response.data;
    } catch (error) {
      console.error('Queue wait prediction failed:', error);
      throw error;
    }
  },

  /**
   * Check ML service health
   */
  healthCheck: async () => {
    try {
      const response = await axios.get(`${API_BASE}/ml/health`);
      return response.data;
    } catch (error) {
      console.error('ML health check failed:', error);
      throw error;
    }
  },
};
