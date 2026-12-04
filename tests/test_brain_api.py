"""Integration tests for the brain CRUD API."""
from __future__ import annotations

import pytest
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


@pytest.fixture
def client(api_engine):
    from backend.app.core.database import get_db
    from backend.app.core.config import settings
    from backend.app.api.health import router as health_router
    from backend.app.api.brains import router as brains_router
    from backend.app.api.ingest import router as ingest_router
    from backend.app.api.retrieval import router as retrieval_router

    _Session = sessionmaker(bind=api_engine)

    def override_db():
        db = _Session()
        try:
            yield db
        finally:
            db.close()

    test_app = FastAPI(title="SecondMind Test", version="1.0.0")
    test_app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    test_app.include_router(health_router)
    test_app.include_router(brains_router, prefix="/api/v1")
    test_app.include_router(ingest_router, prefix="/api/v1")
    test_app.include_router(retrieval_router, prefix="/api/v1")
    test_app.dependency_overrides[get_db] = override_db

    with TestClient(test_app) as c:
        yield c


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_create_brain(client):
    resp = client.post("/api/v1/brains", json={"name": "test-brain-api", "domain": "engineering"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "test-brain-api"
    assert data["domain"] == "engineering"
    assert "id" in data


def test_list_brains(client):
    client.post("/api/v1/brains", json={"name": "brain-list-one"})
    client.post("/api/v1/brains", json={"name": "brain-list-two"})
    resp = client.get("/api/v1/brains")
    assert resp.status_code == 200
    names = [b["name"] for b in resp.json()]
    assert "brain-list-one" in names
    assert "brain-list-two" in names


def test_get_brain(client):
    created = client.post("/api/v1/brains", json={"name": "my-brain-get"}).json()
    resp = client.get(f"/api/v1/brains/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["id"] == created["id"]


def test_get_brain_not_found(client):
    resp = client.get("/api/v1/brains/does-not-exist")
    assert resp.status_code == 404


def test_update_brain(client):
    created = client.post("/api/v1/brains", json={"name": "update-me-brain"}).json()
    resp = client.patch(
        f"/api/v1/brains/{created['id']}",
        json={"description": "Updated description"},
    )
    assert resp.status_code == 200
    assert resp.json()["description"] == "Updated description"


def test_delete_brain(client):
    created = client.post("/api/v1/brains", json={"name": "delete-me-brain"}).json()
    resp = client.delete(f"/api/v1/brains/{created['id']}")
    assert resp.status_code == 204
    # Verify gone
    assert client.get(f"/api/v1/brains/{created['id']}").status_code == 404
