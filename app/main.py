import time
import math
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from prometheus_fastapi_instrumentator import Instrumentator

from app.database import engine, Base, get_db
from app.models import Topic, Doubt
from app.schemas import TopicCreate, DoubtCreate, DoubtOut, ClassroomStateOut
from app.metrics import CONFUSION_RATIO, ALERTS_TRIGGERED


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="ConceptPulse 3-Tier API",
    version="1.0.0",
    lifespan=lifespan,
)
Instrumentator().instrument(app).expose(app)


def get_or_create_active_topic(db: Session) -> Topic:
    topic = (
        db.query(Topic)
        .filter(Topic.is_active.is_(True))
        .order_by(Topic.id.desc())
        .first()
    )
    if not topic:
        topic = Topic(
            title="Docker Bridge Networking & DNS",
            active_students=40,
            confusion_count=2,
            is_active=True,
        )
        db.add(topic)
        db.commit()
        db.refresh(topic)
    return topic


def calculate_ratio(confusion_count: int, active_students: int) -> float:
    return round((confusion_count / max(active_students, 1)) * 100, 1)


@app.get("/api/health")
def health_check():
    return {"status": "healthy", "version": "v1.0", "tier": "FastAPI Backend"}


@app.get("/api/state", response_model=ClassroomStateOut)
def get_classroom_state(db: Session = Depends(get_db)):
    topic = get_or_create_active_topic(db)
    doubts = (
        db.query(Doubt)
        .filter(Doubt.topic_id == topic.id)
        .order_by(Doubt.upvotes.desc(), Doubt.id.desc())
        .all()
    )
    ratio = calculate_ratio(topic.confusion_count, topic.active_students)
    CONFUSION_RATIO.set(ratio)
    return {
        "topic": {
            "id": topic.id,
            "title": topic.title,
            "active_students": topic.active_students,
            "confusion_count": topic.confusion_count,
            "confusion_percent": ratio,
            "alert": ratio >= 25.0,
        },
        "doubts": doubts,
    }


@app.post("/api/topics", status_code=201)
def start_new_topic(payload: TopicCreate, db: Session = Depends(get_db)):
    db.query(Topic).filter(Topic.is_active.is_(True)).update({"is_active": False})
    new_topic = Topic(
        title=payload.title,
        active_students=payload.active_students,
        confusion_count=0,
        is_active=True,
    )
    db.add(new_topic)
    db.commit()
    db.refresh(new_topic)
    CONFUSION_RATIO.set(0.0)
    return {
        "id": new_topic.id,
        "title": new_topic.title,
        "active_students": new_topic.active_students,
        "confusion_count": 0,
        "confusion_percent": 0.0,
        "alert": False,
    }


@app.post("/api/pulse")
def signal_confusion(count: int = Query(default=1, ge=1, le=500), db: Session = Depends(get_db)):
    topic = get_or_create_active_topic(db)
    prev_ratio = calculate_ratio(topic.confusion_count, topic.active_students)
    topic.confusion_count = min(topic.confusion_count + count, topic.active_students)
    db.commit()
    db.refresh(topic)

    new_ratio = calculate_ratio(topic.confusion_count, topic.active_students)
    CONFUSION_RATIO.set(new_ratio)
    if prev_ratio < 25.0 and new_ratio >= 25.0:
        ALERTS_TRIGGERED.inc()

    return {
        "confusion_count": topic.confusion_count,
        "confusion_percent": new_ratio,
        "alert": new_ratio >= 25.0,
    }


@app.post("/api/reset-pulse")
def reset_confusion(db: Session = Depends(get_db)):
    topic = get_or_create_active_topic(db)
    topic.confusion_count = 0
    db.commit()
    CONFUSION_RATIO.set(0.0)
    return {"status": "reset", "confusion_percent": 0.0}


@app.post("/api/doubts", response_model=DoubtOut, status_code=201)
def add_doubt(payload: DoubtCreate, db: Session = Depends(get_db)):
    topic = get_or_create_active_topic(db)
    doubt = Doubt(topic_id=topic.id, question=payload.question)
    db.add(doubt)
    db.commit()
    db.refresh(doubt)
    return doubt


@app.post("/api/doubts/{doubt_id}/upvote")
def upvote_doubt(doubt_id: int, db: Session = Depends(get_db)):
    doubt = db.query(Doubt).filter(Doubt.id == doubt_id).first()
    if not doubt:
        raise HTTPException(status_code=404, detail="Doubt not found")
    doubt.upvotes += 1
    db.commit()
    return {"id": doubt.id, "upvotes": doubt.upvotes}


@app.post("/api/doubts/{doubt_id}/resolve")
def resolve_doubt(doubt_id: int, db: Session = Depends(get_db)):
    doubt = db.query(Doubt).filter(Doubt.id == doubt_id).first()
    if not doubt:
        raise HTTPException(status_code=404, detail="Doubt not found")
    doubt.resolved = True
    db.commit()
    return {"id": doubt.id, "resolved": True}


@app.post("/api/stress")
def simulate_rush(db: Session = Depends(get_db)):
    """Simulates a 12-student confusion spike + 2s CPU burst for Grafana demo."""
    end_time = time.time() + 2.0
    while time.time() < end_time:
        math.sqrt(987654.321)
    return signal_confusion(count=12, db=db)