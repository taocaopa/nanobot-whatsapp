.PHONY: help install dev install install test format lint clean docker-build docker-run

help:
	@echo "NanoBot WhatsApp - Available commands:"
	@echo "  make install     - Install the package"
	@echo "  make dev         - Install with dev dependencies"
	@echo "  make test        - Run tests"
	@echo "  make format      - Format code with black"
	@echo "  make lint        - Lint code with ruff"
	@echo "  make clean       - Clean build artifacts"
	@echo "  make docker-build - Build Docker image"
	@echo "  make docker-run  - Run Docker container"
	@echo "  make onboard     - Initialize nanobot config"
	@echo "  make gateway     - Start nanobot gateway"

install:
	pip install -e .

dev:
	pip install -e ".[dev]"

test:
	pytest tests/ -v

format:
	black nanobot_whatsapp/ tests/

lint:
	ruff check nanobot_whatsapp/ tests/

clean:
	rm -rf build/ dist/ *.egg-info/ .pytest_cache/ .coverage htmlcov/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete

docker-build:
	docker build -t nanobot-whatsapp:latest .

docker-run:
	docker run -v ~/.nanobot:/root/.nanobot -p 18790:18790 nanobot-whatsapp:latest gateway

onboard:
	nanobot onboard

gateway:
	nanobot gateway

whatsapp-login:
	nanobot channels login

status:
	nanobot status
