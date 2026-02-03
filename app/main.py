from fastapi import FastAPI, status, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
import logging

from app.db.database import engine, Base, get_db
from app.db.models import Call, Packet
from app.db.enums import CallState
from app.schemas.call import PacketIn
from app.services.processor import process_call_ai

app = FastAPI(title="AI Call Processing Service")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post(
    "/v1/call/stream/{call_id}",
    status_code=status.HTTP_202_ACCEPTED
)
async def ingest_packet(
    call_id: str,
    packet: PacketIn,
    db: AsyncSession = Depends(get_db)
):
    # Ensure call exists (race-condition safe)
    result = await db.execute(
        select(Call).where(Call.id == call_id)
    )
    call = result.scalar_one_or_none()

    if not call:
        try:
            call = Call(id=call_id, state=CallState.IN_PROGRESS)
            db.add(call)
            await db.commit()
        except IntegrityError:
            # Another concurrent request created the call
            await db.rollback()

    # Get last sequence
    seq_result = await db.execute(
        select(func.max(Packet.sequence))
        .where(Packet.call_id == call_id)
    )
    last_sequence = seq_result.scalar()

    if last_sequence is not None and packet.sequence != last_sequence + 1:
        logger.warning(
            f"Sequence mismatch for call {call_id}. "
            f"Expected {last_sequence + 1}, got {packet.sequence}"
        )

    try:
        db.add(
            Packet(
                call_id=call_id,
                sequence=packet.sequence,
                data=packet.data,
                timestamp=packet.timestamp
            )
        )
        await db.commit()
    except IntegrityError:
        await db.rollback()
        logger.warning(
            f"Duplicate packet ignored for call {call_id}, "
            f"sequence {packet.sequence}"
        )

    return {"message": "Packet accepted"}


@app.post("/v1/call/complete/{call_id}")
async def complete_call(
    call_id: str,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    background_tasks.add_task(process_call_ai, call_id, db)
    return {"message": "AI processing started"}
