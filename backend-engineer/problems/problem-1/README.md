# Problem 1: RESTful API Development

## Overview
Build a comprehensive task management system using FastAPI, PostgreSQL, and Docker.

**Difficulty**: Intermediate  
**Estimated Time**: 2-3 hours  
**Tech Stack**: FastAPI, PostgreSQL, Docker, SQLAlchemy, Pydantic

## Requirements

### Core Features

#### 1. User Authentication & Authorization
- User registration with email and password
- JWT-based authentication
- Password hashing using bcrypt
- Protected routes requiring authentication
- User profile management

#### 2. Task Management
- Create, read, update, delete tasks
- Task properties:
  - `id` (UUID, primary key)
  - `title` (string, required)
  - `description` (text, optional)
  - `status` (enum: pending, in_progress, completed)
  - `priority` (enum: low, medium, high)
  - `due_date` (datetime, optional)
  - `created_at` (datetime)
  - `updated_at` (datetime)
  - `user_id` (foreign key)
  - `project_id` (foreign key, optional)

#### 3. Project Management
- Create, read, update, delete projects
- Project properties:
  - `id` (UUID, primary key)
  - `name` (string, required)
  - `description` (text, optional)
  - `created_at` (datetime)
  - `updated_at` (datetime)
  - `user_id` (foreign key)
- One-to-many relationship with tasks

### API Endpoints

#### Authentication
- `POST /auth/register` - User registration
- `POST /auth/login` - User login
- `POST /auth/logout` - User logout
- `GET /auth/me` - Get current user profile

#### Users
- `GET /users/me` - Get current user profile
- `PUT /users/me` - Update current user profile

#### Projects
- `GET /projects` - List user's projects (with pagination)
- `POST /projects` - Create new project
- `GET /projects/{project_id}` - Get project details
- `PUT /projects/{project_id}` - Update project
- `DELETE /projects/{project_id}` - Delete project
- `GET /projects/{project_id}/tasks` - Get tasks in project

#### Tasks
- `GET /tasks` - List user's tasks (with filtering and pagination)
- `POST /tasks` - Create new task
- `GET /tasks/{task_id}` - Get task details
- `PUT /tasks/{task_id}` - Update task
- `DELETE /tasks/{task_id}` - Delete task
- `PATCH /tasks/{task_id}/status` - Update task status

### Technical Requirements

#### Database Design
- Use SQLAlchemy ORM with PostgreSQL
- Implement proper foreign key relationships
- Add database constraints for data integrity
- Use UUIDs for primary keys
- Include created_at/updated_at timestamps

#### Validation & Error Handling
- Use Pydantic models for request/response validation
- Implement comprehensive error handling
- Return appropriate HTTP status codes
- Provide meaningful error messages
- Handle database constraint violations

#### Performance & Optimization
- Implement async endpoints where beneficial
- Use database connection pooling
- Add basic caching for frequently accessed data
- Optimize database queries with proper indexing
- Include query performance monitoring

#### Security
- Implement JWT authentication with proper expiration
- Hash passwords using bcrypt
- Validate and sanitize all inputs
- Implement rate limiting for authentication endpoints
- Add CORS configuration

#### Documentation
- Generate OpenAPI/Swagger documentation
- Include request/response examples
- Document authentication requirements
- Provide API usage examples

### Testing Requirements
- Unit tests for business logic
- Integration tests for API endpoints
- Database tests with test fixtures
- Authentication/authorization tests
- Error handling tests
- Achieve minimum 80% test coverage

### DevOps Requirements
- Dockerfile for application
- docker-compose.yml for local development
- Environment variable configuration
- Health check endpoint
- Logging configuration
- Database migrations

## Evaluation Criteria

### Functionality (30%)
- All endpoints work correctly
- Proper CRUD operations
- Authentication/authorization works
- Data relationships are maintained
- Error handling is comprehensive

### Code Quality (25%)
- Clean, readable code structure
- Proper use of design patterns
- Consistent coding style (PEP 8)
- Meaningful variable/function names
- Comprehensive docstrings and comments

### Architecture (20%)
- Well-organized project structure
- Proper separation of concerns
- Database schema design
- API design following REST principles
- Scalable architecture patterns

### Testing (15%)
- Comprehensive test coverage
- Well-written test cases
- Integration and unit tests
- Test data management
- Test documentation

### Performance (10%)
- Optimized database queries
- Proper use of async patterns
- Caching implementation
- Response time optimization
- Resource usage efficiency

## Submission Guidelines

### Code Structure
```
task-management-api/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── auth/                # Authentication logic
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   ├── routers/             # API route handlers
│   ├── services/            # Business logic
│   ├── database.py          # Database connection
│   └── config.py            # Configuration settings
├── tests/                   # Test suite
├── alembic/                 # Database migrations
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── pyproject.toml
└── README.md
```

### Documentation Requirements
- Clear setup and installation instructions
- API usage examples with curl commands
- Database schema documentation
- Architecture decisions and rationale
- Performance benchmarks and optimization notes

## Getting Started

1. Clone/create the project structure
2. Set up virtual environment and dependencies
3. Configure PostgreSQL database
4. Run database migrations
5. Start the development server
6. Access Swagger documentation at `/docs`

## Resources
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Pydantic Documentation](https://pydantic-docs.helpmanual.io/)
- [Docker Documentation](https://docs.docker.com/)
