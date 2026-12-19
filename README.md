# NexusGuard

<p align="center"><img src="docs/screenshot.jpg" alt="NexusGuard sign-in page" /></p>

Web security testing platform: run a scan against an authorised target, review findings, risk score, alerts and AI-assisted insights.

> **Authorised use only.** Scan only websites and systems that you own or have explicit written permission to test.

## Features

- JWT authentication (register, login, password reset) with Argon2 password hashes
- Role-based access for users and administrators
- Port, header and common-path scanning with vulnerability findings
- Risk scoring and per-severity counts for every scan (`services/ai_analyzer.py`)
- Alerts with severity levels
- AI-assisted insight: Google Gemini when `GOOGLE_API_KEY` is set, otherwise a local analyzer
- Real-time updates over WebSockets
- Dashboards, audit logs and security logs, user management, settings
- Swagger (`/docs`) and ReDoc (`/redoc`)
- Docker Compose stack with PostgreSQL 16 and an nginx-served frontend

## Tech stack

| Layer | Tools |
|---|---|
| Frontend | React 19, TypeScript, Vite, Tailwind CSS, shadcn/ui, Zustand, Recharts |
| Backend | Python 3.12+, FastAPI, SQLAlchemy 2 (async), Alembic, Pydantic |
| Data | PostgreSQL 16 (asyncpg) |
| Delivery | Docker, Docker Compose, nginx |

## Project layout

- `client/src/` - React + TypeScript frontend (pages, components, store, lib)
- `server/api/` - FastAPI routers: auth, scans, alerts, dashboard, users, admin, settings
- `server/services/` - scanner, vuln_scanner, ai_analyzer, google_ai, log_service
- `server/migrations/` - Alembic migrations
- `server/tests/` - unittest suite
- `server/auth.py` - JWT, password hashing, current-user dependency
- `server/main.py` - FastAPI app, CORS, routers, AI insights, cleanup task
- `docker-compose.yml`, `.github/workflows/ci.yml`

## Run with Docker Compose

```bash
git clone https://github.com/yemizerfe/NexusGuard.git
cd NexusGuard
# create server/.env and set SECRET_KEY (GOOGLE_API_KEY is optional)
docker compose up --build
```

Frontend: http://localhost:8080. API: http://localhost:8000 (docs at /docs).

## Run locally without Docker

Requirements: Python 3.12+, Node.js 20+, PostgreSQL 16+ (or adapt `DATABASE_URL`).

```bash
cd server
# create .env and set SECRET_KEY and DATABASE_URL
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

```bash
cd client
npm ci
VITE_API_URL=http://localhost:8000 npm run dev    # http://localhost:5173
```

## Configuration

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Signs JWT access tokens |
| `DATABASE_URL` | SQLAlchemy async URL; Compose sets the bundled PostgreSQL service |
| `FRONTEND_URL` | Origin used to build password-reset links |
| `FRONTEND_ORIGINS` | Optional comma-separated extra browser origins for CORS |
| `GOOGLE_API_KEY` | Optional Gemini key; without it the local analyzer builds insights |

Frontend: `VITE_API_URL` (default `http://localhost:8000`).

## API overview

`/api/auth`, `/api/scans`, `/api/alerts`, `/api/dashboard`, `/api/users`, `/api/admin`, `/api/settings`, `/api/ai/insights`, `/health`.

## Tests and checks

```bash
cd server
python -m unittest discover -s tests -t . -v     # unit tests for the risk analyzer
```

CI (`.github/workflows/ci.yml`) installs the server requirements, runs the unit tests and builds the frontend on each push and pull request.

## License

MIT
