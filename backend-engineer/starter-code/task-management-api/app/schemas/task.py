"""
Task Pydantic schemas.
"""
from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.task import TaskStatus, TaskPriority


class TaskBase(BaseModel):
    """Base task schema."""
    title: str = Field(..., min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(None, description="Task description")
    status: TaskStatus = Field(TaskStatus.PENDING, description="Task status")
    priority: TaskPriority = Field(TaskPriority.MEDIUM, description="Task priority")
    due_date: Optional[datetime] = Field(None, description="Task due date")


class TaskCreate(TaskBase):
    """Task creation schema."""
    project_id: Optional[UUID] = Field(None, description="Project ID (optional)")


class TaskUpdate(BaseModel):
    """Task update schema."""
    title: Optional[str] = Field(None, min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(None, description="Task description")
    status: Optional[TaskStatus] = Field(None, description="Task status")
    priority: Optional[TaskPriority] = Field(None, description="Task priority")
    due_date: Optional[datetime] = Field(None, description="Task due date")
    project_id: Optional[UUID] = Field(None, description="Project ID (optional)")


class TaskStatusUpdate(BaseModel):
    """Task status update schema."""
    status: TaskStatus = Field(..., description="New task status")


class TaskInDB(TaskBase):
    """Task schema as stored in database."""
    id: UUID
    user_id: UUID
    project_id: Optional[UUID]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class Task(TaskBase):
    """Task response schema."""
    id: UUID
    user_id: UUID
    project_id: Optional[UUID]
    created_at: datetime
    updated_at: datetime
    is_overdue: bool

    class Config:
        from_attributes = True


class TaskWithProject(Task):
    """Task with project information response schema."""
    project: Optional['Project'] = Field(None, description="Associated project")

    class Config:
        from_attributes = True


# Import Project here to avoid circular imports
from .project import Project
TaskWithProject.model_rebuild()
