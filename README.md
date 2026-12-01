# CloudSentinel

**AWS Cloud Security Monitoring & Threat Detection Platform**

CloudSentinel is an educational and portfolio cloud-security monitoring platform designed to collect AWS CloudTrail management events, normalize them into a consistent schema, apply transparent heuristic detection rules, score and persist security incidents in PostgreSQL, notify administrators via Telegram, and display findings in a Next.js dashboard.

> **Disclaimer:** CloudSentinel is a learning project, not a replacement for AWS GuardDuty, a commercial SIEM, or a production security operations center. Its rules are heuristic detections that can produce false positives or miss threats. Use only with AWS accounts and environments you own or are explicitly authorized to monitor.

---

## Architecture

```text
AWS Account
  |
  +-- AWS CloudTrail
        |
        v
    Amazon EventBridge
        |
        v
    Amazon SQS (+ DLQ)
        |
        v
    Python SQS Worker
        |
        +--> Event validation and normalization
        +--> Detection rules and correlation
        +--> Risk scoring & deduplication
        +--> PostgreSQL (events, incidents, alert deliveries)
        +--> Telegram alert service

Next.js Dashboard <----> FastAPI <----> PostgreSQL
```

---

## Milestone Status

- [x] **Milestone 1 — Foundation**: Repository structure, FastAPI app, PostgreSQL Docker Compose, SQLAlchemy models, Alembic initial migration, `/health` endpoint, `.env.example`, `.gitignore`, and Pytest foundation tests.
- [ ] **Milestone 2 — Event Pipeline**: CloudTrail fixtures, event normalization, SQS worker, idempotent persistence, retry/DLQ handling, and EventBridge/SQS Terraform definitions.
- [ ] **Milestone 3 — Detection Engine**: Independent detection rule modules, correlation windows, incident deduplication, deterministic risk scoring, and unit/integration tests.
- [ ] **Milestone 4 — Notifications & API**: Telegram alert delivery tracking, events/incidents/dashboard REST APIs, and dev-only fixture injection.
- [ ] **Milestone 5 — Dashboard**: Next.js + TypeScript + Tailwind + Recharts dashboard connected to FastAPI.
- [ ] **Milestone 6 — AWS Deployment & Hardening**: Full Terraform stack, CI workflow, security review, and end-to-end demo guide.

---

## Dependency & Version Decisions

All backend dependencies are pinned in `backend/requirements.txt`:

- **Python 3.10+ / FastAPI `0.104.1` + Pydantic `2.5.0` + `pydantic-settings 2.1.0`**: Stable FastAPI + Pydantic v2 stack for typed request/response validation and environment configuration.
- **SQLAlchemy `2.0.35` + Alembic `1.17.1`**: Modern 2.0 typed ORM (`Mapped` / `mapped_column`) with deterministic schema migrations.
- **`psycopg2-binary 2.9.11`**: Mature, widely supported synchronous PostgreSQL driver for SQLAlchemy 2.0 (`postgresql+psycopg2://`). Chosen over `psycopg` v3 for consistent compatibility across local macOS Python 3.10 and `python:3.10-slim` Docker images.
- **`structlog 23.2.0`**: Structured JSON/console logging with safe field filtering so secrets are never logged.
- **`boto3 1.40.66`, `httpx 0.25.2`, `pytest 7.4.3`**: Pinned AWS SDK, HTTP client (for FastAPI `TestClient` and future Telegram webhook/API calls), and test runner.

---

## Local Setup & Verification (Milestone 1)

### 1. Configure environment

```bash
cp .env.example .env
```

Do not commit `.env`. All values in `.env.example` are placeholders; no AWS credentials are required for local development.

### 2. Start PostgreSQL with Docker Compose

```bash
docker-compose up -d db
```

Wait until the `cloudsentinel-db` container reports `healthy`:

```bash
docker-compose ps
```

### 3. Run database migrations

From the `backend/` directory (using Python 3.10 with dependencies installed):

```bash
cd backend
alembic upgrade head
```

### 4. Start the FastAPI server

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

Or run both PostgreSQL and the backend container together:

```bash
docker-compose up --build -d
```

### 5. Verify the `/health` endpoint

```bash
curl -s http://localhost:8000/health
```

Expected response when PostgreSQL is reachable:

```json
{
  "status": "ok",
  "service": "cloudsentinel-api",
  "environment": "development",
  "version": "0.1.0",
  "database": "ok"
}
```

### 6. Run Pytest

```bash
cd backend
pytest -v
```
