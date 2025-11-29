# Agentic Misinformation Platform Backend

This repository contains a production-minded FastAPI backend for the Agentic Misinformation Platform. It accepts screenshots or URLs, performs OCR, runs multi-stage LLM analyses, deduplicates via vector search, orchestrates follow-up investigations, and streams live agent logs.

## Features
- Python 3.11 async FastAPI service with structured JSON logging
- PostgreSQL storage with SQLAlchemy 2.0 models and Alembic migrations
- Redis cache plus Celery workers for asynchronous follow up tasks
- ChromaDB embeddings store with pgvector fallback for deduplication and analysis reuse
- OCR via Tesseract with Google Vision optional if `GOOGLE_VISION_KEY` is provided
- Evidence search abstraction over SerpAPI, NewsAPI, and DuckDuckGo scraping
- OpenAI Chat Completions wrapper with specialized prompts for each stage of the pipeline
- Screenshot and URL analysis endpoints plus watchlists, feedback, exports, and SSE agent log streaming

## Quickstart
1. Install system deps: `brew install tesseract redis postgres chroma` (or equivalents).
2. Copy `.env.example` to `.env` and fill in secrets.
3. Install Python deps: `pip install -e .`
4. Run database migrations: `alembic upgrade head`.
5. Start supporting services: `docker compose up -d db redis chroma`.
6. Launch the API: `uvicorn app.main:app --reload`.
7. Start Celery worker: `celery -A app.tasks worker -l info`.

## Docker
Use `docker compose up --build` to run the entire stack (API, worker, scheduler, db, redis, chroma).

## Tests
Run `pytest` (tests are left to implement based on your policies).
