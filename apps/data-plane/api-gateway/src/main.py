import asyncio
import time
import httpx
import uuid
from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import os
import json
from sqlalchemy.ext.asyncio import AsyncSession

from .db import get_session
from .schemas import (
    ConversationOut, MessageOut, CreateConversationIn, RenameConversationIn,
    CreateMessageIn, AskIn, AskOut, ConversationsList, MessagesList
)
from . import crud

app = FastAPI(title="API Gateway", version="0.1.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3002", "http://localhost:3000", "http://localhost:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
MODEL_GATEWAY_URL = os.getenv("MODEL_GATEWAY_URL", "http://model-gateway:8080")
RETRIEVAL_SERVICE_URL = os.getenv("RETRIEVAL_SERVICE_URL", "http://retrieval-service:8081")
TOOLS_SERVICE_URL = os.getenv("TOOLS_SERVICE_URL", "http://tools-service:8082")

# Legacy Request/Response models
class AskRequest(BaseModel):
    query: str
    session_id: Optional[str] = None

class AskResponse(BaseModel):
    answer: str
    citations: List[str] = []
    trace: List[str] = []

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    model: Optional[str] = "gpt-4o-mini"
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = 1000

class ChatResponse(BaseModel):
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: List[Dict[str, Any]]
    usage: Dict[str, int]

class WebScrapeResponse(BaseModel):
    success: bool
    content: str
    execution_time_ms: float

@app.get("/healthz")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": time.time()
    }

@app.get("/")
def root():
    """Root endpoint"""
    return {
        "service": "API Gateway",
        "version": "0.1.0",
        "endpoints": {
            "health": "/healthz",
            "chat": "/v1/chat",
            "ask": "/ask",
            "conversations": "/conversations"
        }
    }

# New conversation management endpoints
@app.get("/conversations", response_model=ConversationsList)
async def list_user_conversations(
    user_id: str = "demo-user",
    limit: int = 20,
    offset: int = 0,
    session: AsyncSession = Depends(get_session)
):
    """List conversations for a user"""
    try:
        conversations = await crud.list_conversations(session, user_id, limit, offset)
        return ConversationsList(conversations=conversations)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list conversations: {str(e)}")

@app.post("/conversations", response_model=ConversationOut)
async def create_new_conversation(
    request: CreateConversationIn,
    session: AsyncSession = Depends(get_session)
):
    """Create a new conversation"""
    try:
        await crud.ensure_user(session, request.user_id)
        conversation = await crud.create_conversation(session, request.user_id, request.title or "New chat")
        await session.commit()
        return ConversationOut.model_validate(conversation)
    except Exception as e:
        await session.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create conversation: {str(e)}")

@app.get("/conversations/{conversation_id}")
async def get_conversation_details(
    conversation_id: str,
    session: AsyncSession = Depends(get_session)
):
    """Get conversation with recent messages"""
    try:
        conversation = await crud.get_conversation(session, conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        messages = await crud.list_messages(session, conversation_id, limit=50)
        return {
            "conversation": ConversationOut.model_validate(conversation),
            "messages": [MessageOut.model_validate(msg) for msg in messages]
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get conversation: {str(e)}")

@app.delete("/conversations/{conversation_id}")
async def delete_conversation_endpoint(
    conversation_id: str,
    session: AsyncSession = Depends(get_session)
):
    """Delete a conversation and all its messages"""
    try:
        success = await crud.delete_conversation(session, conversation_id)
        if not success:
            raise HTTPException(status_code=404, detail="Conversation not found")
        await session.commit()
        return {"status": "deleted"}
    except HTTPException:
        raise
    except Exception as e:
        await session.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete conversation: {str(e)}")

@app.get("/conversations/{conversation_id}/messages", response_model=MessagesList)
async def list_conversation_messages(
    conversation_id: str,
    limit: int = 50,
    before: Optional[str] = None,
    session: AsyncSession = Depends(get_session)
):
    """List messages in a conversation with pagination"""
    try:
        messages = await crud.list_messages(session, conversation_id, limit, before)
        return MessagesList(messages=[MessageOut.model_validate(msg) for msg in messages])
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list messages: {str(e)}")

@app.post("/conversations/{conversation_id}/messages", response_model=MessageOut)
async def create_conversation_message(
    conversation_id: str,
    request: CreateMessageIn,
    session: AsyncSession = Depends(get_session)
):
    """Add a message to a conversation"""
    try:
        message = await crud.create_message(session, conversation_id, request.role, request.content)
        await session.commit()
        return MessageOut.model_validate(message)
    except Exception as e:
        await session.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create message: {str(e)}")

@app.post("/conversations/{conversation_id}/title")
async def rename_conversation_endpoint(
    conversation_id: str,
    request: RenameConversationIn,
    session: AsyncSession = Depends(get_session)
):
    """Rename a conversation"""
    try:
        success = await crud.rename_conversation(session, conversation_id, request.title)
        if not success:
            raise HTTPException(status_code=404, detail="Conversation not found")
        await session.commit()
        return {"status": "updated"}
    except HTTPException:
        raise
    except Exception as e:
        await session.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to rename conversation: {str(e)}")

# Updated /ask endpoint with persistence
@app.post("/ask")
async def ask_endpoint(
    request: AskIn,
    session: AsyncSession = Depends(get_session)
):
    """Ask a question with optional conversation persistence"""
    try:
        conversation_id = None
        
        # Handle session_id for persistence
        if request.session_id:
            try:
                # Check if session_id is a valid UUID (existing conversation)
                uuid.UUID(request.session_id)
                conversation_id = request.session_id
                
                # Verify conversation exists
                conversation = await crud.get_conversation(session, conversation_id)
                if not conversation:
                    # Create new conversation if UUID doesn't exist
                    await crud.ensure_user(session, "demo-user")
                    new_conversation = await crud.create_conversation(session, "demo-user", "New chat")
                    conversation_id = str(new_conversation.id)
                    await session.commit()
            except ValueError:
                # session_id is not a UUID, create/get conversation for demo-user
                await crud.ensure_user(session, "demo-user")
                conversation = await crud.get_or_create_conversation_for_user(session, "demo-user")
                conversation_id = str(conversation.id)
                await session.commit()
        else:
            # No session_id provided, create new conversation for demo-user
            await crud.ensure_user(session, "demo-user")
            new_conversation = await crud.create_conversation(session, "demo-user", "New chat")
            conversation_id = str(new_conversation.id)
            await session.commit()
        
        # Store user message if conversation_id exists
        if conversation_id:
            await crud.create_message(session, conversation_id, "user", request.message)
            await session.commit()
        
        # Generate response using existing logic
        reply = await generate_response(request.message)
        
        # Store assistant message if conversation_id exists
        if conversation_id:
            await crud.create_message(session, conversation_id, "assistant", reply)
            await crud.touch_conversation_updated_at(session, conversation_id)
            await session.commit()
        
        return AskOut(reply=reply, conversation_id=conversation_id)
        
    except Exception as e:
        await session.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to process ask request: {str(e)}")

async def generate_response(message: str) -> str:
    """Generate AI response - simplified for now"""
    try:
        # Try to use model gateway first
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{MODEL_GATEWAY_URL}/generate",
                json={"prompt": message, "max_tokens": 500}
            )
            if response.status_code == 200:
                data = response.json()
                return data.get("text", "I'm here to help! How can I assist you?")
    except:
        pass
    
    # Fallback response
    return f"I understand you're asking about: {message}. I'm here to help! How can I assist you further?"

@app.post("/v1/chat", response_model=ChatResponse)
async def chat_completion(request: ChatRequest):
    """OpenAI-compatible chat completion endpoint"""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{MODEL_GATEWAY_URL}/v1/chat/completions",
                json=request.model_dump()
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                raise HTTPException(status_code=response.status_code, detail="Model gateway error")
                
    except Exception as e:
        # Fallback response
        return ChatResponse(
            id=f"chatcmpl-{int(time.time())}",
            created=int(time.time()),
            model=request.model,
            choices=[{
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": f"I understand your message. This is a fallback response. Error: {str(e)}"
                },
                "finish_reason": "stop"
            }],
            usage={"prompt_tokens": 10, "completion_tokens": 15, "total_tokens": 25}
        )

@app.post("/web-scrape", response_model=WebScrapeResponse)
async def web_scrape(request: Request):
    """Web scraping endpoint"""
    try:
        request_data = await request.json()
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{TOOLS_SERVICE_URL}/web-scrape",
                json=request_data
            )
            
            if response.status_code == 200:
                data = response.json()
                return WebScrapeResponse(
                    success=data["success"],
                    content=data["output"],
                    execution_time_ms=data["execution_time_ms"]
                )
            else:
                raise HTTPException(status_code=response.status_code, detail="Tools service error")
                
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Web scraping error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)