"""
User service — profile retrieval and resume processing orchestration.
Depends on ports only (Dependency Inversion).
"""

import os
import re
import uuid
from typing import Any

from app.ports.database_port import DatabasePort
from app.ports.document_port import DocumentPort
from app.ports.embedding_port import EmbeddingPort

class UserService:
    """Orchestrates user-related business logic."""

    def __init__(
        self,
        db: DatabasePort,
        doc_parser: DocumentPort,
        embeddings: EmbeddingPort,
    ) -> None:
        self._db = db
        self._doc = doc_parser
        self._emb = embeddings

    async def get_profile(self, user_id: str) -> dict[str, Any] | None:
        """Fetch user profile from the data store."""
        return await self._db.get_user(user_id)

    async def process_resume(
        self,
        user_id: str,
        file_bytes: bytes,
        file_name: str,
        content_type: str,
    ) -> int:
        """
        Resume pipeline (deprecated — switch to RAG):
        1. Extract text from document (PDF or DOCX)
        2. Generate embedding vector
        3. Store text and embedding in the user record

        Returns the number of characters extracted.
        """
        # Determine file extension
        ext = os.path.splitext(file_name)[1].lower().lstrip(".")

        # Step 1: Extract text from document
        text = await self._doc.extract_text(file_bytes, ext)
        if not text.strip():
            raise ValueError(
                f"Could not extract any text from the uploaded .{ext} file"
            )

        # Step 2: Generate embedding
        embedding = await self._emb.encode(text)

        # Step 3: Persist everything
        await self._db.upsert_user(
            user_id,
            {
                "resume_text": text,
                "resume_embedding": embedding,
                "resume_file_name": file_name,
            },
        )

        return len(text)
