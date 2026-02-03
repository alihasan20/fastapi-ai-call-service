import random
import asyncio
from fastapi import HTTPException

async def mock_ai_transcription(call_id: str) -> str:
    # Simulate variable latency (1–3 seconds)
    await asyncio.sleep(random.randint(1, 3))

    # 25% failure rate
    if random.random() < 0.25:
        raise HTTPException(status_code=503, detail="AI service unavailable")

    return f"Transcription for call {call_id}"
