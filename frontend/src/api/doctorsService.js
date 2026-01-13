import { API_ENDPOINTS } from './config.js';
import { authService } from './authService.js';

const getAuthHeaders = () => ({
  'Authorization': `Bearer ${authService.getToken()}`,
  'Content-Type': 'application/json',
});

export const doctorsService = {
  // Get all doctors
  getDoctors: async () => {
    try {
      const response = await fetch(API_ENDPOINTS.doctors.list, {
        headers: getAuthHeaders(),
      });

      if (!response.ok) throw new Error('Failed to fetch doctors');
      return await response.json();
    } catch (error) {
      throw error;
    }
  },
  
  // Get single doctor
  getDoctor: async (id) => {
    try {
      const response = await fetch(API_ENDPOINTS.doctors.get(id), {
        headers: getAuthHeaders(),
      });

      if (!response.ok) throw new Error('Failed to fetch doctor');
      return await response.json();
    } catch (error) {
      throw error;
    }
  },
  
  // Search doctors by specialty or name
  searchDoctors: async (filters = {}) => {
    try {
      const params = new URLSearchParams();
      if (filters.specialty) params.append('specialty', filters.specialty);
      if (filters.name) params.append('name', filters.name);
      
      const url = `${API_ENDPOINTS.doctors.search}?${params.toString()}`;
      const response = await fetch(url, {
        headers: getAuthHeaders(),
      });

      if (!response.ok) throw new Error('Failed to search doctors');
      return await response.json();
    } catch (error) {
      throw error;
    }
  },
};

export default doctorsService;
