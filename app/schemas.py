from typing import List
from pydantic import BaseModel, Field, ConfigDict


class TopicCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=120)
    active_students: int = Field(default=40, ge=1, le=1000)


class TopicOut(BaseModel):
    id: int
    title: str
    active_students: int
    confusion_count: int
    confusion_percent: float
    alert: bool


class DoubtCreate(BaseModel):
    question: str = Field(..., min_length=2, max_length=140)


class DoubtOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    topic_id: int
    question: str
    upvotes: int
    resolved: bool


class ClassroomStateOut(BaseModel):
    topic: TopicOut
    doubts: List[DoubtOut]