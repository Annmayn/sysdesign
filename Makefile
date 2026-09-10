COMPOSE ?= docker-compose
BACKEND ?= backend

.PHONY: help start start-build stop restart-backend migrate migration logs

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-18s %s\n", $$1, $$2}'

start: ## Start all servers, then tail backend logs
	$(COMPOSE) up -d
	$(MAKE) logs

start-build: ## Rebuild images, start servers, then tail backend logs
	$(COMPOSE) up -d --build
	$(MAKE) logs

stop: ## Stop all servers
	$(COMPOSE) down

restart-backend: ## Restart the backend service
	$(COMPOSE) restart $(BACKEND)

migrate: ## Apply migrations (alembic upgrade head)
	$(COMPOSE) exec $(BACKEND) alembic upgrade head

migration: ## Create a new migration: make migration m="message"
	@test -n "$(m)" || (echo 'Usage: make migration m="your message"' && exit 1)
	$(COMPOSE) exec $(BACKEND) alembic revision --autogenerate -m "$(m)"

logs: ## Tail backend logs
	$(COMPOSE) logs -f $(BACKEND)
