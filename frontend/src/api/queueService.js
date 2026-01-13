import { API_ENDPOINTS } from './config.js';
import { authService } from './authService.js';

const getAuthHeaders = () => ({
  'Authorization': `Bearer ${authService.getToken()}`,
  'Content-Type': 'application/json',
});

export const queueService = {
  // Get queue status for patient
  getQueueStatus: async (patientId) => {
    try {
      const response = await fetch(
        API_ENDPOINTS.queue.status(patientId),
        {
          headers: getAuthHeaders(),
        }
      );

      if (!response.ok) {
        if (response.status === 404) {
          return { success: false, message: 'Not in queue' };
        }
        throw new Error('Failed to fetch queue status');
      }

      return await response.json();
    } catch (error) {
      throw error;
    }
  },
  
  // Join queue
  joinQueue: async (queueData) => {
    try {
      const response = await fetch(API_ENDPOINTS.queue.join, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify(queueData),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to join queue');
      }

      return await response.json();
    } catch (error) {
      throw error;
    }
  },
  
  // Leave queue
  leaveQueue: async (patientId) => {
    try {
      const response = await fetch(
        API_ENDPOINTS.queue.leave(patientId),
        {
          method: 'POST',
          headers: getAuthHeaders(),
        }
      );

      if (!response.ok) throw new Error('Failed to leave queue');
      return await response.json();
    } catch (error) {
      throw error;
    }
  },
};

export default queueService;
