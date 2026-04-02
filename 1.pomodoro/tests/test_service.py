from datetime import datetime

from app import ProgressService


class FakeSessionRepository:
    def __init__(self, sessions: list[datetime] | None = None) -> None:
        self.sessions = sessions or []

    def add_completed_work_session(self, completed_at: datetime) -> None:
        self.sessions.append(completed_at)

    def get_all_sessions(self) -> list[datetime]:
        return list(self.sessions)


def test_get_today_summary_counts_only_today_sessions() -> None:
    now = datetime(2026, 4, 2, 12, 0, 0)
    repo = FakeSessionRepository(
        [
            datetime(2026, 4, 2, 8, 0, 0),
            datetime(2026, 4, 2, 9, 0, 0),
            datetime(2026, 4, 1, 22, 0, 0),
        ]
    )

    service = ProgressService(repo, work_minutes=25, now_provider=lambda: now)
    summary = service.get_today_summary()

    assert summary.completed_sessions == 2
    assert summary.focus_minutes == 50


def test_record_session_uses_now_provider() -> None:
    now = datetime(2026, 4, 2, 15, 30, 0)
    repo = FakeSessionRepository()

    service = ProgressService(repo, now_provider=lambda: now)
    service.record_session()

    assert repo.get_all_sessions() == [now]
