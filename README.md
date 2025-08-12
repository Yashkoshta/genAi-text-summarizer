GenAI Text Summarizer
A FastAPI backend service that uses the OpenAI API to summarize text and optionally generate Q&A pairs.
Supports both synchronous summaries (fast path) and asynchronous background processing via Celery + Redis with caching for repeated requests.

🚀 Features
Text Summarization with optional Q&A generation
FastAPI RESTful API with Swagger & ReDoc documentation
Asynchronous processing via Celery
Caching with Redis to avoid recomputing results
Dockerized for simple deployment
Both sync & async endpoints for flexibility

📂 Architecture Overview
Components:
FastAPI → Handles API requests and responses
Celery → Executes AI tasks asynchronously
Redis → Message broker, result backend & caching layer
OpenAI API → Generates summaries, highlights, and Q&A
Docker Compose → Runs all services together

Flow:
Client sends request to FastAPI
Redis cache is checked for existing results
Synchronous path → Calls OpenAI API directly if no cache
Asynchronous path → Sends job to Celery worker
Celery worker runs the AI task, stores result in Redis
API returns result to the client

📦 Prerequisites
Docker Desktop installed & running
Git (optional, for cloning)
A valid OpenAI API Key

🛠 Setup Instructions
1️⃣ Clone the repository
bash
git clone https://github.com/Yashkoshta/genAi-text-summarizer.git
cd genAi-text-summarizer

2️⃣ Create a .env file
text
"OPENAI_API_KEY=sk-your-openai-key-here
AI_MODE=openai
MODEL_NAME=gpt-4o-mini
REDIS_URL=redis://redis:6379/0
CACHE_TTL_SECONDS=3600
Replace sk-your-openai-key-here with your actual key."

3️⃣ Run with Docker Compose
bash
docker compose up --build

This will start:
FastAPI server → http://localhost:8000
Celery worker
Redis instance

📖 Usage Guide
Access API Docs
Swagger UI → http://localhost:8000/docs

ReDoc → http://localhost:8000/redoc

Example: Synchronous Summarization
bash
curl -X POST "http://localhost:8000/summarize" \
-H "Content-Type: application/json" \
-d '{
  "text": "FastAPI is a modern, fast web framework for Python that supports type hints...",
  "max_summary_tokens": 100,
  "style": "concise",
  "include_qa": true
}'

📡 API Reference
POST /summarize
Description: Generate a summary (and optional Q&A) synchronously.
Request Body:

json
{
  "text": "string",
  "max_summary_tokens": 150,
  "style": "concise",
  "include_qa": true
}
Response:

json
{
  "summary": "string",
  "highlights": ["string", "string"],
  "qa_pairs": [{ "question": "string", "answer": "string" }]
}
POST /submit
Description: Submit an async summarization task.
Response:

json
{ "task_id": "string" }
GET /status/{task_id}
Description: Returns status of a background job.
Example Response:

json
{ "status": "PENDING", "result_ready": false }
GET /result/{task_id}
Description: Fetch the result of a completed background job.

🧩 Example Input/Output
Input:

json
{
  "text": "FastAPI is a modern, high-performance, Python web framework for building APIs...",
  "max_summary_tokens": 100,
  "style": "concise",
  "include_qa": true
}
Output:
json
{
  "summary": "FastAPI is a Python framework for quickly building APIs with type hints and automatic docs.",
  "highlights": [
    "High performance",
    "Type hints for validation",
    "Automatic documentation"
  ],
  "qa_pairs": [
    {
      "question": "What is FastAPI?",
      "answer": "A high-performance Python framework for building APIs."
    }
  ]
}

🐳 Docker Commands
Run:
bash
docker compose up --build
Stop:

bash
docker compose down
Rebuild after changes:

bash
docker compose up --build --force-recreate

📌 Assumptions
The OpenAI key is valid and active.
Input text is within model’s token limits.
Redis and Celery are running before API calls.
Client handles polling for async tasks.
