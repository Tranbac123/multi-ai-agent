import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, update
from sqlalchemy.orm import selectinload
from typing import List, Optional
from .models import User, Conversation, Message

async def ensure_user(session: AsyncSession, user_id: str) -> User:
    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        user = User(id=user_id)
        session.add(user)
        await session.flush()
    
    return user

async def create_conversation(session: AsyncSession, user_id: str, title: str) -> Conversation:
    conversation = Conversation(
        user_id=user_id,
        title=title
    )
    session.add(conversation)
    await session.flush()
    await session.refresh(conversation)
    
    return conversation

async def list_conversations(session: AsyncSession, user_id: str, limit: int = 20, offset: int = 0) -> List[Conversation]:
    subquery = (
        select(Message.conversation_id, Message.content, Message.created_at)
        .where(Message.conversation_id == Conversation.id)
        .order_by(desc(Message.created_at))
        .limit(1)
        .scalar_subquery()
    )
    
    result = await session.execute(
        select(Conversation)
        .where(Conversation.user_id == user_id)
        .order_by(desc(Conversation.updated_at))
        .limit(limit)
        .offset(offset)
    )
    conversations = result.scalars().all()
    
    # Add last message content to each conversation
    for conversation in conversations:
        msg_result = await session.execute(
            select(Message.content)
            .where(Message.conversation_id == conversation.id)
            .order_by(desc(Message.created_at))
            .limit(1)
        )
        last_msg = msg_result.scalar_one_or_none()
        conversation.last_message_content = last_msg[:50] + "..." if last_msg and len(last_msg) > 50 else last_msg
    
    return list(conversations)

async def get_conversation(session: AsyncSession, conversation_id: str) -> Optional[Conversation]:
    try:
        conv_uuid = uuid.UUID(conversation_id)
    except ValueError:
        return None
        
    result = await session.execute(
        select(Conversation).where(Conversation.id == conv_uuid)
    )
    return result.scalar_one_or_none()

async def delete_conversation(session: AsyncSession, conversation_id: str) -> bool:
    try:
        conv_uuid = uuid.UUID(conversation_id)
    except ValueError:
        return False
        
    result = await session.execute(select(Conversation).where(Conversation.id == conv_uuid))
    conversation = result.scalar_one_or_none()
    
    if conversation:
        await session.delete(conversation)
        return True
    return False

async def list_messages(session: AsyncSession, conversation_id: str, limit: int = 50, before: Optional[str] = None) -> List[Message]:
    try:
        conv_uuid = uuid.UUID(conversation_id)
    except ValueError:
        return []
        
    query = select(Message).where(Message.conversation_id == conv_uuid)
    
    if before:
        try:
            before_dt = datetime.fromisoformat(before.replace('Z', '+00:00'))
            query = query.where(Message.created_at < before_dt)
        except ValueError:
            pass
    
    query = query.order_by(Message.created_at).limit(limit)
    
    result = await session.execute(query)
    return list(result.scalars().all())

async def create_message(session: AsyncSession, conversation_id: str, role: str, content: str) -> Message:
    try:
        conv_uuid = uuid.UUID(conversation_id)
    except ValueError:
        raise ValueError("Invalid conversation ID")
        
    message = Message(
        conversation_id=conv_uuid,
        role=role,
        content=content
    )
    session.add(message)
    await session.flush()
    await session.refresh(message)
    
    return message

async def rename_conversation(session: AsyncSession, conversation_id: str, title: str) -> bool:
    try:
        conv_uuid = uuid.UUID(conversation_id)
    except ValueError:
        return False
        
    result = await session.execute(
        update(Conversation)
        .where(Conversation.id == conv_uuid)
        .values(title=title, updated_at=datetime.utcnow())
    )
    return result.rowcount > 0

async def get_or_create_conversation_for_user(session: AsyncSession, user_id: str) -> Conversation:
    result = await session.execute(
        select(Conversation)
        .where(Conversation.user_id == user_id)
        .order_by(Conversation.updated_at.desc())
        .limit(1)
    )
    conversation = result.scalars().first()
    
    if not conversation:
        conversation = await create_conversation(session, user_id, "New chat")
    
    return conversation

async def touch_conversation_updated_at(session: AsyncSession, conversation_id: str) -> bool:
    try:
        conv_uuid = uuid.UUID(conversation_id)
    except ValueError:
        return False
        
    result = await session.execute(
        update(Conversation)
        .where(Conversation.id == conv_uuid)
        .values(updated_at=datetime.utcnow())
    )
    return result.rowcount > 0