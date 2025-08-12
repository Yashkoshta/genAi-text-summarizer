# genAi-text-summarizer
GenAI summarizer built with FastAPI, Celery workers, Redis caching, and OpenAI API.

## What it does
A FastAPI backend that uses a generative AI model to summarize text and optionally produce Q&A pairs.
Supports both synchronous summaries (fast path) and asynchronous processing via Celery + Redis.

## Features
- /summarize: synchronous endpoint (with caching)
- /submit: submit async job (returns task_id)
- /status/{task_id}: get job status
- /result/{task_id}: fetch job result
- Redis caching for repeated requests (TTL configurable)
- Docker + docker-compose for local dev (web + worker + redis)

## Quickstart (local)
1. Clone repo
2. Create `.env` with:
