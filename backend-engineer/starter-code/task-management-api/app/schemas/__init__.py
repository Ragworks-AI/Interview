"""
Pydantic schemas package.
"""
from .user import (
    User, 
    UserCreate, 
    UserUpdate,
    UserInDB
)
from .project import (
    Project,
    ProjectCreate,
    ProjectUpdate,
    ProjectInDB
)
from .task import (
    Task,
    TaskCreate,
    TaskUpdate,
    TaskStatusUpdate,
    TaskInDB
)
from .auth import (
    Token,
    LoginRequest,
    RegisterRequest
)

__all__ = [
    # User schemas
    "User",
    "UserCreate", 
    "UserUpdate",
    "UserInDB",
    # Project schemas
    "Project",
    "ProjectCreate",
    "ProjectUpdate", 
    "ProjectInDB",
    # Task schemas
    "Task",
    "TaskCreate",
    "TaskUpdate",
    "TaskStatusUpdate",
    "TaskInDB",
    # Auth schemas
    "Token",
    "LoginRequest",
    "RegisterRequest"
]
