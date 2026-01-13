import { API_ENDPOINTS } from './config.js';
import { authService } from './authService.js';

const getAuthHeaders = () => ({
  'Authorization': `Bearer ${authService.getToken()}`,
  'Content-Type': 'application/json',
});

export const appointmentsService = {
  // Get all appointments for user
  getAppointments: async () => {
    try {
      const response = await fetch(API_ENDPOINTS.appointments.list, {
        headers: getAuthHeaders(),
      });

      if (!response.ok) throw new Error('Failed to fetch appointments');
      return await response.json();
    } catch (error) {
      throw error;
    }
  },
  
  // Get single appointment
  getAppointment: async (id) => {
    try {
      const response = await fetch(API_ENDPOINTS.appointments.get(id), {
        headers: getAuthHeaders(),
      });

      if (!response.ok) throw new Error('Failed to fetch appointment');
      return await response.json();
    } catch (error) {
      throw error;
    }
  },
  
  // Book an appointment
  bookAppointment: async (appointmentData) => {
    try {
      const response = await fetch(API_ENDPOINTS.appointments.create, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify(appointmentData),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to book appointment');
      }

      return await response.json();
    } catch (error) {
      throw error;
    }
  },
  
  // Cancel appointment
  cancelAppointment: async (id) => {
    try {
      const response = await fetch(API_ENDPOINTS.appointments.cancel(id), {
        method: 'POST',
        headers: getAuthHeaders(),
      });

      if (!response.ok) throw new Error('Failed to cancel appointment');
      return await response.json();
    } catch (error) {
      throw error;
    }
  },
  
  // Get available slots for a doctor on a specific date
  getAvailableSlots: async (doctorId, date) => {
    try {
      const response = await fetch(
        API_ENDPOINTS.appointments.availableSlots(doctorId, date),
        {
          headers: getAuthHeaders(),
        }
      );

      if (!response.ok) throw new Error('Failed to fetch available slots');
      return await response.json();
    } catch (error) {
      throw error;
    }
  },
};

export default appointmentsService;
