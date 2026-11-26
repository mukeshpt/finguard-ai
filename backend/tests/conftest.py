import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

os.environ.setdefault("AI_PROVIDER", "heuristic")
os.environ.setdefault("SEARCH_PROVIDER", "local_rag")

from app.db.base import Base
from app.db.seed import seed_knowledge_and_demo_data
from app.db.session import get_db
from app.main import create_app


@pytest.fixture()
def test_client(tmp_path):
    db_file = tmp_path / "test_finguard.db"
    engine = create_engine(
        f"sqlite:///{db_file.as_posix()}",
        connect_args={"check_same_thread": False},
    )
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    db = TestingSession()
    seed_knowledge_and_demo_data(db)
    db.close()

    app = create_app()

    def override_get_db():
        session = TestingSession()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client
    engine.dispose()


def register_and_get_headers(client: TestClient, email: str = "alice@example.com", password: str = "StrongPass123!") -> dict:
    resp = client.post(
        "/api/auth/register",
        json={"name": "Alice Investor", "email": email, "password": password},
    )
    assert resp.status_code == 201, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
