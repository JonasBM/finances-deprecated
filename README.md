# Financial Management System

A Django application for managing personal finances, tracking expenses, and forecasting future financial status.

## Features

- Account management (checking, savings, credit cards)
- Transaction tracking and categorization
- Recurring transactions (salary, bills)
- Budget planning and monitoring
- Financial forecasting
- Reports and analytics

## Technology Stack

- Python 3.12
- Django 5
- PostgreSQL
- Docker & Docker Compose
- NGINX
- Poetry (dependency management)
- Black, Flake8, isort (code quality)
- GitHub Actions (CI/CD)
- Codecov (code coverage tracking)

## Setup and Installation

### Prerequisites

- Docker and Docker Compose installed
- Git
- Poetry (optional, for local development)

### Installation Steps

1. Clone the repository:
   ```
   git clone <repository-url>
   cd finances
   ```

2. Create environment file:
   ```
   cp env.example .env
   ```
   Edit the `.env` file and update the settings as needed.

3. Build and start the containers:
   ```
   docker-compose up -d --build
   ```

4. Apply migrations:
   ```
   docker-compose exec web python manage.py migrate
   ```

5. Create a superuser:
   ```
   docker-compose exec web python manage.py createsuperuser
   ```

6. Access the application at `http://localhost`

## Development

### Local Development with Poetry

If you prefer to develop locally instead of using Docker:

1. Install Poetry:
   ```
   curl -sSL https://install.python-poetry.org | python3 -
   ```

2. Install dependencies:
   ```
   poetry install --no-root
   ```

3. Activate the virtual environment:
   ```
   poetry shell
   ```

4. Run the development server:
   ```
   cd src
   python manage.py runserver
   ```

### Code Quality Tools

This project uses several tools to maintain code quality:

- **Black**: Code formatter
  ```
  poetry run black src
  ```

- **isort**: Import sorter
  ```
  poetry run isort src
  ```

- **Flake8**: Linter
  ```
  poetry run flake8 src
  ```

All tools are configured to use a line length of 120 characters.

You can run all linting tools at once with:
```
./scripts/lint.sh
```

Or with Make:
```
make format  # Format code
make lint    # Check for linting issues
```

### Code Coverage

This project uses pytest-cov to generate code coverage reports and Codecov to track coverage over time.

To run tests with coverage reporting:
```
make coverage
```

To generate an HTML coverage report:
```
make coverage-html
```

### Continuous Integration

This project uses GitHub Actions for continuous integration and deployment:

- **CI Pipeline**: Runs on every push to main/master and pull requests
  - Linting (isort, black, flake8)
  - Unit tests with pytest
  - Code coverage reporting to Codecov
  - Docker build verification

- **CD Pipeline**: Runs when tags are pushed (format: v*)
  - Builds and pushes Docker image to DockerHub
  - Deploys to production server (configured separately)

To use the CI/CD pipeline, set up the following secrets in your GitHub repository:
- `DOCKERHUB_USERNAME`: Your Docker Hub username
- `DOCKERHUB_TOKEN`: An access token for Docker Hub

For code coverage tracking, you'll need to:
1. Create an account on [Codecov](https://codecov.io/)
2. Connect your GitHub repository
3. Add the `CODECOV_TOKEN` secret to your GitHub repository (optional for public repos)

### Running Tests

```
docker-compose exec web python manage.py test
```

Or with Poetry:

```
poetry run pytest
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a new Pull Request

## PR Review Tools

This project includes a set of tools to assist in PR reviews, specifically for Django code:

### Setup

The scripts are located in the `scripts` directory and should already be executable. If not:
```
chmod +x scripts/*.sh
```

### Available Scripts

1. **review_pr.sh**: Checks out a PR and prepares for review
   ```
   ./scripts/review_pr.sh <PR_NUMBER>             # Checkout PR and analyze
   ./scripts/review_pr.sh <PR_NUMBER> -c          # Add review comments
   ./scripts/review_pr.sh <PR_NUMBER> -c -a       # Approve PR with comments
   ./scripts/review_pr.sh <PR_NUMBER> -c -r       # Request changes with comments
   ```

2. **add_file_comment.sh**: Add a comment to a specific file and line directly to GitHub
   ```
   ./scripts/add_file_comment.sh <PR_NUMBER> <FILE_PATH> <LINE_NUMBER> "Your comment"
   ```

3. **add_review_comment.sh**: Add a general review comment to a PR
   ```
   ./scripts/add_review_comment.sh <PR_NUMBER> "Your review comment"
   ```

4. **cursor_review.sh**: Create a dedicated Cursor workspace with Django rules automatically applied
   ```
   ./scripts/cursor_review.sh <PR_NUMBER>
   ```

### Cursor Rules

The project includes two Cursor rules for Django development:

- **django-project.mdc**: General Django development guidelines
- **django-code-review.mdc**: PR review specific guidance

These rules are automatically applied when using the `cursor_review.sh` script.

## License

This project is licensed under the MIT License - see the LICENSE file for details.
