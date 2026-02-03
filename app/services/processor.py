import logging
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Call
from app.db.enums import CallState
from app.services.ai_mock import mock_ai_transcription
from app.utils.retry import retry_with_backoff

logger = logging.getLogger(__name__)

async def process_call_ai(call_id: str, db: AsyncSession):
    result = await db.execute(
        select(Call).where(Call.id == call_id)
    )
    call = result.scalar_one_or_none()

    if not call:
        logger.error(f"Call {call_id} not found")
        return

    call.state = CallState.PROCESSING_AI
    await db.commit()

    try:
        transcription = await retry_with_backoff(
            mock_ai_transcription,
            call_id
        )

        logger.info(f"AI result: {transcription}")
        call.state = CallState.COMPLETED
        await db.commit()

    except Exception:
        logger.error(f"AI processing failed for call {call_id}")
        call.state = CallState.FAILED
        await db.commit()
