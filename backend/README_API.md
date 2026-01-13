# Backend API Documentation

## Overview

This is a FastAPI-based backend for the Caring Hospital Hub system. It provides complete REST API endpoints for authentication, appointments, doctors, patients, queue management, pharmacy, and chatbot features.

## Project Structure

```
backend/
├── main.py                 # Main FastAPI application
├── config.py              # Configuration and settings
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables
└── routes/
    ├── __init__.py
    ├── auth.py           # Authentication endpoints
    ├── appiontment.py    # Appointment management
    ├── doctors.py        # Doctor listing and search
    ├── patients.py       # Patient management
    ├── queue.py          # Queue management
    ├── pharmacy.py       # Pharmacy and orders
    └── chatbot.py        # Chatbot AI
```

## Prerequisites

- Python 3.8+
- pip (Python package manager)

## Installation

### 1. Create Virtual Environment

```bash
cd backend
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create/update `.env` file with your settings:

```env
# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=True

# Security
SECRET_KEY=your-secret-key-change-this-in-production

# AI Provider
AI_PROVIDER=gemini

# Optional API Keys
# OPENAI_API_KEY=your_key
# ANTHROPIC_API_KEY=your_key
# GEMINI_API_KEY=your_key
```

## Running the Backend

```bash
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **Swagger Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Authentication (`/api/auth`)

**POST /api/auth/signup**
- Register new user
- Request: `{ "email": "user@example.com", "password": "pass", "full_name": "John" }`
- Response: `{ "access_token": "...", "token_type": "bearer", "user": {...} }`

**POST /api/auth/login**
- Login user
- Request: `{ "email": "user@example.com", "password": "pass" }`
- Response: `{ "access_token": "...", "token_type": "bearer", "user": {...} }`

**POST /api/auth/logout**
- Logout user
- Response: `{ "message": "Logged out successfully" }`

**POST /api/auth/reset-password**
- Request password reset
- Request: `{ "email": "user@example.com" }`
- Response: `{ "message": "Password reset email sent" }`

**POST /api/auth/update-password**
- Update password
- Request: `{ "password": "new_password" }`
- Response: `{ "message": "Password updated successfully" }`

**GET /api/auth/me**
- Get current user info
- Headers: `Authorization: Bearer <token>`
- Response: `{ "id": "...", "email": "...", "full_name": "..." }`

### Appointments (`/api`)

**GET /api/appointments**
- Get all appointments
- Query params: `?patient_id=pat_1`
- Response: List of appointments

**GET /api/appointments/{id}**
- Get specific appointment
- Response: Appointment object

**POST /api/appointments**
- Book appointment
- Request: `{ "patient_id": "pat_1", "doctor_id": "doc_1", "scheduled_date": "2025-01-15", "scheduled_time": "10:00", "symptoms": "..." }`
- Response: Appointment object

**POST /api/appointments/{id}/cancel**
- Cancel appointment
- Response: `{ "message": "Appointment cancelled", "appointment": {...} }`

**GET /api/available-slots/{doctor_id}/{date}**
- Get available time slots
- Response: `{ "doctor_id": "...", "date": "...", "available_slots": [...] }`

### Doctors (`/api`)

**GET /api/doctors**
- Get all doctors
- Query params: `?specialty=Cardiology&name=John`
- Response: List of doctors

**GET /api/doctors/{id}**
- Get specific doctor
- Response: Doctor object

**GET /api/doctors/specialties**
- Get available specialties
- Response: `{ "specialties": [...] }`

### Patients (`/api`)

**GET /api/patients**
- Get all patients (admin)
- Response: List of patients

**GET /api/patients/{id}**
- Get specific patient
- Response: Patient object

**GET /api/patients/profile**
- Get current user's patient profile
- Headers: `Authorization: Bearer <token>`
- Response: Patient object

**POST /api/patients**
- Create new patient
- Request: `{ "email": "...", "full_name": "...", "phone": "...", "date_of_birth": "...", "blood_type": "O+", "allergies": "..." }`
- Response: Patient object

**PUT /api/patients/{id}**
- Update patient info
- Request: `{ "phone": "...", "blood_type": "...", "allergies": "..." }`
- Response: Patient object

**GET /api/patients/{id}/medical-records**
- Get patient's medical records
- Response: `{ "patient_id": "...", "records": [...] }`

### Queue (`/api`)

**GET /api/queue/{patient_id}**
- Get patient's queue status
- Response: `{ "success": true, "queue_number": 3, "estimated_wait_time": 45, ... }`

**POST /api/queue/join**
- Join doctor's queue
- Request: `{ "patient_id": "pat_1", "doctor_id": "doc_1" }`
- Response: `{ "success": true, "queue_number": 3, ... }`

**POST /api/queue/{patient_id}/leave**
- Leave queue
- Response: `{ "success": true, "message": "Left the queue" }`

**GET /api/doctors/{doctor_id}/queue**
- Get all patients in doctor's queue
- Response: `{ "doctor_id": "...", "queue_count": 5, "queue": [...] }`

### Pharmacy (`/api`)

**GET /api/medicines**
- Get all medicines
- Query params: `?search=Aspirin`
- Response: List of medicines

**GET /api/medicines/{id}**
- Get specific medicine
- Response: Medicine object

**GET /api/pharmacy/orders**
- Get orders
- Query params: `?patient_id=pat_1`
- Response: List of orders

**POST /api/pharmacy/orders**
- Create order
- Request: `{ "items": [{"medicine_id": "med_1", "quantity": 2}], "patient_id": "pat_1", "delivery_address": "..." }`
- Response: Order object

**GET /api/pharmacy/orders/{id}**
- Track order
- Response: Order object with details

**POST /api/pharmacy/orders/{id}/cancel**
- Cancel order
- Response: `{ "message": "Order cancelled successfully", "order": {...} }`

### Chatbot (`/api`)

**POST /api/chatbot**
- Send message to chatbot
- Request: `{ "messages": [{"role": "user", "content": "..."}], "patient_id": "..." }`
- Response: `{ "message": "...", "tools_used": [] }`

**GET /api/chatbot/health**
- Check chatbot status
- Response: `{ "status": "operational", "service": "Chatbot" }`

## Authentication

All protected endpoints require JWT token in Authorization header:

```
Authorization: Bearer <access_token>
```

Tokens are obtained from signup/login endpoints and should be stored on the frontend.

## Error Handling

All endpoints return appropriate HTTP status codes:

- **200 OK**: Successful request
- **201 Created**: Resource created
- **400 Bad Request**: Invalid input
- **401 Unauthorized**: Missing/invalid token
- **404 Not Found**: Resource not found
- **500 Internal Server Error**: Server error

Error response format:
```json
{
  "detail": "Error message"
}
```

## Data Storage

Currently, the backend uses in-memory storage (Python dictionaries) for:
- Users
- Appointments
- Patients
- Queue entries
- Pharmacy orders
- Medicines (hardcoded examples)
- Doctors (hardcoded examples)

**For production**, replace with a real database:
- PostgreSQL
- MySQL
- MongoDB
- etc.

## Security Considerations

⚠️ **IMPORTANT**: Before production deployment:

1. **Change SECRET_KEY** in `.env`
2. **Implement password hashing** (use bcrypt)
3. **Use HTTPS** in production
4. **Restrict CORS origins** - Replace `allow_origins=["*"]` with specific frontend URL
5. **Add database** - Replace in-memory storage with persistent database
6. **Implement rate limiting** - Prevent abuse
7. **Add input validation** - Already done with Pydantic
8. **Implement role-based access control** - admin, doctor, patient roles
9. **Add logging and monitoring**
10. **Use environment variables** for all secrets

## Extending the API

### Adding New Endpoint

1. Create router file in `routes/`
2. Define models using Pydantic
3. Implement route functions
4. Import and include router in `main.py`

Example:

```python
# routes/appointments.py
from fastapi import APIRouter

router = APIRouter(prefix="/api/appointments", tags=["appointments"])

@router.get("/")
async def list_appointments():
    return {"appointments": []}

# main.py
from routes.appointments import router as appointments_router
app.include_router(appointments_router)
```

## Testing

Use the built-in Swagger documentation:

1. Go to http://localhost:8000/docs
2. Try out endpoints directly in the browser
3. View request/response details

Or use curl:

```bash
# Signup
curl -X POST "http://localhost:8000/api/auth/signup" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "pass", "full_name": "John"}'

# Login
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "pass"}'

# Get doctors
curl -X GET "http://localhost:8000/api/doctors"
```

## Troubleshooting

### Port Already in Use
```bash
# Kill process using port 8000
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux
lsof -i :8000
kill -9 <PID>
```

### Import Errors
Make sure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Environment Variables Not Loading
Check `.env` file is in the same directory as `main.py`

## Deployment

### Using Uvicorn

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

### Using Gunicorn

```bash
pip install gunicorn
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
```

### Docker

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:

```bash
docker build -t caring-hospital-hub .
docker run -p 8000:8000 caring-hospital-hub
```

## Support

For issues or questions, check:
1. FastAPI docs: https://fastapi.tiangolo.com/
2. Pydantic docs: https://docs.pydantic.dev/
3. Uvicorn docs: https://www.uvicorn.org/

