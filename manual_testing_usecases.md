# Manual Testing Guide: `jobs.backend` (RAG-Enabled)

This guide provides 6 use cases to manually verify the backend API using the built-in **Swagger UI**.

## 🚀 Getting Started

1.  **Open Swagger UI**: In your browser, go to `http://localhost:8000/docs`.
2.  **Start Background Services**: Ensure both the FastAPI server AND the Celery worker are running:
    *   **FastAPI**: `uvicorn main:app --reload --port 8000`
    *   **Celery Worker**: `.venv\Scripts\python -m celery -A app.tasks.rag_tasks worker --loglevel=info -P gevent`
3.  **Authorize**: For endpoints with a lock icon 🔒, you will need to provide a Bearer token.
    - Follow **Easy Use Case #1** to get your token.
    - Click **Authorize** at the top of Swagger UI and paste your token.

---

## 🟢 Easy Use Cases (Basic Flow)

### 1. User Account Creation (Signup)
**Goal**: Create a new account to access protected features.
*   **Endpoint**: `POST /auth/signup`
*   **Steps**:
    1.  Click **Try it out**.
    2.  Enter a unique email and password.
    3.  Click **Execute**.
*   **Success Criteria**: Status `200 OK`. The response contains an `access_token`.

### 2. View Public Job Feed
**Goal**: Verify available job listings.
*   **Endpoint**: `GET /jobs/feed`
*   **Steps**: Use defaults and click **Execute**.
*   **Success Criteria**: Status `200 OK`. List of job objects returned.

---

## 🟡 Medium Use Cases (RAG Document Pipeline)

### 3. Upload Resume (New RAG Pipeline)
**Goal**: Upload a document to securely hosted Microsoft OneDrive and queue it for AI indexing.
*   **Endpoint**: `POST /rag/upload-document`
*   **Steps**:
    1.  Ensure you have **Authorized**.
    2.  Scroll to the **RAG Document Processing** section.
    3.  Click **Try it out** and upload a `.pdf` or `.docx` file.
    4.  Click **Execute**.
*   **Success Criteria**: Status `200 OK`. 
    - Response contains `doc_id` and a `file_url` (OneDrive/SharePoint).
    - Check your **Celery terminal** to see the `process_rag_document` task finish!

### 4. Create a Job Posting (Provider Role)
**Goal**: Post a new job listing.
*   **Endpoint**: `POST /jobs`
*   **Steps**: Enter title, raw description, and required skills. Click **Execute**.
*   **Success Criteria**: Status **`202 Accepted`**. (This is successful! It kicks off background AI enrichment).

---

## 🔴 Hard Use Cases (AI & Real-Time)

### 5. Semantic Job Matching
**Goal**: Verify AI fit analysis between a resume and a job.
*   **Endpoint**: `POST /jobs/{job_id}/match`
*   **Success Criteria**: Status `200 OK`. Response returns a `match_score` and `analysis_breakdown`.

### 6. AI-Powered Resume Tailoring
**Goal**: Generate a customized resume optimized for a job description.
*   **Endpoint**: `POST /jobs/{job_id}/tailor-resume`
*   **Success Criteria**: Status `200 OK`. Response returns a `tailored_resume` in Markdown.

---

## 🛠️ Pro Tips for Testing
*   **Celery Logs**: Watch the terminal window where you started the Celery worker. You'll see real-time logs when a document is uploaded and processed.
*   **202 Status**: Remember that `202 Accepted` is a **Success** code for Job Creation.
*   **Timeouts**: AI matching and tailoring can take 5-15 seconds — please be patient.
