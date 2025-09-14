"""
Projects API routes.
"""
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.auth import get_current_user
from app.config import settings
from app.database import get_db
from app.models.project import Project
from app.models.user import User
from app.schemas.project import (
    Project as ProjectSchema,
    ProjectCreate,
    ProjectUpdate,
    ProjectWithTasks
)

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("", response_model=List[ProjectSchema])
async def get_projects(
    skip: int = Query(0, ge=0, description="Number of projects to skip"),
    limit: int = Query(
        settings.DEFAULT_PAGE_SIZE, 
        ge=1, 
        le=settings.MAX_PAGE_SIZE,
        description="Number of projects to return"
    ),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> List[Project]:
    """
    Get user's projects with pagination.
    
    Args:
        skip: Number of projects to skip
        limit: Maximum number of projects to return
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        List[Project]: List of user's projects
    """
    result = await db.execute(
        select(Project)
        .where(Project.user_id == current_user.id)
        .offset(skip)
        .limit(limit)
        .order_by(Project.created_at.desc())
    )
    return result.scalars().all()


@router.post("", response_model=ProjectSchema, status_code=status.HTTP_201_CREATED)
async def create_project(
    project_data: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Project:
    """
    Create a new project.
    
    Args:
        project_data: Project creation data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Project: Created project
    """
    db_project = Project(
        **project_data.dict(),
        user_id=current_user.id
    )
    
    db.add(db_project)
    await db.commit()
    await db.refresh(db_project)
    
    return db_project


@router.get("/{project_id}", response_model=ProjectWithTasks)
async def get_project(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Project:
    """
    Get a specific project by ID with its tasks.
    
    Args:
        project_id: Project UUID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Project: Project with tasks
        
    Raises:
        HTTPException: If project not found or not owned by user
    """
    result = await db.execute(
        select(Project)
        .options(selectinload(Project.tasks))
        .where(
            Project.id == project_id,
            Project.user_id == current_user.id
        )
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    return project


@router.put("/{project_id}", response_model=ProjectSchema)
async def update_project(
    project_id: UUID,
    project_update: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Project:
    """
    Update a project.
    
    Args:
        project_id: Project UUID
        project_update: Project update data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Project: Updated project
        
    Raises:
        HTTPException: If project not found or not owned by user
    """
    result = await db.execute(
        select(Project).where(
            Project.id == project_id,
            Project.user_id == current_user.id
        )
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Update project fields
    update_data = project_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        if hasattr(project, field):
            setattr(project, field, value)
    
    await db.commit()
    await db.refresh(project)
    
    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> None:
    """
    Delete a project.
    
    Args:
        project_id: Project UUID
        current_user: Current authenticated user
        db: Database session
        
    Raises:
        HTTPException: If project not found or not owned by user
    """
    result = await db.execute(
        select(Project).where(
            Project.id == project_id,
            Project.user_id == current_user.id
        )
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    await db.delete(project)
    await db.commit()


@router.get("/{project_id}/tasks", response_model=List['Task'])
async def get_project_tasks(
    project_id: UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(settings.DEFAULT_PAGE_SIZE, ge=1, le=settings.MAX_PAGE_SIZE),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> List['Task']:
    """
    Get tasks for a specific project.
    
    Args:
        project_id: Project UUID
        skip: Number of tasks to skip
        limit: Maximum number of tasks to return
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        List[Task]: List of project tasks
        
    Raises:
        HTTPException: If project not found or not owned by user
    """
    # First verify project exists and belongs to user
    result = await db.execute(
        select(Project).where(
            Project.id == project_id,
            Project.user_id == current_user.id
        )
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Import here to avoid circular imports
    from app.models.task import Task
    
    # Get project tasks
    result = await db.execute(
        select(Task)
        .where(Task.project_id == project_id)
        .offset(skip)
        .limit(limit)
        .order_by(Task.created_at.desc())
    )
    return result.scalars().all()
