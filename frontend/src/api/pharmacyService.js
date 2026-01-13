import { API_ENDPOINTS } from './config.js';
import { authService } from './authService.js';

const getAuthHeaders = () => ({
  'Authorization': `Bearer ${authService.getToken()}`,
  'Content-Type': 'application/json',
});

export const pharmacyService = {
  // Get all medicines
  getMedicines: async () => {
    try {
      const response = await fetch(API_ENDPOINTS.pharmacy.medicines, {
        headers: getAuthHeaders(),
      });

      if (!response.ok) throw new Error('Failed to fetch medicines');
      return await response.json();
    } catch (error) {
      throw error;
    }
  },
  
  // Get pharmacy orders
  getOrders: async () => {
    try {
      const response = await fetch(API_ENDPOINTS.pharmacy.orders, {
        headers: getAuthHeaders(),
      });

      if (!response.ok) throw new Error('Failed to fetch orders');
      return await response.json();
    } catch (error) {
      throw error;
    }
  },
  
  // Create pharmacy order
  createOrder: async (orderData) => {
    try {
      const response = await fetch(API_ENDPOINTS.pharmacy.createOrder, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify(orderData),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to create order');
      }

      return await response.json();
    } catch (error) {
      throw error;
    }
  },
  
  // Track pharmacy order
  trackOrder: async (orderId) => {
    try {
      const response = await fetch(API_ENDPOINTS.pharmacy.trackOrder(orderId), {
        headers: getAuthHeaders(),
      });

      if (!response.ok) throw new Error('Failed to track order');
      return await response.json();
    } catch (error) {
      throw error;
    }
  },
};

export default pharmacyService;
