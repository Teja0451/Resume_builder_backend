import os
import asyncio
from dotenv import load_dotenv
from app.tasks.rag_tasks import process_rag_document
from supabase import create_client

load_dotenv()

c = create_client(os.environ['SUPABASE_URL'], os.environ['SUPABASE_SERVICE_ROLE_KEY'])
res = c.table('jobs_resumes').select('*').order('created_at', desc=True).limit(1).execute()

if res.data:
    doc_id = res.data[0]['doc_id']
    user = c.table('users_jobs').select('id').limit(1).execute()
    user_id = user.data[0]['id']
    print(f"Testing doc_id: {doc_id}, user_id: {user_id}")
    try:
        process_rag_document(doc_id, user_id)
        print("Success!")
    except Exception as e:
        import traceback
        traceback.print_exc()
else:
    print("No jobs_resumes found.")
