.PHONY: backend frontend test lint

backend:
	python -m scripts.migrate
	uvicorn apps.backend.app.main:app --reload --host 127.0.0.1 --port 8000 --no-access-log

frontend:
	cd apps/frontend && npm run dev -- --hostname 127.0.0.1

test:
	pytest -q

lint:
	ruff check apps/backend tests scripts
