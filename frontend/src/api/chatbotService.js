import { API_ENDPOINTS } from './config.js';
import { authService } from './authService.js';

const getAuthHeaders = () => ({
  'Authorization': `Bearer ${authService.getToken()}`,
  'Content-Type': 'application/json',
});

export const chatbotService = {
  // Send message to chatbot
  sendMessage: async (messages, patientId = null, userId = null) => {
    try {
      const response = await fetch(API_ENDPOINTS.chatbot, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({
          messages,
          patient_id: patientId,
          user_id: userId,
        }),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to get chatbot response');
      }

      return await response.json();
    } catch (error) {
      throw error;
    }
  },
};

export default chatbotService;
