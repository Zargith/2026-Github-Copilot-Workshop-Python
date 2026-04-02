from datetime import datetime
from pathlib import Path

from app import SessionRepository


def test_repository_saves_and_reads_sessions(tmp_path: Path) -> None:
    storage_path = tmp_path / "sessions.json"
    repo = SessionRepository(storage_path)

    completed_at = datetime(2026, 4, 2, 10, 15, 0)
    repo.add_completed_work_session(completed_at)

    sessions = repo.get_all_sessions()
    assert len(sessions) == 1
    assert sessions[0] == completed_at


def test_repository_skips_invalid_entries(tmp_path: Path) -> None:
    storage_path = tmp_path / "sessions.json"
    storage_path.write_text(
        '[{"completed_at":"2026-04-02T09:00:00"},{"completed_at":"invalid"},{"foo":"bar"}]',
        encoding="utf-8",
    )

    repo = SessionRepository(storage_path)
    sessions = repo.get_all_sessions()

    assert len(sessions) == 1
    assert sessions[0] == datetime(2026, 4, 2, 9, 0, 0)
