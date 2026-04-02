"""Pomodoro Timer Flask application entry point."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

from flask import Flask, jsonify, render_template


WORK_MINUTES = 25


@dataclass
class ProgressSummary:
	"""Progress summary for a specific date."""

	completed_sessions: int
	focus_minutes: int


class SessionRepository:
	"""Store and read completed work sessions from a JSON file."""

	def __init__(self, storage_path: Path) -> None:
		self.storage_path = storage_path

	def _read(self) -> list[dict[str, Any]]:
		if not self.storage_path.exists():
			return []

		with self.storage_path.open("r", encoding="utf-8") as file:
			return json.load(file)

	def _write(self, sessions: list[dict[str, Any]]) -> None:
		self.storage_path.parent.mkdir(parents=True, exist_ok=True)
		with self.storage_path.open("w", encoding="utf-8") as file:
			json.dump(sessions, file, ensure_ascii=False, indent=2)

	def add_completed_work_session(self, completed_at: datetime) -> None:
		sessions = self._read()
		sessions.append({"completed_at": completed_at.isoformat()})
		self._write(sessions)

	def get_all_sessions(self) -> list[datetime]:
		raw_sessions = self._read()
		parsed: list[datetime] = []
		for entry in raw_sessions:
			value = entry.get("completed_at")
			if not isinstance(value, str):
				continue
			try:
				parsed.append(datetime.fromisoformat(value))
			except ValueError:
				continue
		return parsed


class ProgressService:
	"""Business logic for daily progress aggregation."""

	def __init__(
		self,
		repository: SessionRepository,
		work_minutes: int = WORK_MINUTES,
		now_provider: Callable[[], datetime] | None = None,
	) -> None:
		self.repository = repository
		self.work_minutes = work_minutes
		self.now_provider = now_provider or datetime.now

	def record_session(self) -> None:
		self.repository.add_completed_work_session(self.now_provider())

	def get_today_summary(self) -> ProgressSummary:
		today = self.now_provider().date()
		today_sessions = [s for s in self.repository.get_all_sessions() if s.date() == today]
		completed = len(today_sessions)
		return ProgressSummary(
			completed_sessions=completed,
			focus_minutes=completed * self.work_minutes,
		)


def create_app(storage_path: Path | None = None, testing: bool = False) -> Flask:
	"""Application factory."""
	app = Flask(__name__)
	app.config["TESTING"] = testing

	resolved_storage_path = storage_path or (Path(app.root_path) / "data" / "sessions.json")
	service = ProgressService(SessionRepository(resolved_storage_path))

	@app.route("/")
	def index() -> str:
		"""Render the main Pomodoro timer page."""
		return render_template("index.html")

	@app.get("/api/progress/today")
	def get_today_progress() -> Any:
		summary = service.get_today_summary()
		return jsonify(
			{
				"completed_sessions": summary.completed_sessions,
				"focus_minutes": summary.focus_minutes,
			}
		)

	@app.post("/api/session/complete")
	def complete_session() -> Any:
		service.record_session()
		summary = service.get_today_summary()
		return jsonify(
			{
				"message": "Session recorded",
				"completed_sessions": summary.completed_sessions,
				"focus_minutes": summary.focus_minutes,
			}
		), 201

	return app


app = create_app()


if __name__ == "__main__":
	app.run(debug=True)
