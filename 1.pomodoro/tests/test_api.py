from pathlib import Path

from app import create_app


def test_progress_endpoints(tmp_path: Path) -> None:
    app = create_app(storage_path=tmp_path / "sessions.json", testing=True)
    client = app.test_client()

    initial = client.get("/api/progress/today")
    assert initial.status_code == 200
    assert initial.get_json() == {"completed_sessions": 0, "focus_minutes": 0}

    completed = client.post("/api/session/complete")
    assert completed.status_code == 201
    assert completed.get_json()["message"] == "Session recorded"
    assert completed.get_json()["completed_sessions"] == 1
    assert completed.get_json()["focus_minutes"] == 25

    after = client.get("/api/progress/today")
    assert after.status_code == 200
    assert after.get_json() == {"completed_sessions": 1, "focus_minutes": 25}
