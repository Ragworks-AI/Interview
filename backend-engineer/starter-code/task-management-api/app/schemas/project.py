"""
Project Pydantic schemas.
"""
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class ProjectBase(BaseModel):
    """Base project schema."""
    name: str = Field(..., min_length=1, max_length=200, description="Project name")
    description: Optional[str] = Field(None, description="Project description")


class ProjectCreate(ProjectBase):
    """Project creation schema."""
    pass


class ProjectUpdate(BaseModel):
    """Project update schema."""
    name: Optional[str] = Field(None, min_length=1, max_length=200, description="Project name")
    description: Optional[str] = Field(None, description="Project description")


class ProjectInDB(ProjectBase):
    """Project schema as stored in database."""
    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class Project(ProjectBase):
    """Project response schema."""
    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProjectWithTasks(Project):
    """Project with tasks response schema."""
    tasks: List['Task'] = Field(default_factory=list, description="Project tasks")

    class Config:
        from_attributes = True


# Import Task here to avoid circular imports
from .task import Task
ProjectWithTasks.model_rebuild()
