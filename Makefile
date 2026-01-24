.PHONY: build run stop logs restart clean shell

# Docker image name
IMAGE_NAME = smart-monitor-and-reminder
CONTAINER_NAME = smart-monitor-and-reminder

# Build the Docker image
build:
	docker compose build

# Run the container
run:
	docker compose up -d

# Build and run
up: build run
	@echo "✅ Smart Broadcast is running!"
	@echo "📋 View logs: make logs"

# Stop the container
stop:
	docker compose down

# View logs (follow mode)
logs:
	docker logs -f $(CONTAINER_NAME)

# Restart the container
restart:
	docker compose restart

# Remove container and image
clean:
	docker compose down --rmi local -v
	@echo "🧹 Cleaned up!"

# Enter container shell
shell:
	docker exec -it $(CONTAINER_NAME) /bin/bash

# Show container status
status:
	@docker ps -a --filter name=$(CONTAINER_NAME) --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

# Rebuild and restart
rebuild: stop build run
	@echo "🔄 Rebuilt and restarted!"

# Quick test run (foreground)
test:
	docker compose up --build

# Help
help:
	@echo "📋 Available commands:"
	@echo "  make build    - Build Docker image"
	@echo "  make run      - Start container"
	@echo "  make up       - Build and run"
	@echo "  make stop     - Stop container"
	@echo "  make logs     - View logs (follow)"
	@echo "  make restart  - Restart container"
	@echo "  make rebuild  - Stop, rebuild, and run"
	@echo "  make clean    - Remove container and image"
	@echo "  make shell    - Enter container shell"
	@echo "  make status   - Show container status"
	@echo "  make test     - Run in foreground (for testing)"
	@echo "  make help     - Show this help"
