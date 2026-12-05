from .embedding import Embedding, EmbeddingBacher
from core.settings import settings
from sqlalchemy.ext.asyncio import AsyncSession
from models.models import Chunk
from uuid import UUID

""" We will put this function in a background task"""

async def embedd_document_task(
    document_version_id,
    chunks,
    db: AsyncSession,
    model_name=settings.EMBEDDINGS_MODEL,
):
    embedding = Embedding(model_name)
    batcher = EmbeddingBacher(batch_size=64)

    saved_chunks = []

    for batch in batcher.get_batches(chunks):
        texts_to_embed = [chunk.content for chunk in batch]
        embeddings = embedding.embed(texts_to_embed)

        database_chunks = []

        for chunk, vector in zip(batch, embeddings):
            database_chunks.append(
                Chunk(
                    id=UUID(chunk.id),
                    document_version_id=UUID(chunk.document_version_id),
                    chunk_index=chunk.chunk_index,
                    content=chunk.content,
                    content_hash=chunk.content_hash,
                    embedding=vector,
                    chunk_metadata=chunk.chunk_metadata,
                )
            )

        db.add_all(database_chunks)
        await db.flush()

        saved_chunks.extend(database_chunks)

    return saved_chunks