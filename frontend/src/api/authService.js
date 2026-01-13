import { API_ENDPOINTS } from './config.js';

// Store token in localStorage
const TOKEN_KEY = 'auth_token';
const USER_KEY = 'current_user';

// Named export for direct imports in components
export const getToken = () => localStorage.getItem(TOKEN_KEY);

export const authService = {
  // Get stored token
  getToken: () => localStorage.getItem(TOKEN_KEY),
  
  // Get stored user
  getUser: () => {
    const user = localStorage.getItem(USER_KEY);
    return user ? JSON.parse(user) : null;
  },
  
  // Sign up
  signUp: async (email, password, fullName) => {
    try {
      const response = await fetch(API_ENDPOINTS.auth.signUp, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email,
          password,
          full_name: fullName,
        }),
      });

      if (!response.ok) {
        const error = await response.json();
        return { error: new Error(error.detail || 'Sign up failed') };
      }

      const data = await response.json();
      if (data.access_token) {
        // Store token and user after successful sign up so session stays active
        localStorage.setItem(TOKEN_KEY, data.access_token);
        localStorage.setItem(USER_KEY, JSON.stringify(data.user));
      }
      return { error: null, data };
    } catch (error) {
      return { error };
    }
  },
  
  // Sign in
  signIn: async (email, password) => {
    try {
      const response = await fetch(API_ENDPOINTS.auth.signIn, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      });

      if (!response.ok) {
        const error = await response.json();
        return { error: new Error(error.detail || 'Sign in failed') };
      }

      const data = await response.json();
      if (data.access_token) {
        localStorage.setItem(TOKEN_KEY, data.access_token);
        localStorage.setItem(USER_KEY, JSON.stringify(data.user));
      }
      
      return { error: null, data };
    } catch (error) {
      return { error };
    }
  },
  
  // Sign out
  signOut: async () => {
    try {
      const token = authService.getToken();
      if (token) {
        await fetch(API_ENDPOINTS.auth.signOut, {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json',
          },
        });
      }
    } catch (error) {
      console.error('Sign out error:', error);
    }
    
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
  },
  
  // Reset password
  resetPassword: async (email) => {
    try {
      const response = await fetch(API_ENDPOINTS.auth.resetPassword, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email }),
      });

      if (!response.ok) {
        const error = await response.json();
        return { error: new Error(error.detail || 'Password reset failed') };
      }

      return { error: null };
    } catch (error) {
      return { error };
    }
  },
  
  // Update password
  updatePassword: async (newPassword, token) => {
    try {
      const response = await fetch(API_ENDPOINTS.auth.updatePassword, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ password: newPassword }),
      });

      if (!response.ok) {
        const error = await response.json();
        return { error: new Error(error.detail || 'Password update failed') };
      }

      return { error: null };
    } catch (error) {
      return { error };
    }
  },
  
  // Get current user
  getCurrentUser: async (token) => {
    try {
      const response = await fetch(API_ENDPOINTS.auth.getCurrentUser, {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        return { error: new Error('Failed to fetch user') };
      }

      const data = await response.json();
      localStorage.setItem(USER_KEY, JSON.stringify(data));
      
      return { error: null, data };
    } catch (error) {
      return { error };
    }
  },
};

export default authService;
