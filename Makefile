# OrderDesk AI: shortcuts for everyday commands
# Run "make help" to see them all.

.PHONY: help up down restart ps logs logs-odoo psql reset check-env

help:            ## Show available commands
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-12s %s\n", $$1, $$2}'

check-env:
	@test -f .env || (echo "Missing .env  ->  run: cp .env.example .env" && exit 1)

up: check-env    ## Start all services in the background
	docker compose up -d
	@echo ""
	@echo "  Odoo     -> http://localhost:8069"
	@echo "  Mailpit  -> http://localhost:8025"
	@echo "  Postgres -> localhost:5432   Redis -> localhost:6379"

down:            ## Stop all services (data is kept)
	docker compose down

restart:         ## Restart all services
	docker compose restart

ps:              ## Show service status and health
	docker compose ps

logs:            ## Follow logs of all services
	docker compose logs -f

logs-odoo:       ## Follow Odoo logs only
	docker compose logs -f odoo

psql: check-env  ## Open a SQL shell on the app database
	docker compose exec app-db sh -c 'psql -U "$$POSTGRES_USER" -d "$$POSTGRES_DB"'

reset:           ## DANGER: stop everything and delete all data
	docker compose down -v
