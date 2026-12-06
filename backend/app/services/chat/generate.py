from rag.retrieval.hybrid_search import hybrid_search
from rag.embedding.embedding import Embedding
from core.settings import settings
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from database.db import get_db
from rag.prompts.construct_prompt import construct_prompt
from core.settings import settings
from groq import AsyncGroq
import asyncio
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

embedding_model = Embedding(settings.EMBEDDINGS_MODEL)

client = AsyncGroq(api_key=settings.LLM_API_KEY.get_secret_value())

async def generate_answers(
    query: str,
    conversation_history: list[dict],
    db: AsyncSession,
):
    # 1. Retrieve relevant documents
    retrieve = await hybrid_search(
        query, 
        embedding_fn=embedding_model,
        top_k=5,
        candidates=10,
        db=db)
    # 2. Construct the prompt
    prompt = construct_prompt(query, retrieve, conversation_history)
    # 3. Call the LLM
    
    
    try:
        completions = await client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model = settings.LLM_MODEL,
            temperature=0.7,
            max_completion_tokens=2048,
            stream=True,
        ) 
        
        async for chunk in completions:
            if chunk.choices and chunk.choices[0].delta.content:
                
                token = chunk.choices[0].delta.content
                
                # This will help for SSE streaming
                if token:
                    yield token
                    await asyncio.sleep(0) 
                
        # yield "data: [DONE]\n\n"
      
    # If anything happens mid stream -- later we shall return gracefully to the client  
    except asyncio.CancelledError as e:
        logger.exception("AI generation failed")
        raise e
    