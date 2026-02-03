# AI Call Processing Service – FastAPI Backend

## Methodology

This service simulates a PBX backend that ingests real-time audio metadata packets for ongoing calls.

The system is designed to:
- Accept packets without blocking the API
- Handle out-of-order or missing packets gracefully
- Safely handle concurrent requests for the same call
- Offload AI processing to background tasks

Call ingestion is fully asynchronous. Database constraints are used as the source of truth for concurrency safety instead of in-memory locks, ensuring reliability under high load.

AI transcription is simulated using a flaky external service and processed asynchronously with retries to guarantee eventual completion.

---

## Technical Details

### Tech Stack
- FastAPI (async)
- SQLAlchemy Async ORM
- SQLite (async via aiosqlite)
- httpx (ASGITransport) for async integration testing
- pytest + pytest-asyncio

### Core Design Decisions

**Non-blocking ingestion**
- `/v1/call/stream/{call_id}` always returns `202 Accepted`
- Packet sequence is validated, but ingestion never blocks

**Call State Management**
- Calls move through defined states:
  - `IN_PROGRESS`
  - `PROCESSING_AI`
  - `COMPLETED`
  - `FAILED`
  - `ARCHIVED`

**Concurrency Handling**
- Database uniqueness constraints prevent duplicate call creation
- Race conditions are handled gracefully using `IntegrityError` handling
- Concurrent packet ingestion is tested via integration tests

**Flaky AI Service Simulation**
- 25% failure rate
- Random latency between 1–3 seconds
- Automatic retries using exponential backoff
- Background task execution to avoid blocking the API

---

## Setup Instructions

### 1. Clone the repository
```bash
git clone <repository-url>
cd fastapi-ai-call-service
```

### 2. Create and activate virtual environment
python -m venv venv
source venv/bin/activate

### 3. Install dependencies
pip install -r requirements.txt

### 4. Run the server
uvicorn app.main:app --reload

### 5. Run tests
pytest
