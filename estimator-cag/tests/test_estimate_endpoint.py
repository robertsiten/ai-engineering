from fastapi.testclient import TestClient

from app.dependencies import get_llm_wrapper
from app.main import app

DESCRIPTION = "A shared appointment scheduler for small medical practices."
REQUEST = {
    "description": DESCRIPTION,
    "project_type": "web_saas",
    "detail_level": "medium",
    "output_format": "phases_table",
}


class StubWrapper:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def complete(self, **kwargs: str) -> dict:
        self.calls.append(kwargs)
        return {"estimation": "## Estimate\n120 hours"}


def test_estimate_uses_separate_messages_and_returns_version() -> None:
    stub = StubWrapper()
    app.dependency_overrides[get_llm_wrapper] = lambda: stub
    try:
        with TestClient(app) as client:
            response = client.post("/api/v1/estimate", json=REQUEST)
        assert response.status_code == 200
        assert response.json() == {"text": "## Estimate\n120 hours", "prompt_version": "v1"}
        assert len(stub.calls) == 1
        assert "phases_table" in stub.calls[0]["system_prompt"]
        assert DESCRIPTION in stub.calls[0]["user_message"]
    finally:
        app.dependency_overrides.pop(get_llm_wrapper, None)


def test_estimate_rejects_invalid_request_without_calling_model() -> None:
    stub = StubWrapper()
    app.dependency_overrides[get_llm_wrapper] = lambda: stub
    try:
        with TestClient(app) as client:
            response = client.post("/api/v1/estimate", json={**REQUEST, "description": "short"})
            invalid_enum = client.post(
                "/api/v1/estimate", json={**REQUEST, "project_type": "MOBILE_APP"}
            )
        assert response.status_code == 422
        assert invalid_enum.status_code == 422
        assert stub.calls == []
    finally:
        app.dependency_overrides.pop(get_llm_wrapper, None)
