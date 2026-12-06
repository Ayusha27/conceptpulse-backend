from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Topic(Base):
    __tablename__ = "topics"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    active_students = Column(Integer, default=40, nullable=False)
    confusion_count = Column(Integer, default=0, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    doubts = relationship("Doubt", back_populates="topic", cascade="all, delete-orphan")


class Doubt(Base):
    __tablename__ = "doubts"

    id = Column(Integer, primary_key=True, index=True)
    topic_id = Column(Integer, ForeignKey("topics.id"), nullable=False)
    question = Column(String(140), nullable=False)
    upvotes = Column(Integer, default=1, nullable=False)
    resolved = Column(Boolean, default=False, nullable=False)

    topic = relationship("Topic", back_populates="doubts")