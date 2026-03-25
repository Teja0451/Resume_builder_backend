import os, json
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()
supabase = create_client(os.environ['SUPABASE_URL'], os.environ['SUPABASE_SERVICE_ROLE_KEY'])

print("\n--- RECENT RESUMES ---")
try:
    resumes = supabase.table('jobs_resumes').select('*').order('created_at', desc=True).limit(2).execute()
    for r in resumes.data:
        print(f"Doc ID: {r.get('doc_id')}, Status: {r.get('status')}, URL: {r.get('url')}")
except Exception as e:
    print("Resumes Query Error:", e)

print("\n--- ALL USERS ---")
try:
    users = supabase.table('users').select('*').limit(2).execute()
    for u in users.data:
        print(f"User ID: {u.get('id')}, keys: {list(u.keys())}")
except Exception as e:
    print("Users Query Error:", e)
