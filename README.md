# AI Document Parser

[![CI](https://github.com/guptaom31619-prog/AI-Document-Parser/actions/workflows/ci.yml/badge.svg)](https://github.com/guptaom31619-prog/AI-Document-Parser/actions/workflows/ci.yml)
[![Python 3.11](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19-61DAFB.svg)](https://react.dev/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> Demo project — upload a **PDF**, **TXT**, or **EML** file and get structured AI analysis (summary, type, key points, entities) powered by GPT-4o-mini.

---

## What this demo shows

- Full-stack AI document pipeline (FastAPI + React)
- Text extraction for PDF / TXT / EML
- OpenAI GPT-4o-mini structured JSON analysis
- Redis caching by content hash (identical docs skip the LLM)
- Optional Langfuse tracing for LLM observability
- Docker Compose one-command stack
- GitHub Actions CI (lint · test · build)

---

## Stack

| Layer | Tech |
|---|---|
| Backend | FastAPI · Python 3.11 · Poetry |
| LLM | OpenAI GPT-4o-mini |
| Cache | Redis 7 |
| Observability | Loguru · Langfuse (optional) |
| Frontend | React 19 · TypeScript · Vite |
| Containers | Docker · Docker Compose |
| CI | GitHub Actions |

---

## Project structure

```
.
├── .github/workflows/ci.yml   # Lint, test, Docker build on every push
├── app/
│   ├── api/v1/                # HTTP routes (upload, health)
│   ├── core/                  # Config, Redis, logging, Langfuse
│   ├── schemas/               # Pydantic models
│   └── services/              # Extraction + LLM logic
├── frontend/                  # React UI
├── tests/                     # Pytest suite
├── main.py                    # FastAPI entrypoint
├── Dockerfile                 # Backend image
├── docker-compose.yml         # api + frontend + redis
├── Makefile                   # Dev shortcuts
└── pyproject.toml
```

---

## Quick start

### Prerequisites

- Python 3.11+
- Node 20+
- [Poetry](https://python-poetry.org/docs/#installation)
- Redis (`brew install redis` on macOS, or use Docker)
- Docker (optional, for the full stack)

### 1. Clone & configure

```bash
git clone https://github.com/guptaom31619-prog/AI-Document-Parser.git
cd AI-Document-Parser

cp .env.example .env
# Set OPENAI_API_KEY in .env

cp frontend/.env.example frontend/.env
```

### 2. Install & run locally

```bash
make install
make dev
```

| Service | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| Swagger docs | http://localhost:8000/docs |

### 3. Or run with Docker

```bash
make docker-up
```

| Service | URL |
|---|---|
| Frontend | http://localhost |
| Backend API | http://localhost:8000 |

```bash
make docker-down
```

---

## Environment variables

### Backend (`.env`)

| Variable | Required | Default | Description |
|---|---|---|---|
| `OPENAI_API_KEY` | yes | — | OpenAI API key |
| `REDIS_URL` | no | `redis://localhost:6379` | Use `redis://redis:6379` in Docker |
| `ALLOWED_ORIGINS` | no | `["http://localhost:5173"]` | CORS origins (JSON array) |
| `LANGFUSE_PUBLIC_KEY` | no | `""` | Optional Langfuse key |
| `LANGFUSE_SECRET_KEY` | no | `""` | Optional Langfuse secret |
| `DEBUG` | no | `false` | Hot-reload for local dev |
| `PORT` | no | `8000` | API port |

### Frontend (`frontend/.env`)

| Variable | Required | Default | Description |
|---|---|---|---|
| `VITE_API_URL` | no | `""` | Backend base URL; empty = same origin / nginx proxy |

Never commit `.env` files — only `.env.example` is tracked.

---

## API

### `GET /api/v1/health`

```json
{ "status": "ok", "service": "AI Document Parser", "version": "0.1.0" }
```

### `POST /api/v1/documents/upload`

**Form field:** `file` (`.pdf`, `.txt`, or `.eml`)

```json
{
  "filename": "report.pdf",
  "text_length": 3421,
  "cached": false,
  "llm_analysis": {
    "summary": "...",
    "document_type": "report",
    "key_points": ["..."],
    "important_entities": ["..."]
  }
}
```

| Code | Meaning |
|---|---|
| `415` | Unsupported file type |
| `422` | Unreadable / corrupt file |
| `502` | LLM failure |

Interactive docs: `/docs` · `/redoc`

---

## Makefile

```bash
make install        # poetry + npm install
make dev            # Redis + backend + frontend
make lint           # ruff check
make format         # ruff format
make test           # pytest
make docker-up      # full stack
make docker-down    # stop stack
```

---

## CI

On every push and pull request, GitHub Actions runs:

| Job | Checks |
|---|---|
| **Backend** | Ruff lint · format · pytest |
| **Frontend** | ESLint · TypeScript · Vite build |
| **Docker** | Backend + frontend image builds |

---

## License

MIT — see [LICENSE](LICENSE).
