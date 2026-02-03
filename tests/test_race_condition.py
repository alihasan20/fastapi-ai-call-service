import asyncio
import pytest
from httpx import AsyncClient
from httpx import ASGITransport
from app.main import app


@pytest.mark.asyncio
async def test_race_condition_packets():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test"
    ) as client:

        call_id = "race-call"

        payload = {
            "sequence": 1,
            "data": "hello",
            "timestamp": 1.0
        }

        responses = await asyncio.gather(
            client.post(f"/v1/call/stream/{call_id}", json=payload),
            client.post(f"/v1/call/stream/{call_id}", json=payload),
        )

        assert responses[0].status_code == 202
        assert responses[1].status_code == 202
