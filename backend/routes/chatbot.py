"""Chatbot routes"""
from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy.orm import Session
import uuid

from database import get_db
from models import ChatHistory

router = APIRouter(prefix="/api", tags=["chatbot"])


# Request/Response Models
class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: List[Message]
    patient_id: Optional[str] = None
    user_id: Optional[str] = None


class ChatResponse(BaseModel):
    message: str
    tools_used: Optional[List[str]] = None


# Keyword-based responses for simple chatbot
CHATBOT_RESPONSES = {
    "hello": "Hello! Welcome to Caring Hospital Hub. How can I assist you today?",
    "hi": "Hi there! How can I help you with your healthcare needs?",
    "appointment": "I can help you book an appointment. Which doctor would you like to see? You can view available doctors in the Doctors section.",
    "symptoms": "Please describe your symptoms so I can help better. For urgent symptoms, please visit our emergency department.",
    "medicine": "I can help you find medicines. Visit our Pharmacy section to browse available medicines or search by name.",
    "queue": "You can check your queue status in the Queue section of the app. Would you like me to explain how the queue system works?",
    "doctor": "We have specialists in Cardiology, Neurology, Orthopedics, Pediatrics, and General Practice. Would you like to see available doctors?",
    "pharmacy": "Our pharmacy offers a wide range of medicines. You can order online and track delivery status.",
    "help": "I can assist you with: booking appointments, finding doctors, ordering medicines, checking queue status, and general healthcare questions.",
    "thank": "You're welcome! Is there anything else I can help you with?",
    "bye": "Goodbye! Take care of your health. Feel free to come back if you need any assistance.",
}


def get_chatbot_response(user_message: str) -> str:
    """Generate chatbot response based on user message"""
    message_lower = user_message.lower()
    
    for keyword, response in CHATBOT_RESPONSES.items():
        if keyword in message_lower:
            return response
    
    # Default response
    return f"I understand you're asking about: '{user_message}'. How can I help you with your healthcare needs? You can ask me about appointments, doctors, medicines, or your queue status."


@router.post("/chatbot", response_model=ChatResponse)
async def chatbot(request: ChatRequest, db: Session = Depends(get_db)):
    """Hospital chatbot endpoint"""
    try:
        print(f"🤖 Chatbot request received")
        print(f"Messages count: {len(request.messages) if request.messages else 0}")
        print(f"User ID: {request.user_id}")
        
        if not request.messages:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No messages provided"
            )

        last_message = request.messages[-1]
        print(f"User message: {last_message.content}")

        # Generate response
        response_text = get_chatbot_response(last_message.content)
        print(f"Bot response: {response_text}")

        # Save message + response in a single history row (matches current model)
        try:
            history = ChatHistory(
                id=str(uuid.uuid4()),  # Generate unique ID
                user_id=request.user_id or "anonymous",  # Handle missing user_id
                message=last_message.content,
                response=response_text,
            )
            db.add(history)
            db.commit()
            print(f"✅ Chat saved to database")
        except Exception as db_error:
            print(f"⚠️  Database save error (continuing anyway): {str(db_error)}")
            db.rollback()
            # Don't fail the request if database save fails

        return ChatResponse(message=response_text, tools_used=[])

    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Chatbot error: {str(e)}")
        import traceback
        traceback.print_exc()
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/chatbot/history/{user_id}")
async def get_chat_history(user_id: str, limit: int = 50, db: Session = Depends(get_db)):
    """Get chat history for a user"""
    history_rows = db.query(ChatHistory).filter(
        ChatHistory.user_id == user_id
    ).order_by(ChatHistory.created_at.desc()).limit(limit).all()

    # Return pairs of messages
    messages = []
    for h in reversed(history_rows):
        messages.append({
            "id": f"{h.id}_user",
            "role": "user",
            "content": h.message,
            "created_at": h.created_at.isoformat() if h.created_at else None,
        })
        messages.append({
            "id": f"{h.id}_assistant",
            "role": "assistant",
            "content": h.response,
            "created_at": h.created_at.isoformat() if h.created_at else None,
        })

    return {"user_id": user_id, "messages": messages}


@router.get("/chatbot/health")
async def chatbot_health():
    """Check chatbot health"""
    return {
        "status": "operational",
        "service": "Chatbot",
        "message": "Chatbot is ready to assist"
    }
