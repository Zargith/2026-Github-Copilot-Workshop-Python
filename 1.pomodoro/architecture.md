# Pomodoro Timer Web Application Architecture

## Overview
A modern Pomodoro timer web application built with Flask (Python), HTML, CSS, and JavaScript. The app features a visually appealing UI, real-time timer, and daily progress tracking, as shown in the provided UI mock.

---

## Directory Structure
```
1.pomodoro/
├── app.py                  # Flask application (entry point)
├── requirements.txt        # Python dependencies
├── static/
│   ├── css/
│   │   └── style.css       # Styles (gradient background, card, circular progress)
│   └── js/
│       └── timer.js        # Timer logic (countdown, arc animation)
└── templates/
    └── index.html          # Main UI (Jinja2 template)
```

---

## Features
- Start, pause, and reset Pomodoro timer (25 min work, 5 min break)
- Animated circular progress bar
- Responsive, modern UI (gradient background, card layout)
- Display of current session status (work/break)
- Daily progress: completed sessions and total focus time
- Persistent progress storage (JSON or SQLite)
- REST API endpoints for session completion and progress retrieval

---

## Component Responsibilities

### Flask Backend (`app.py`)
- Serves the main page (`/`)
- API endpoints:
  - `POST /api/session/complete` — Record a completed session
  - `GET /api/progress/today` — Get today's completed count & focus time
- Data persistence (JSON or SQLite)
- Service layer for data access (enables easy unit testing)

### Frontend (`index.html`, `timer.js`, `style.css`)
- Timer logic and state management in JavaScript
- SVG-based circular progress bar animation
- Calls backend API to update and fetch progress
- Styled with CSS for a modern, accessible look

---

## Data Flow
```
[Browser]
  timer.js  (controls timer & updates UI)
      │  on session complete
      ▼
  fetch  POST /api/session/complete
      │
[Flask app.py]
      │  persist data
      ▼
  sessions.json or SQLite
      │
  GET /api/progress/today
      │
      ▼
  Display: completed count & total focus time
```

---

## Testability & Maintainability
- Timer logic separated from UI for unit testing
- Service layer for data access (mockable in tests)
- Dependency injection for storage/database
- Unit tests for timer logic, API endpoints, and data aggregation

---

## Technology Choices
| Concern           | Choice                        | Reason                                             |
|-------------------|------------------------------|----------------------------------------------------|
| Timer accuracy    | Frontend (`setInterval`)     | No server round-trip, stays in sync with UI         |
| Progress storage  | Flask API + JSON/SQLite      | Data survives reloads, easy to test                |
| Circular progress | SVG `<circle>` + CSS/JS      | Smooth animation, pure CSS/JS                      |
| Styling           | Pure CSS                     | No dependencies, fits the simple mock design        |

---

## UI Reference
![UI Mock](./pomodoro_ui_mock.png)

---

This architecture ensures a clean separation of concerns, testability, and a user-friendly experience.