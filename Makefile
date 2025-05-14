.PHONY: install format lint test coverage coverage-html run clean docker-build docker-up docker-down

# Development with Poetry
install:
	poetry install

format:
	poetry run isort src
	poetry run black src

lint:
	poetry run flake8 src

test:
	poetry run pytest

coverage:
	poetry run pytest --cov=src --cov-report=xml --cov-report=term

coverage-html:
	poetry run pytest --cov=src --cov-report=html
	@echo "HTML coverage report generated in htmlcov/ directory"

run:
	cd src && poetry run python manage.py runserver

migrate:
	cd src && poetry run python manage.py migrate

makemigrations:
	cd src && poetry run python manage.py makemigrations

shell:
	cd src && poetry run python manage.py shell

# Docker commands
docker-build:
	docker-compose build

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

docker-migrate:
	docker-compose exec web python manage.py migrate

docker-shell:
	docker-compose exec web python manage.py shell

# Clean up
clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".coverage" -exec rm -rf {} +
	find . -type d -name "htmlcov" -exec rm -rf {} +
	find . -type f -name "coverage.xml" -delete 