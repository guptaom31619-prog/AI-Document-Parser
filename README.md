# AI Document Processor

A production-ready AI microservice that accepts **PDF, TXT, and EML** files, extracts their text, and returns structured analysis powered by **GPT-4o-mini** — with Redis caching, Langfuse LLM observability, and a React frontend.

![CI](https://github.com/YOUR_USERNAME/YOUR_REPO/actions/workflows/ci.yml/badge.svg)

---

## Stack

| Layer | Technology |
|---|---|
| Backend | FastAPI · Python 3.11 · Gunicorn + UvicornWorker |
| LLM | OpenAI GPT-4o-mini |
| Caching | Redis 7 (AOF persistence, 1-hour TTL) |
| Observability | Loguru (structured logs) · Langfuse (LLM cost + trace) |
| Frontend | React 19 · TypeScript · Vite 7 |
| Containers | Docker · Docker Compose |
| CI/CD | GitHub Actions |
| Dependency mgmt | Poetry (backend) · npm (frontend) |

---

## Features

- Upload **PDF**, **TXT**, or **EML** files via REST API or browser UI
- Extracts text using `pypdf` (PDF), stdlib `email` (EML), UTF-8 decode (TXT)
- Sends extracted text to GPT-4o-mini and returns:
  - Summary
  - Document type
  - Key points
  - Important entities
- **Redis cache** keyed by SHA-256 hash of content — identical documents skip the LLM entirely
- **Langfuse tracing** — every LLM call records prompt, response, token usage, and cost
- **Structured JSON logs** on every request via Loguru
- **GitHub Actions CI** — lint, type-check, test, and Docker build on every push

---

## Project Structure

```
.
├── .github/
│   └── workflows/
│       └── ci.yml              # CI: lint + test + build on every push
├── app/
│   ├── api/v1/
│   │   ├── documents.py        # POST /api/v1/documents/upload
│   │   ├── health.py           # GET  /api/v1/health
│   │   └── router.py
│   ├── core/
│   │   ├── config.py           # Pydantic settings — reads from .env
│   │   ├── langfuse_client.py  # Langfuse singleton
│   │   ├── logger.py           # Loguru structured sink
│   │   └── redis_client.py     # Async Redis get/set wrapper (1-hour TTL)
│   ├── schemas/
│   │   └── document.py         # Pydantic response models
│   └── services/
│       ├── document_service.py # Text extraction + cache logic
│       └── llm_service.py      # OpenAI call + Langfuse generation
├── frontend/
│   ├── src/
│   │   ├── api/documentApi.ts  # fetch wrapper (uses VITE_API_URL)
│   │   ├── components/
│   │   │   ├── FileUpload.tsx
│   │   │   ├── Loader.tsx
│   │   │   └── ResultCard.tsx
│   │   └── types/document.ts   # TypeScript interfaces
│   ├── Dockerfile              # Node build → Nginx production image
│   ├── nginx.conf              # SPA fallback + /api reverse proxy
│   └── .env.example
├── tests/
│   ├── conftest.py             # Shared fixtures (TestClient)
│   ├── test_health.py
│   └── test_schemas.py
├── main.py                     # FastAPI app factory + lifespan
├── Dockerfile                  # Multi-stage Python → Gunicorn
├── docker-compose.yml          # Full stack: api + frontend + redis
├── Makefile                    # Developer shortcuts
├── pyproject.toml              # Poetry dependencies + tool config
└── .env.example                # All env vars documented (no secrets)
```

---

## Quick Start

### Prerequisites

- Python 3.11+
- Node 20+
- Poetry — `curl -sSL https://install.python-poetry.org | python3 -`
- Redis — `brew install redis` (macOS) or use Docker
- Docker + Docker Compose (for containerised run)

### 1. Clone & configure

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd YOUR_REPO

# Backend env
cp .env.example .env
# Edit .env — set OPENAI_API_KEY (and optionally Langfuse keys)

# Frontend env
cp frontend/.env.example frontend/.env
# Edit frontend/.env — set VITE_API_URL if your backend is not on localhost:8000
```

### 2. Install dependencies

```bash
make install
```

### 3. Run locally (dev mode)

```bash
make dev
```

| Service | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |

### 4. Run with Docker (production-like)

```bash
make docker-up
```

| Service | URL |
|---|---|
| Frontend (nginx) | http://localhost |
| Backend API | http://localhost:8000 |

```bash
make docker-down   # stop everything
make docker-logs   # follow container logs
make docker-clean  # remove containers, images, volumes
```

---

## Environment Variables

### Backend — `.env` (copy from `.env.example`)

| Variable | Required | Default | Description |
|---|---|---|---|
| `OPENAI_API_KEY` | ✅ | — | Your OpenAI API key |
| `REDIS_URL` | ✅ | `redis://localhost:6379` | `redis://redis:6379` when using Docker |
| `ALLOWED_ORIGINS` | ✅ | `["http://localhost:5173"]` | JSON array of allowed CORS origins |
| `LANGFUSE_PUBLIC_KEY` | ⬜ | `""` | Langfuse project public key |
| `LANGFUSE_SECRET_KEY` | ⬜ | `""` | Langfuse project secret key |
| `LANGFUSE_BASE_URL` | ⬜ | `https://cloud.langfuse.com` | Langfuse host |
| `DEBUG` | ⬜ | `false` | Enable hot-reload (dev only) |
| `PORT` | ⬜ | `8000` | Uvicorn/Gunicorn listen port |

### Frontend — `frontend/.env` (copy from `frontend/.env.example`)

| Variable | Required | Default | Description |
|---|---|---|---|
| `VITE_API_URL` | ⬜ | `""` (same origin) | Backend base URL — leave empty when using nginx proxy |

> **Never commit `.env` files.** Both are listed in `.gitignore`. Only `.env.example` files are committed.

---

## API Reference

### `GET /api/v1/health`

```json
{ "status": "ok", "service": "AI Document Processor", "version": "0.1.0" }
```

### `POST /api/v1/documents/upload`

**Form field:** `file` — accepts `.pdf`, `.txt`, or `.eml`

**Success `200`:**

```json
{
  "filename": "report.pdf",
  "text_length": 3421,
  "cached": false,
  "llm_analysis": {
    "summary": "...",
    "document_type": "report",
    "key_points": ["...", "..."],
    "important_entities": ["...", "..."]
  }
}
```

`"cached": true` — Redis served the result; no OpenAI call was made.

**Error responses:**

| Code | Reason |
|---|---|
| `415` | Unsupported file type (only PDF, TXT, EML accepted) |
| `422` | Corrupt or unreadable file |
| `502` | OpenAI API failure or invalid JSON response |

Full interactive docs available at `/docs` (Swagger UI) and `/redoc`.

---

## CI/CD

GitHub Actions runs on every push and pull request:

| Job | Steps |
|---|---|
| **backend** | Ruff lint · Ruff format check · pytest |
| **frontend** | ESLint · TypeScript type-check · Vite production build |
| **docker** | Build backend image · Build frontend image |

Update the badge URL at the top of this file with your actual repository path.

---

## Makefile Commands

```bash
make install        # poetry install + npm ci
make dev            # Redis + backend + frontend in one terminal
make dev-backend    # Backend only (port 8000)
make dev-frontend   # Frontend only (port 5173)
make lint           # ruff check app/
make format         # ruff format app/
make test           # pytest tests/ -v
make docker-up      # Build + start full Docker stack (detached)
make docker-down    # Stop containers
make docker-logs    # Follow all container logs
make docker-clean   # Remove containers, images, volumes
```

---

## Security

- `.env` files are listed in `.gitignore` — **secrets are never committed**
- Only `.env.example` files (with empty/placeholder values) are committed
- Redis is **not exposed** outside the Docker network (internal only)
- Production Docker image runs as a **non-root user** (UID 1001)
- No dev dependencies are installed in the production image
- CORS is restricted to configured origins — no wildcard `*` in production
- Secret key files (`.pem`, `.key`, `credentials.json`, service account JSON) are explicitly git-ignored

---

## License

MIT
