.PHONY: up all app db down

app:
	docker compose build rendru-back
	docker compose up -d rendru-back

db:
	docker compose up rendru-postgres

down:
	docker compose down --rmi all --remove-orphans

migrate-rev:
	docker compose run --rm rendru-back alembic revision --autogenerate -m "$(m)"

migrate:
	docker compose run --rm rendru-back alembic upgrade head

all:
	docker compose down --remove-orphans
	docker compose up -d --build
	migrate
