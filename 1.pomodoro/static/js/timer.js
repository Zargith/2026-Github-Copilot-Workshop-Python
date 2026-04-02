const WORK_SECONDS = 25 * 60;
const BREAK_SECONDS = 5 * 60;

const timerTextEl = document.getElementById("timerText");
const modeLabelEl = document.getElementById("modeLabel");
const startPauseBtnEl = document.getElementById("startPauseBtn");
const resetBtnEl = document.getElementById("resetBtn");
const ringProgressEl = document.getElementById("ringProgress");
const completedSessionsEl = document.getElementById("completedSessions");
const focusTimeEl = document.getElementById("focusTime");

const ringRadius = Number(ringProgressEl.getAttribute("r"));
const ringCircumference = 2 * Math.PI * ringRadius;

ringProgressEl.style.strokeDasharray = `${ringCircumference}`;

const state = {
	mode: "work",
	remainingSeconds: WORK_SECONDS,
	isRunning: false,
	intervalId: null,
};

function formatTime(totalSeconds) {
	const minutes = String(Math.floor(totalSeconds / 60)).padStart(2, "0");
	const seconds = String(totalSeconds % 60).padStart(2, "0");
	return `${minutes}:${seconds}`;
}

function formatFocusMinutes(minutes) {
	const hours = Math.floor(minutes / 60);
	const rest = minutes % 60;

	if (hours === 0) {
		return `${rest}分`;
	}

	if (rest === 0) {
		return `${hours}時間`;
	}

	return `${hours}時間${rest}分`;
}

function getTotalSecondsForMode(mode) {
	return mode === "work" ? WORK_SECONDS : BREAK_SECONDS;
}

function updateProgressRing() {
	const total = getTotalSecondsForMode(state.mode);
	const progress = (total - state.remainingSeconds) / total;
	const dashOffset = ringCircumference * (1 - progress);
	ringProgressEl.style.strokeDashoffset = String(dashOffset);
}

function renderTimer() {
	timerTextEl.textContent = formatTime(state.remainingSeconds);
	modeLabelEl.textContent = state.mode === "work" ? "作業中" : "休憩中";
	startPauseBtnEl.textContent = state.isRunning ? "一時停止" : "開始";
	updateProgressRing();
}

function switchMode() {
	state.mode = state.mode === "work" ? "break" : "work";
	state.remainingSeconds = getTotalSecondsForMode(state.mode);
}

function stopTimer() {
	if (state.intervalId) {
		window.clearInterval(state.intervalId);
	}
	state.intervalId = null;
	state.isRunning = false;
}

async function postCompletedSession() {
	const response = await fetch("/api/session/complete", { method: "POST" });

	if (!response.ok) {
		throw new Error("Failed to save completed session.");
	}

	const data = await response.json();
	completedSessionsEl.textContent = String(data.completed_sessions ?? 0);
	focusTimeEl.textContent = formatFocusMinutes(data.focus_minutes ?? 0);
}

function tick() {
	state.remainingSeconds -= 1;

	if (state.remainingSeconds > 0) {
		renderTimer();
		return;
	}

	const completedMode = state.mode;
	switchMode();
	renderTimer();

	if (completedMode === "work") {
		postCompletedSession().catch((error) => {
			console.error(error);
		});
	}
}

function startPauseTimer() {
	if (state.isRunning) {
		stopTimer();
		renderTimer();
		return;
	}

	state.isRunning = true;
	state.intervalId = window.setInterval(tick, 1000);
	renderTimer();
}

function resetTimer() {
	stopTimer();
	state.mode = "work";
	state.remainingSeconds = WORK_SECONDS;
	renderTimer();
}

async function loadTodayProgress() {
	try {
		const response = await fetch("/api/progress/today");

		if (!response.ok) {
			throw new Error("Failed to load today's progress.");
		}

		const data = await response.json();
		completedSessionsEl.textContent = String(data.completed_sessions ?? 0);
		focusTimeEl.textContent = formatFocusMinutes(data.focus_minutes ?? 0);
	} catch (error) {
		console.error(error);
		completedSessionsEl.textContent = "0";
		focusTimeEl.textContent = "0分";
	}
}

startPauseBtnEl.addEventListener("click", startPauseTimer);
resetBtnEl.addEventListener("click", resetTimer);

renderTimer();
loadTodayProgress();
