from sqlalchemy import Column, String, Integer, Float, ForeignKey, Enum, UniqueConstraint
from sqlalchemy.orm import relationship
from app.db.database import Base
from app.db.enums import CallState

class Call(Base):
    __tablename__ = "calls"

    id = Column(String, primary_key=True, index=True)
    state = Column(Enum(CallState), default=CallState.IN_PROGRESS)

    packets = relationship(
        "Packet",
        back_populates="call",
        cascade="all, delete-orphan"
    )

class Packet(Base):
    __tablename__ = "packets"

    __table_args__ = (
        UniqueConstraint("call_id", "sequence", name="uq_call_sequence"),
    )

    id = Column(Integer, primary_key=True, index=True)
    call_id = Column(String, ForeignKey("calls.id"), index=True)
    sequence = Column(Integer, nullable=False)
    data = Column(String, nullable=False)
    timestamp = Column(Float, nullable=False)

    call = relationship("Call", back_populates="packets")
