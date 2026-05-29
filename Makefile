.PHONY: help dev dev-build stop test test-unit test-integration lint format migrate init-db clean

# Default target
help:
	@echo "PCB Cooling Simulation System - Available Commands"
	@echo "=================================================="
	@echo "  make dev              - Start all services in development mode"
	@echo "  make dev-build        - Build and start all services"
	@echo "  make stop             - Stop all services"
	@echo "  make test             - Run all tests"
	@echo "  make test-unit        - Run unit tests only"
	@echo "  make test-integration - Run integration tests"
	@echo "  make lint             - Run linters on all Python code"
	@echo "  make format           - Format all Python code"
	@echo "  make migrate          - Run database migrations"
	@echo "  make init-db          - Initialize database with seed data"
	@echo "  make clean            - Remove all containers and volumes"
	@echo "  make install          - Install Python dependencies"
	@echo "  make docs             - Generate API documentation"

# Development commands
dev:
	docker-compose up -d postgres redis
	@echo "Waiting for database to be ready..."
	@sleep 5
	cd services/model-management && uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload &
	cd services/nl-service && uvicorn app.main:app --host 0.0.0.0 --port 8002 --reload &
	cd services/simulation-engine/realtime && uvicorn app.main:app --host 0.0.0.0 --port 8003 --reload &
	cd services/optimization && uvicorn app.main:app --host 0.0.0.0 --port 8004 --reload &
	cd services/data-flow && uvicorn app.main:app --host 0.0.0.0 --port 8005 --reload &
	@echo "Services started:"
	@echo "  Model Management: http://localhost:8001/docs"
	@echo "  NL Service:       http://localhost:8002/docs"
	@echo "  Simulation:       http://localhost:8003/docs"
	@echo "  Optimization:     http://localhost:8004/docs"
	@echo "  Data Flow:        http://localhost:8005/docs"

dev-build:
	docker-compose up --build -d

stop:
	docker-compose down
	@pkill -f "uvicorn app.main:app" || true

# Testing commands
test: test-unit test-integration

test-unit:
	cd shared && python -m pytest ../tests/unit -v --tb=short

test-integration:
	docker-compose up -d postgres redis
	@sleep 3
	cd shared && python -m pytest ../tests/integration -v --tb=short

# Code quality
lint:
	cd shared && flake8 . --max-line-length=120 --extend-ignore=E203,W503
	cd services && find . -name "*.py" -exec flake8 {} --max-line-length=120 --extend-ignore=E203,W503 \;

format:
	cd shared && black . --line-length=120
	cd services && find . -name "*.py" -exec black {} --line-length=120 \;

# Database commands
migrate:
	cd shared && alembic upgrade head

init-db:
	cd shared && python scripts/init_database.py

# Cleanup
clean:
	docker-compose down -v --remove-orphans
	docker system prune -f

# Dependencies
install:
	pip install -r requirements.txt
	cd frontend && npm install

# Documentation
docs:
	cd services/model-management && python -c "from app.main import app; import json; print(json.dumps(app.openapi()))" > ../../docs/api/model-management.openapi.json
	cd services/nl-service && python -c "from app.main import app; import json; print(json.dumps(app.openapi()))" > ../../docs/api/nl-service.openapi.json
