import { API_ENDPOINTS } from './config.js';
import { authService } from './authService.js';

const getAuthHeaders = () => ({
  'Authorization': `Bearer ${authService.getToken()}`,
  'Content-Type': 'application/json',
});

export const patientsService = {
  // Get all patients (admin)
  getPatients: async () => {
    try {
      const response = await fetch(API_ENDPOINTS.patients.list, {
        headers: getAuthHeaders(),
      });

      if (!response.ok) throw new Error('Failed to fetch patients');
      return await response.json();
    } catch (error) {
      throw error;
    }
  },
  
  // Get single patient
  getPatient: async (id) => {
    try {
      const response = await fetch(API_ENDPOINTS.patients.get(id), {
        headers: getAuthHeaders(),
      });

      if (!response.ok) throw new Error('Failed to fetch patient');
      return await response.json();
    } catch (error) {
      throw error;
    }
  },
  
  // Get patient profile
  getProfile: async () => {
    try {
      const response = await fetch(API_ENDPOINTS.patients.profile, {
        headers: getAuthHeaders(),
      });

      if (!response.ok) throw new Error('Failed to fetch profile');
      return await response.json();
    } catch (error) {
      throw error;
    }
  },
  
  // Create patient
  createPatient: async (patientData) => {
    try {
      const response = await fetch(API_ENDPOINTS.patients.create, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify(patientData),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to create patient');
      }

      return await response.json();
    } catch (error) {
      throw error;
    }
  },
  
  // Update patient
  updatePatient: async (id, patientData) => {
    try {
      const response = await fetch(API_ENDPOINTS.patients.update(id), {
        method: 'PUT',
        headers: getAuthHeaders(),
        body: JSON.stringify(patientData),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to update patient');
      }

      return await response.json();
    } catch (error) {
      throw error;
    }
  },
};

export default patientsService;
