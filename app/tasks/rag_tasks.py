import time
import asyncio
import os
from celery import Celery
from supabase import create_client, Client
from app.adapters.document_adapter import DocumentAdapter
from app.adapters.openai_embedding import OpenAIEmbeddingAdapter

from app.config import settings

# Initialize Supabase Admin Client
supabase_admin: Client = create_client(
    settings.supabase_url, 
    settings.supabase_service_role_key
)

# Initialize Celery app
celery_app = Celery(
    "rag_tasks", 
    broker=settings.celery_broker_url, 
    backend=settings.celery_result_backend
)

@celery_app.task(name="process_rag_document")
def process_rag_document(doc_id: str, user_id: str):
    """Background task to process document for RAG."""
    try:
        # Fetch document url
        res = supabase_admin.table("jobs_resumes").select("url").eq("doc_id", doc_id).execute()
        if not res.data:
            return f"Doc {doc_id} not found."

        file_url = res.data[0].get("url")

        # Status Update: Indexing
        supabase_admin.table("jobs_resumes").update({"status": "indexing"}).eq("doc_id", doc_id).execute()

        # Read the file
        if file_url and file_url.startswith("http"):
            import httpx
            with httpx.Client() as client:
                resp = client.get(file_url)
                resp.raise_for_status()
                file_bytes = resp.content
            # Try to get extension from URL or fallback to pdf
            ext = file_url.split(".")[-1].lower()
            if len(ext) > 4:  # If URL doesn't have a clean extension
                ext = "pdf"
        elif file_url and os.path.exists(file_url):
            with open(file_url, "rb") as f:
                file_bytes = f.read()
            ext = file_url.split(".")[-1].lower()
        else:
            raise ValueError(f"File not found or invalid URL: {file_url}")

        async def extract_and_embed():
            doc_adapter = DocumentAdapter()
            emb_adapter = OpenAIEmbeddingAdapter(api_key=settings.openai_api_key)
            
            text = await doc_adapter.extract_text(file_bytes, ext)
            if not text.strip():
                raise ValueError("No text could be extracted.")
                
            embedding = await emb_adapter.encode(text)
            
            # Persist extracted text and embedding to the user profile
            supabase_admin.table("users_jobs").update({
                "resume_text": text,
                "resume_embedding": embedding
            }).eq("id", user_id).execute()

        # Run extraction and embedding
        asyncio.run(extract_and_embed())
        
        # Status Update: Ready
        supabase_admin.table("jobs_resumes").update({"status": "ready"}).eq("doc_id", doc_id).execute()

        return f"Successfully processed document {doc_id}"

    except Exception as e:
        # Set status to failed on unhandled exception
        supabase_admin.table("jobs_resumes").update({"status": "failed"}).eq("doc_id", doc_id).execute()
        raise e
