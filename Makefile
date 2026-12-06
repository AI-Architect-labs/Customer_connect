.PHONY: backend frontend test lint

backend:
	uvicorn apps.backend.app.main:app --reload --port 8000

frontend:
	cd apps/frontend && npm run dev

test:
	pytest -q

lint:
	ruff check apps/backend tests scripts
