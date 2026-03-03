.PHONY: help install dev dev-backend dev-frontend \
        docker-build docker-up docker-down docker-logs docker-clean \
        lint format test redis-start redis-stop

# ── Default ────────────────────────────────────────────────────────────────────
help:
	@echo ""
	@echo "  AI Document Processor — available commands"
	@echo ""
	@echo "  Local development"
	@echo "  ─────────────────────────────────────────"
	@echo "  make install          Install all dependencies (backend + frontend)"
	@echo "  make dev              Start backend + frontend together"
	@echo "  make dev-backend      Start FastAPI server only"
	@echo "  make dev-frontend     Start Vite dev server only"
	@echo "  make redis-start      Start Redis via Homebrew"
	@echo "  make redis-stop       Stop Redis"
	@echo ""
	@echo "  Docker"
	@echo "  ─────────────────────────────────────────"
	@echo "  make docker-build     Build all Docker images"
	@echo "  make docker-up        Build and start full stack"
	@echo "  make docker-down      Stop and remove containers"
	@echo "  make docker-logs      Follow all container logs"
	@echo "  make docker-clean     Remove containers, images, volumes"
	@echo ""
	@echo "  Code quality"
	@echo "  ─────────────────────────────────────────"
	@echo "  make lint             Run ruff linter"
	@echo "  make format           Run ruff formatter"
	@echo "  make test             Run pytest"
	@echo ""

# ── Local development ──────────────────────────────────────────────────────────
install:
	poetry install
	cd frontend && npm install

dev: redis-start
	@echo "Starting backend and frontend..."
	@trap 'kill 0' INT; \
	poetry run uvicorn main:app --host 0.0.0.0 --port 8000 --reload & \
	cd frontend && npm run dev & \
	wait

dev-backend: redis-start
	poetry run uvicorn main:app --host 0.0.0.0 --port 8000 --reload

dev-frontend:
	cd frontend && npm run dev

redis-start:
	@if ! redis-cli ping > /dev/null 2>&1; then \
		echo "Starting Redis..."; \
		brew services start redis; \
	else \
		echo "Redis already running."; \
	fi

redis-stop:
	brew services stop redis

# ── Docker ─────────────────────────────────────────────────────────────────────
docker-build:
	docker compose build

docker-up:
	docker compose up --build -d

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f

docker-clean:
	docker compose down --rmi all --volumes --remove-orphans

# ── Code quality ───────────────────────────────────────────────────────────────
lint:
	poetry run ruff check app/

format:
	poetry run ruff format app/

test:
	poetry run pytest
