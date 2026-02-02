"""Main FastAPI application"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
from pathlib import Path

# Import database
from database import engine, Base

# Import routes
from routes import auth, patients, appointment, doctors, pharmacy, queue, chatbot, ml

# Import models to register them with Base
import models

app = FastAPI(
    title="Hospital Management API",
    description="Backend API for Caring Hospital Hub",
    version="1.0.0"
)

# Get the path to the frontend build directory
# This assumes the React app has been built with: npm run build
# The build output is in ../frontend/dist
BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIST_DIR = BASE_DIR / "frontend" / "dist"

# CORS middleware - only needed for development or if serving from different domains
# When React is served from same domain, CORS is not needed but kept for API flexibility
allowed_origins = [
    "http://localhost:8000",
    "http://127.0.0.1:8000",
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
app.include_router(ml.router)

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# Mount React frontend as static files at root path
# This must come AFTER API routes so /api/* routes take precedence
if FRONTEND_DIST_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIST_DIR), html=True), name="frontend")
    print(f"Frontend static files mounted from: {FRONTEND_DIST_DIR}")
else:
    print(f"Warning: Frontend dist directory not found at {FRONTEND_DIST_DIR}")
    print("To fix: Run 'npm run build' in the frontend directory")
    
    @app.get("/")
    async def root():
        return {
            "message": "Welcome to Hospital Management API",
            "info": "Frontend build not found. Run 'npm run build' in frontend/ directory"
        }