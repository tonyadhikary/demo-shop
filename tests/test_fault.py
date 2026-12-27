import pytest
from fastapi.testclient import TestClient

from app import fault
from app.main import create_app


@pytest.fixture
def in_kubernetes(monkeypatch):
    monkeypatch.setenv("KUBERNETES_SERVICE_HOST", "10.0.0.1")
    monkeypatch.setattr(fault, "SECONDS", 0.05)


def answers(kind, monkeypatch, path="/products"):
    monkeypatch.setattr(fault, "FAULT", kind)
    client = TestClient(create_app())
    return [client.get(path) for _ in range(10)]


def test_errors(in_kubernetes, monkeypatch):
    assert [r.status_code for r in answers("errors", monkeypatch)].count(500) == 4


def test_slow(in_kubernetes, monkeypatch):
    results = answers("slow", monkeypatch)
    assert all(r.status_code == 200 and r.elapsed.total_seconds() >= 0.05 for r in results)


def test_page(in_kubernetes, monkeypatch):
    assert all(r.status_code == 500 for r in answers("page", monkeypatch))
    assert all(r.status_code == 200 for r in answers("page", monkeypatch, "/"))


def test_hangs(in_kubernetes, monkeypatch):
    monkeypatch.setattr(fault, "FOREVER", 0.05)
    assert all(r.elapsed.total_seconds() >= 0.05 for r in answers("hangs", monkeypatch))


def test_none(in_kubernetes, monkeypatch):
    assert all(r.status_code == 200 for r in answers("none", monkeypatch))


@pytest.mark.parametrize("path", ["/healthz", "/metrics"])
def test_health_and_metrics_always_work(in_kubernetes, monkeypatch, path):
    assert all(r.status_code == 200 for r in answers("errors", monkeypatch, path))


# Otherwise the tests on GitHub would stop the release before it starts.
def test_only_in_kubernetes(monkeypatch):
    monkeypatch.delenv("KUBERNETES_SERVICE_HOST", raising=False)
    assert all(r.status_code == 200 for r in answers("errors", monkeypatch))


def test_faults_are_counted(in_kubernetes, monkeypatch):
    from prometheus_client import REGISTRY

    def count():
        labels = {"method": "GET", "path": "unmatched", "status": "500"}
        return REGISTRY.get_sample_value("http_requests_total", labels) or 0

    before = count()
    answers("errors", monkeypatch)
    assert count() == before + 4
