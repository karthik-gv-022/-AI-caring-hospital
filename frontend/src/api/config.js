// API Configuration
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const API_ENDPOINTS = {
  // Authentication
  auth: {
    signUp: `${API_BASE_URL}/api/auth/signup`,
    signIn: `${API_BASE_URL}/api/auth/login`,
    signOut: `${API_BASE_URL}/api/auth/logout`,
    resetPassword: `${API_BASE_URL}/api/auth/reset-password`,
    updatePassword: `${API_BASE_URL}/api/auth/update-password`,
    getCurrentUser: `${API_BASE_URL}/api/auth/me`,
  },
  
  // Patients
  patients: {
    list: `${API_BASE_URL}/api/patients`,
    get: (id) => `${API_BASE_URL}/api/patients/${id}`,
    create: `${API_BASE_URL}/api/patients`,
    update: (id) => `${API_BASE_URL}/api/patients/${id}`,
    profile: `${API_BASE_URL}/api/patients/profile`,
    medicalRecords: (id) => `${API_BASE_URL}/api/patients/${id}/medical-records`,
  },
  
  // Doctors
  doctors: {
    list: `${API_BASE_URL}/api/doctors`,
    get: (id) => `${API_BASE_URL}/api/doctors/${id}`,
    search: `${API_BASE_URL}/api/doctors`,
  },
  
  // Appointments
  appointments: {
    list: `${API_BASE_URL}/api/appointments`,
    create: `${API_BASE_URL}/api/appointments`,
    get: (id) => `${API_BASE_URL}/api/appointments/${id}`,
    cancel: (id) => `${API_BASE_URL}/api/appointments/${id}/cancel`,
    availableSlots: (doctorId, date) => 
      `${API_BASE_URL}/api/available-slots/${doctorId}/${date}`,
  },
  
  // Queue
  queue: {
    status: (patientId) => `${API_BASE_URL}/api/queue/${patientId}`,
    join: `${API_BASE_URL}/api/queue/join`,
    leave: (patientId) => `${API_BASE_URL}/api/queue/${patientId}/leave`,
    doctorQueue: (doctorId) => `${API_BASE_URL}/api/doctors/${doctorId}/queue`,
  },
  
  // Pharmacy
  pharmacy: {
    medicines: `${API_BASE_URL}/api/medicines`,
    orders: `${API_BASE_URL}/api/pharmacy/orders`,
    createOrder: `${API_BASE_URL}/api/pharmacy/orders`,
    trackOrder: (orderId) => `${API_BASE_URL}/api/pharmacy/orders/${orderId}`,
  },
  
  // Chatbot
  chatbot: `${API_BASE_URL}/api/chatbot`,
};

export default API_BASE_URL;
