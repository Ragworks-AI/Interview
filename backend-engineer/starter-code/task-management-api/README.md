# Task Management API

A comprehensive task management system built with FastAPI, PostgreSQL, and Docker. This API provides robust user authentication, project management, and task tracking capabilities with performance monitoring and caching.

## 🚀 Features

### Core Functionality
- **User Authentication**: JWT-based authentication with password hashing
- **Project Management**: Create, read, update, delete projects
- **Task Management**: Full CRUD operations for tasks with status tracking
- **Data Relationships**: Projects can contain multiple tasks
- **Filtering & Pagination**: Advanced querying capabilities

### Technical Features
- **RESTful API Design**: Following REST conventions and best practices
- **Database Migrations**: Alembic for schema version control
- **Performance Monitoring**: Request timing and slow query detection
- **Caching**: Redis-based caching for improved performance
- **Rate Limiting**: Protection against API abuse
- **Comprehensive Testing**: Unit, integration, and API tests
- **API Documentation**: Auto-generated OpenAPI/Swagger docs
- **Logging**: Structured logging with performance metrics

## 🏗️ Architecture

```
app/
├── auth/                   # Authentication utilities
├── models/                 # SQLAlchemy database models
├── schemas/               # Pydantic request/response schemas
├── routers/               # FastAPI route handlers
├── services/              # Business logic and caching
├── database.py            # Database connection setup
├── config.py              # Application configuration
└── main.py                # FastAPI application setup
```

## 🛠️ Tech Stack

- **Backend**: FastAPI 0.104+, Python 3.11+
- **Database**: PostgreSQL 15
- **Cache**: Redis 7
- **ORM**: SQLAlchemy 2.0 (async)
- **Migrations**: Alembic
- **Authentication**: JWT with bcrypt password hashing
- **Testing**: pytest, httpx
- **Containerization**: Docker & Docker Compose
- **Documentation**: OpenAPI/Swagger auto-generation

## 📋 Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)
- PostgreSQL 15+ (if running locally)
- Redis 7+ (optional, for caching)

## 🚀 Quick Start

### Using Docker Compose (Recommended)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd task-management-api
   ```

2. **Environment setup**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Start all services**
   ```bash
   docker-compose up --build
   ```

4. **Access the application**
   - API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - Database Admin (Adminer): http://localhost:8080

### Local Development Setup

1. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   export DATABASE_URL="postgresql://postgres:password@localhost:5432/task_management"
   export SECRET_KEY="your-secret-key-here"
   export REDIS_URL="redis://localhost:6379/0"
   ```

4. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

5. **Start the development server**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

## 📚 API Documentation

### Authentication Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Login user |
| POST | `/api/v1/auth/logout` | Logout user |

### User Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/users/me` | Get current user profile |
| PUT | `/api/v1/users/me` | Update current user profile |

### Project Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/projects` | List user's projects |
| POST | `/api/v1/projects` | Create new project |
| GET | `/api/v1/projects/{id}` | Get project details |
| PUT | `/api/v1/projects/{id}` | Update project |
| DELETE | `/api/v1/projects/{id}` | Delete project |
| GET | `/api/v1/projects/{id}/tasks` | Get project tasks |

### Task Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/tasks` | List user's tasks (with filters) |
| POST | `/api/v1/tasks` | Create new task |
| GET | `/api/v1/tasks/{id}` | Get task details |
| PUT | `/api/v1/tasks/{id}` | Update task |
| PATCH | `/api/v1/tasks/{id}/status` | Update task status |
| DELETE | `/api/v1/tasks/{id}` | Delete task |

### Request Examples

#### Register User
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123A",
    "first_name": "John",
    "last_name": "Doe"
  }'
```

#### Login
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123A"
  }'
```

#### Create Project
```bash
curl -X POST "http://localhost:8000/api/v1/projects" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "name": "My Project",
    "description": "Project description"
  }'
```

#### Create Task
```bash
curl -X POST "http://localhost:8000/api/v1/tasks" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "title": "Complete API documentation",
    "description": "Write comprehensive API documentation",
    "status": "pending",
    "priority": "high",
    "project_id": "project-uuid-here"
  }'
```

## 🧪 Testing

### Run All Tests
```bash
# Using Docker
docker-compose exec api pytest

# Local development
pytest
```

### Run Tests with Coverage
```bash
pytest --cov=app --cov-report=html --cov-report=term-missing
```

### Test Categories

- **Unit Tests**: Test individual functions and classes
- **Integration Tests**: Test database operations
- **API Tests**: Test HTTP endpoints end-to-end
- **Authentication Tests**: Test JWT and password security

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://postgres:password@localhost:5432/task_management` |
| `SECRET_KEY` | JWT signing secret | Required |
| `ALGORITHM` | JWT algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT expiration time | `30` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `RATE_LIMIT_PER_MINUTE` | API rate limit | `60` |

### Database Configuration

The application uses PostgreSQL with async SQLAlchemy. Database migrations are handled by Alembic.

**Creating a Migration:**
```bash
alembic revision --autogenerate -m "Description of changes"
alembic upgrade head
```

## 🚀 Deployment

### Production Docker Setup

1. **Create production environment file**
   ```bash
   cp .env.example .env.prod
   # Update with production values
   ```

2. **Build production image**
   ```bash
   docker build -t task-management-api:latest .
   ```

3. **Deploy with Docker Compose**
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

### Performance Considerations

- **Database Indexing**: Indexes on frequently queried columns
- **Connection Pooling**: Configured for optimal database connections
- **Caching**: Redis caching for frequently accessed data
- **Rate Limiting**: Protection against API abuse
- **Async Operations**: Non-blocking I/O for better concurrency

## 📊 Monitoring & Performance

### Performance Metrics

The API includes built-in performance monitoring:

- Request timing for all endpoints
- Database query performance tracking
- Slow query detection and logging
- Cache hit/miss statistics

### Health Checks

- **Application Health**: `GET /health`
- **Database Health**: Included in Docker health checks
- **Cache Health**: Redis connection monitoring

## 🔒 Security Features

- **JWT Authentication**: Secure token-based authentication
- **Password Hashing**: bcrypt for secure password storage
- **Input Validation**: Pydantic schemas for request validation
- **SQL Injection Protection**: SQLAlchemy ORM prevents SQL injection
- **CORS Configuration**: Configurable cross-origin resource sharing
- **Rate Limiting**: Protection against brute force attacks

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

### Code Style

- Follow PEP 8 guidelines
- Use type hints
- Write comprehensive docstrings
- Maintain test coverage above 80%

## 📝 API Schema

The API follows OpenAPI 3.0 specification. Full schema documentation is available at `/docs` when the application is running.

### Data Models

**User**
- `id`: UUID
- `email`: Email address (unique)
- `first_name`: User's first name
- `last_name`: User's last name
- `is_active`: Account status
- `created_at`: Account creation timestamp
- `updated_at`: Last update timestamp

**Project**
- `id`: UUID
- `name`: Project name
- `description`: Project description (optional)
- `user_id`: Owner user ID
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp

**Task**
- `id`: UUID
- `title`: Task title
- `description`: Task description (optional)
- `status`: Task status (pending, in_progress, completed)
- `priority`: Task priority (low, medium, high)
- `due_date`: Due date (optional)
- `user_id`: Owner user ID
- `project_id`: Associated project ID (optional)
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp

## 📜 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Troubleshooting

### Common Issues

**Database Connection Issues**
- Ensure PostgreSQL is running
- Check DATABASE_URL environment variable
- Verify database exists and user has permissions

**Redis Connection Issues**
- Redis is optional; API will work without it
- Check REDIS_URL environment variable
- Ensure Redis server is accessible

**JWT Token Issues**
- Ensure SECRET_KEY is set and consistent
- Check token expiration time
- Verify Authorization header format: `Bearer <token>`

### Docker Issues

**Port Already in Use**
```bash
# Find and kill process using port 8000
lsof -ti:8000 | xargs kill -9

# Or change port in docker-compose.yml
```

**Database Migration Issues**
```bash
# Reset database (WARNING: This deletes all data)
docker-compose down -v
docker-compose up --build
```

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Redis Documentation](https://redis.io/documentation)
- [Docker Documentation](https://docs.docker.com/)
