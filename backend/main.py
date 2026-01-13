"""Main FastAPI application"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import database
from database import engine, Base

# Import routes
from routes import auth, patients, appointment, doctors, pharmacy, queue, chatbot

# Import models to register them with Base
import models

app = FastAPI(
    title="Hospital Management API",
    description="Backend API for Caring Hospital Hub",
    version="1.0.0"
)

# CORS middleware (explicit origins needed when credentials are allowed)
allowed_origins = [
    "http://localhost:8082",
    "http://127.0.0.1:8082",
    # Common Vite defaults, included for flexibility during dev
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables on startup
@app.on_event("startup")
def startup_event():
    """Create database tables on startup"""
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")

# Include routers (they already have /api prefix)
app.include_router(auth.router)
app.include_router(patients.router)
app.include_router(appointment.router)
app.include_router(doctors.router)
app.include_router(pharmacy.router)
app.include_router(queue.router)
app.include_router(chatbot.router)

@app.get("/")
async def root():
    return {"message": "Welcome to Hospital Management API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}