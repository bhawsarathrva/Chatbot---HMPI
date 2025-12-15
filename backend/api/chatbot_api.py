from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from ai.langchain_agent import chatbot
from database import db_ops
import uuid
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

# Request/Response models
class ChatMessage(BaseModel):
    """Chat message model"""
    message: str = Field(..., description="User message", min_length=1)
    session_id: Optional[str] = Field(None, description="Session ID for conversation continuity")
    use_rag: bool = Field(True, description="Whether to use RAG for context")

class ChatResponse(BaseModel):
    """Chat response model"""
    response: str
    session_id: str
    context_used: bool
    context_count: int = 0

class ChatHistoryResponse(BaseModel):
    """Chat history response"""
    session_id: str
    messages: List[Dict]
    total_messages: int

@router.post("/message", response_model=ChatResponse)
async def send_message(chat_msg: ChatMessage):
    """
    Send a message to the chatbot
    
    - **message**: User's question or message
    - **session_id**: Optional session ID (auto-generated if not provided)
    - **use_rag**: Whether to use RAG for context retrieval
    """
    try:
        # Generate session ID if not provided
        session_id = chat_msg.session_id or str(uuid.uuid4())
        
        # Process message
        result = await chatbot.chat(
            message=chat_msg.message,
            session_id=session_id,
            use_rag=chat_msg.use_rag
        )
        
        return ChatResponse(**result)
        
    except Exception as e:
        logger.error(f"Error in send_message: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history/{session_id}", response_model=ChatHistoryResponse)
async def get_history(session_id: str, limit: int = 50):
    """
    Get chat history for a session
    
    - **session_id**: Session identifier
    - **limit**: Maximum number of messages to return
    """
    try:
        messages = await chatbot.get_chat_history(session_id, limit)
        
        return ChatHistoryResponse(
            session_id=session_id,
            messages=messages,
            total_messages=len(messages)
        )
        
    except Exception as e:
        logger.error(f"Error in get_history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/session/{session_id}")
async def clear_session(session_id: str):
    """
    Clear a chat session
    
    - **session_id**: Session identifier to clear
    """
    try:
        await chatbot.clear_session(session_id)
        
        return {
            "success": True,
            "message": f"Session {session_id} cleared successfully"
        }
        
    except Exception as e:
        logger.error(f"Error in clear_session: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/add-knowledge")
async def add_knowledge(
    text: str = Body(..., embed=True),
    category: str = Body(..., embed=True),
    source: str = Body("manual", embed=True)
):
    """
    Add knowledge to the chatbot's knowledge base
    
    - **text**: Knowledge text content
    - **category**: Category (e.g., "HMPI", "Standards", "Health", "Treatment")
    - **source**: Source of the knowledge
    """
    try:
        doc_id = await chatbot.add_knowledge(text, category, source)
        
        return {
            "success": True,
            "doc_id": doc_id,
            "message": "Knowledge added successfully"
        }
        
    except Exception as e:
        logger.error(f"Error in add_knowledge: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/suggested-questions")
async def get_suggested_questions():
    """Get suggested questions for users"""
    suggestions = [
        {
            "category": "HMPI Basics",
            "questions": [
                "What is HMPI and how is it calculated?",
                "What are the WHO standards for heavy metals in water?",
                "How do I interpret HMPI values?"
            ]
        },
        {
            "category": "Health Effects",
            "questions": [
                "What are the health effects of arsenic in drinking water?",
                "How does lead contamination affect children?",
                "What are the symptoms of cadmium poisoning?"
            ]
        },
        {
            "category": "Treatment",
            "questions": [
                "How can I remove arsenic from water?",
                "What water treatment methods work for heavy metals?",
                "Is reverse osmosis effective for heavy metal removal?"
            ]
        },
        {
            "category": "Data Analysis",
            "questions": [
                "Show me the pollution levels in Delhi",
                "What locations have the highest HMPI values?",
                "Calculate HMPI for my water sample"
            ]
        }
    ]
    
    return {"suggestions": suggestions}
