from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import uuid

class ConversationOut(BaseModel):
    id: uuid.UUID
    user_id: str
    title: str
    created_at: datetime
    updated_at: datetime
    last_message_content: Optional[str] = None

    class Config:
        from_attributes = True

class MessageOut(BaseModel):
    id: uuid.UUID
    conversation_id: uuid.UUID
    role: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True

class CreateConversationIn(BaseModel):
    user_id: str = "demo-user"
    title: Optional[str] = "New chat"

class RenameConversationIn(BaseModel):
    title: str

class CreateMessageIn(BaseModel):
    role: str
    content: str

class AskIn(BaseModel):
    message: str
    session_id: Optional[str] = None

class AskOut(BaseModel):
    reply: str
    conversation_id: Optional[str] = None

class ConversationsList(BaseModel):
    conversations: List[ConversationOut]

class MessagesList(BaseModel):
    messages: List[MessageOut]

# Legacy schemas for compatibility
class ConversationCreate(BaseModel):
    user_id: str
    title: Optional[str] = "New chat"

class ConversationUpdate(BaseModel):
    title: Optional[str] = None

class MessageCreate(BaseModel):
    role: str
    content: str