#!/bin/bash
set -e

# Change to the project root directory
cd "$(dirname "$0")/.."

echo "Running isort..."
poetry run isort src

echo "Running black..."
poetry run black src

echo "Running flake8..."
poetry run flake8 src

echo "All linting checks completed successfully!" 