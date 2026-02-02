// API Configuration
// Use relative paths since React is served from the same domain as API
const API_BASE_URL = '';

export const API_ENDPOINTS = {
  // Authentication
  auth: {
    signUp: '/api/auth/signup',
    signIn: '/api/auth/login',
    signOut: '/api/auth/logout',
    resetPassword: '/api/auth/reset-password',
    updatePassword: '/api/auth/update-password',
    getCurrentUser: '/api/auth/me',
  },
  
  // Patients
  patients: {
    list: '/api/patients',
    get: (id) => `/api/patients/${id}`,
    create: '/api/patients',
    update: (id) => `/api/patients/${id}`,
    profile: '/api/patients/profile',
    medicalRecords: (id) => `/api/patients/${id}/medical-records`,
  },
  
  // Doctors
  doctors: {
    list: '/api/doctors',
    get: (id) => `/api/doctors/${id}`,
    search: '/api/doctors',
  },
  
  // Appointments
  appointments: {
    list: '/api/appointments',
    create: '/api/appointments',
    get: (id) => `/api/appointments/${id}`,
    cancel: (id) => `/api/appointments/${id}/cancel`,
    availableSlots: (doctorId, date) => 
      `/api/available-slots/${doctorId}/${date}`,
  },
  
  // Queue
  queue: {
    status: (patientId) => `/api/queue/${patientId}`,
    join: '/api/queue/join',
    leave: (patientId) => `/api/queue/${patientId}/leave`,
    doctorQueue: (doctorId) => `/api/doctors/${doctorId}/queue`,
  },
  
  // Pharmacy
  pharmacy: {
    medicines: '/api/medicines',
    orders: '/api/pharmacy/orders',
    createOrder: '/api/pharmacy/orders',
    trackOrder: (orderId) => `/api/pharmacy/orders/${orderId}`,
  },
  
  // Chatbot
  chatbot: '/api/chatbot',
};

export default API_BASE_URL;
