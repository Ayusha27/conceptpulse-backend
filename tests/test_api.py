import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

TEST_DB_URL = "sqlite:///./test_conceptpulse.db"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def test_health_endpoint():
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"


def test_initial_classroom_state():
    res = client.get("/api/state")
    assert res.status_code == 200
    data = res.json()
    assert data["topic"]["title"] == "Docker Bridge Networking & DNS"
    assert data["topic"]["confusion_percent"] == 5.0
    assert data["topic"]["alert"] is False


def test_launch_topic_and_trigger_threshold_alert():
    topic_res = client.post("/api/topics", json={"title": "Kubernetes ClusterIP", "active_students": 40})
    assert topic_res.status_code == 201
    assert topic_res.json()["confusion_percent"] == 0.0

    # 9 students = 22.5% (below 25% threshold)
    res_below = client.post("/api/pulse?count=9")
    assert res_below.json()["confusion_percent"] == 22.5
    assert res_below.json()["alert"] is False

    # +1 student = 10/40 = 25.0% (triggers alert)
    res_alert = client.post("/api/pulse?count=1")
    assert res_alert.json()["confusion_percent"] == 25.0
    assert res_alert.json()["alert"] is True

    # Reset clears confusion back to 0%
    reset_res = client.post("/api/reset-pulse")
    assert reset_res.json()["confusion_percent"] == 0.0


def test_micro_doubts_lifecycle():
    create_res = client.post("/api/doubts", json={"question": "What is the difference between targetPort and port?"})
    assert create_res.status_code == 201
    doubt_id = create_res.json()["id"]
    assert create_res.json()["upvotes"] == 1

    upvote_res = client.post(f"/api/doubts/{doubt_id}/upvote")
    assert upvote_res.json()["upvotes"] == 2

    resolve_res = client.post(f"/api/doubts/{doubt_id}/resolve")
    assert resolve_res.json()["resolved"] is True


def test_prometheus_metrics_exposed():
    client.get("/api/state")
    metrics_res = client.get("/metrics")
    assert metrics_res.status_code == 200
    assert "conceptpulse_confusion_percentage" in metrics_res.text