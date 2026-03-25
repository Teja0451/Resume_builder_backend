import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()
supabase = create_client(os.environ['SUPABASE_URL'], os.environ['SUPABASE_SERVICE_ROLE_KEY'])

try:
    print("Checking users_jobs...")
    # Explicitly select resume_text to force it to be returned even if null initially
    users = supabase.table('users_jobs').select('id, email, resume_text').limit(3).execute()
    for u in users.data:
        has_text = bool(u.get('resume_text'))
        emb = supabase.table('users_jobs').select('resume_embedding').eq('id', u['id']).execute()
        has_emb = bool(emb.data and emb.data[0].get('resume_embedding'))
        print(f"ID: {u.get('id')}, Has Text: {has_text}, Has Embedding: {has_emb}")
except Exception as e:
    print("Error querying users_jobs:", e)

try:
    print("\nChecking latest jobs_resumes status...")
    res = supabase.table('jobs_resumes').select('doc_id, status').order('created_at', desc=True).limit(3).execute()
    for r in res.data:
        print(r)
except Exception as e:
    print("Error querying jobs_resumes:", e)
