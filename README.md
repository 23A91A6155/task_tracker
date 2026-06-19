# Project Management API

A production-quality, containerized RESTful API for managing projects and tasks, built with Python, FastAPI, PostgreSQL, and Docker.

## Architecture

This project follows a **layered/clean architecture** with clear separation of concerns:

```
src/
├── api/            # API layer — route handlers and request/response schemas
├── core/           # Core utilities — security, exceptions
├── database/       # Database layer — SQLAlchemy models, session, repositories
├── services/       # Service layer — business logic
└── main.py         # Application entry point
```

### Layers

| Layer | Responsibility |
|---|---|
| **API** | HTTP request handling, validation, response formatting |
| **Service** | Business logic, authorization checks |
| **Repository** | Database operations (CRUD) via SQLAlchemy ORM |
| **Database** | Models, engine configuration, session management |
| **Core** | JWT security, password hashing, custom exceptions |

### Design Patterns

- **Repository Pattern**: All database operations are encapsulated in repository classes (`UserRepository`, `ProjectRepository`, `TaskRepository`).
- **Dependency Injection**: FastAPI's `Depends()` is used to inject database sessions and authenticated users.
- **Service Layer**: Business logic and authorization are handled in service classes, keeping route handlers thin.

## Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL 16
- **ORM**: SQLAlchemy 2.0
- **Authentication**: JWT (python-jose) + bcrypt password hashing
- **Containerization**: Docker & Docker Compose
- **Testing**: pytest with SQLite in-memory database

## Setup

### Prerequisites

- Docker and Docker Compose installed

### Quick Start

```bash
# Clone the repository
git clone <repository-url>
cd task_tracker

# Start the application
docker-compose up --build
```

The API will be available at `http://localhost:8000`.

On first startup, the application will:
1. Create all database tables
2. Seed a test user (`test@example.com` / `password123`)
3. Create a default project for the test user

### Environment Variables

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://postgres:postgres@db:5432/task_tracker` |
| `SECRET_KEY` | JWT signing secret | `your-secret-key-change-in-production` |
| `ALGORITHM` | JWT algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiration in minutes | `30` |

Copy `.env.example` to `.env` and update values for production use.

## Docker Commands

```bash
# Start services
docker-compose up --build

# Start in background
docker-compose up --build -d

# Stop services
docker-compose down

# Stop and remove volumes
docker-compose down -v

# View logs
docker-compose logs -f app
```

## API Documentation

Interactive API docs are available at:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Authentication

#### Register

```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "mypassword"}'
```

Response (201):
```json
{"message": "User registered successfully"}
```

#### Login

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "mypassword"}'
```

Response (200):
```json
{"access_token": "<jwt_token>", "token_type": "bearer"}
```

#### Get Current User

```bash
curl http://localhost:8000/api/users/me \
  -H "Authorization: Bearer <jwt_token>"
```

Response (200):
```json
{"id": 1, "email": "user@example.com", "is_active": true}
```

### Projects

#### List Projects

```bash
curl http://localhost:8000/api/projects?skip=0&limit=10 \
  -H "Authorization: Bearer <jwt_token>"
```

#### Create Project

```bash
curl -X POST http://localhost:8000/api/projects \
  -H "Authorization: Bearer <jwt_token>" \
  -H "Content-Type: application/json" \
  -d '{"name": "My Project", "description": "Project description"}'
```

Response (201):
```json
{"id": 1, "name": "My Project", "description": "Project description", "owner_id": 1}
```

#### Get Project

```bash
curl http://localhost:8000/api/projects/1 \
  -H "Authorization: Bearer <jwt_token>"
```

#### Update Project

```bash
curl -X PUT http://localhost:8000/api/projects/1 \
  -H "Authorization: Bearer <jwt_token>" \
  -H "Content-Type: application/json" \
  -d '{"name": "Updated Name", "description": "Updated description"}'
```

#### Delete Project

```bash
curl -X DELETE http://localhost:8000/api/projects/1 \
  -H "Authorization: Bearer <jwt_token>"
```

Response: 204 No Content

### Tasks

#### List Tasks for a Project

```bash
curl http://localhost:8000/api/projects/1/tasks \
  -H "Authorization: Bearer <jwt_token>"
```

#### Create Task

```bash
curl -X POST http://localhost:8000/api/projects/1/tasks \
  -H "Authorization: Bearer <jwt_token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "My Task", "description": "Task details", "status": "TODO"}'
```

Response (201):
```json
{"id": 1, "title": "My Task", "description": "Task details", "status": "TODO", "due_date": null, "project_id": 1}
```

#### Get Task

```bash
curl http://localhost:8000/api/tasks/1 \
  -H "Authorization: Bearer <jwt_token>"
```

#### Update Task

```bash
curl -X PUT http://localhost:8000/api/tasks/1 \
  -H "Authorization: Bearer <jwt_token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated Task", "description": "Updated", "status": "DONE"}'
```

#### Delete Task

```bash
curl -X DELETE http://localhost:8000/api/tasks/1 \
  -H "Authorization: Bearer <jwt_token>"
```

Response: 204 No Content

### Error Responses

| Status | Meaning |
|---|---|
| 200 | Success |
| 201 | Created |
| 204 | No Content (successful deletion) |
| 400 | Bad Request (e.g., duplicate email) |
| 401 | Unauthorized (missing or invalid token) |
| 403 | Forbidden (accessing another user's resource) |
| 404 | Not Found |
| 422 | Validation Error |
| 500 | Internal Server Error |

## Testing

### Run Tests Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Run all tests
pytest tests/ -v

# Run unit tests only
pytest tests/unit/ -v

# Run integration tests only
pytest tests/integration/ -v
```

### Run Tests in Docker

```bash
docker-compose exec app pytest tests/ -v
```

### Test Coverage

- **Unit tests**: Service layer logic with mocked repositories
- **Integration tests**: Full HTTP request/response cycle with in-memory SQLite database

### Seed Credentials

For manual testing, use the pre-seeded user:
- **Email**: `test@example.com`
- **Password**: `password123`
