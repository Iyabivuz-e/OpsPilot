from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from database.db import get_db
# from pydantic import BaseModel
from services.chat.conversation import (
    create_conversation,
    get_conversations, 
    get_conversation, 
    get_conversation_history,
    save_message
)
from models.models import User
from helpers.current_logged import get_current_user
from schemas.chat.conversation import ChatRequest
from models.models import Conversation
import json
from fastapi.encoders import jsonable_encoder
import asyncio
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/chat", tags=["chat"])


@router.post("/stream")
async def stream_chat_response(
    payload: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Stream chat responses based on the provided query and conversation history.
    """
    from services.chat.generate import generate_answers

    # Ensure the user is authenticated
    if not current_user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    # Check if the user has wtitten anything.
    if not payload.message.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")
    

    # Get the conversation id to be checked against the use when streaming
    if payload.conversation_id is not None:
        conv = await get_conversation(
            conversation_id=payload.conversation_id, 
            current_user=current_user,
            db=db)
    else:
        conv = await create_conversation(
            user_id=current_user,
            db=db)
        
    # Get the history conversation of the current user and save the incoming user message   
    conversation_history = await get_conversation_history(
        conversation_id=conv.conversation_id, 
        db=db
    )
    await save_message(
        conversation_id=conv.conversation_id,
        role="user",
        content=payload.message,
        db=db
    )
        
    print(f"Conversation history: {conversation_history}")
    
    # Return a streaming response
    # return StreamingResponse(
    #     generate_answers(
    #         query=payload.message, 
    #         conversation_history=conversation_history, 
    #         db=db
    #     ),
    #     media_type="text/event-stream",
    #     headers={
    #         "X-Conversation-ID": str(conv.conversation_id),
    #     },
    # ),
    async def stream_and_save():
        answer_parts = []

        try:
            async for token in generate_answers(
                query=payload.message,
                conversation_history=conversation_history,
                db=db,
            ):
                answer_parts.append(token)
                yield (
                    f"event: token\n"
                    f"data: {json.dumps({'token': token})}\n\n"
                )

            answer = "".join(answer_parts)

            if answer:
                await save_message(
                    conversation_id=conv.conversation_id,
                    role="assistant",
                    content=answer,
                    db=db,
                )

            yield f"event: done\ndata: {json.dumps({'conversation_id': str(conv.conversation_id)})}\n\n"

        except asyncio.CancelledError:
            # Client disconnected. Do not mark an incomplete answer as complete.
            
            await db.rollback()
            raise

        except Exception:
            logger.exception("Chat streaming failed")
            await db.rollback()
            error_payload = {
                "message": "The assistant could not complete this response."
            }
            yield f"event: error\ndata: {json.dumps(error_payload)}\n\n"
        
    return StreamingResponse(
        stream_and_save(),
        media_type="text/event-stream",
        headers={
            "X-Conversation-ID": str(conv.conversation_id),
        },
    )
    

## Create a conversation
@router.post("/", status_code=201)
async def chat(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Generate a chat response based on the provided prompt.
    """
    response = await create_conversation(user_id=current_user, db=db)
    
    if not response:
        raise HTTPException(
            status_code=404, 
            detail="No conversations found for the current user.")
    return {
        "message": "Conversation created successfully.",
        "conversation": response
        }


# Get all chats for the current user
@router.get("/chats", status_code=200)
async def handle_get_chats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Generate a chat response based on the provided prompt.
    """
    
    # if not response:
    #     raise HTTPException(
    #         status_code=404, 
    #         detail="No conversations found for the current user.")
    return await get_conversations(current_user=current_user, db=db)


@router.get("/conversations/{conversation_id}/messages")
async def get_conversation_messages(
    conversation_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await get_conversation(
        conversation_id=conversation_id,
        current_user=current_user,
        db=db,
    )