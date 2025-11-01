Fleev: Autonomous Goal-Driven Agent Platform (MVP)

Overview

This repo scaffolds a full-stack MVP for an Agent-as-a-Service (AaaS) platform where an autonomous agent plans from goals, executes tools directly against an operational database, creates new tools as needed, and learns over time. It includes:

- Backend: FastAPI (Python 3.10+), SQLAlchemy, Pydantic
- Databases: Postgres with `operational` and `tools` schemas
- Agent Brain: NVIDIA Integrate LLM (e.g., `openai/gpt-oss-120b`) via OpenAI Python SDK with `base_url`
- Tool Runner: Python tools with typed inputs/outputs, versioning, usage logging
- HITL: Approvals, audit trail, and activity feed endpoints
- Frontend: React + Vite + Chakra UI (Goals, Activity, Tools, Approvals)
- Docker Compose for local dev

Quick Start

1) Copy env template and set values

```
cp .env.example .env
# Fill in NVIDIA_API_KEY and others
```

2) Start services

```
docker compose up --build
```

3) Initialize DB and seed demo tools/data

```
docker compose exec backend python -m app.init_db
docker compose exec backend python -m app.seed_demo
```

4) Try a demo goal

```
docker compose exec backend python -m app.cli create-goal "Optimize inventory for bookstore"
```

5) Open the dashboard

```
http://localhost:5173
```

Services

- Backend API: http://localhost:8000
- Frontend UI (Vite dev): http://localhost:5173
- Postgres: localhost:5432 (user/pass: `fleev` / `fleev`)

Key Backend Endpoints

- `POST /goals` – Create a new goal
- `GET /goals` – List goals
- `POST /goals/{id}/plan` – Generate/refresh plan via LLM
- `POST /goals/{id}/run` – Execute planned steps (tool chain)
- `GET /activity` – Real-time activity feed (polling)
- `GET /tools` – List tool registry
- `POST /approvals/{id}/approve` – Approve a pending action

Environment Variables

- `DATABASE_URL` – e.g., `postgresql+psycopg://fleev:fleev@db:5432/fleev`
- `NVIDIA_API_KEY` – API key for NVIDIA Integrate
- `NVIDIA_BASE_URL` – default `https://integrate.api.nvidia.com/v1`
- `LLM_MODEL` – default `openai/gpt-oss-120b`
- `REORDER_APPROVAL_THRESHOLD` – e.g., `1000` (USD)

Development Notes

- The agent currently creates plans using an LLM with a strict JSON output format.
- Tools are normal Python callables and are registered in the Tools DB with input/output schemas.
- The tool runner executes tools in a separate process with a timeout for basic isolation.
- Approvals are required for high-risk operations (e.g., large purchase orders) and are enforced by the runner.

Next Steps (Roadmap)

- Add Alembic migrations
- Expand observability (SSE/WebSocket) for the activity feed
- Harden sandboxing (e.g., containers/secure exec)
- Add user auth and multi-tenant boundaries
- Expand UI with dependency graphs and replay

