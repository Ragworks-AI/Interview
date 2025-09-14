"""
Tasks API routes.
"""
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.auth import get_current_user
from app.config import settings
from app.database import get_db
from app.models.project import Project
from app.models.task import Task, TaskStatus, TaskPriority
from app.models.user import User
from app.schemas.task import (
    Task as TaskSchema,
    TaskCreate,
    TaskUpdate,
    TaskStatusUpdate,
    TaskWithProject
)

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=List[TaskSchema])
async def get_tasks(
    skip: int = Query(0, ge=0, description="Number of tasks to skip"),
    limit: int = Query(
        settings.DEFAULT_PAGE_SIZE,
        ge=1,
        le=settings.MAX_PAGE_SIZE,
        description="Number of tasks to return"
    ),
    status_filter: Optional[TaskStatus] = Query(None, description="Filter by task status"),
    priority_filter: Optional[TaskPriority] = Query(None, description="Filter by task priority"),
    project_id: Optional[UUID] = Query(None, description="Filter by project ID"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> List[Task]:
    """
    Get user's tasks with filtering and pagination.
    
    Args:
        skip: Number of tasks to skip
        limit: Maximum number of tasks to return
        status_filter: Filter tasks by status
        priority_filter: Filter tasks by priority
        project_id: Filter tasks by project
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        List[Task]: List of user's tasks
    """
    query = select(Task).where(Task.user_id == current_user.id)
    
    # Apply filters
    if status_filter:
        query = query.where(Task.status == status_filter)
    if priority_filter:
        query = query.where(Task.priority == priority_filter)
    if project_id:
        query = query.where(Task.project_id == project_id)
    
    # Apply pagination and ordering
    query = query.offset(skip).limit(limit).order_by(Task.created_at.desc())
    
    result = await db.execute(query)
    return result.scalars().all()


@router.post("", response_model=TaskSchema, status_code=status.HTTP_201_CREATED)
async def create_task(
    task_data: TaskCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Task:
    """
    Create a new task.
    
    Args:
        task_data: Task creation data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Task: Created task
        
    Raises:
        HTTPException: If project doesn't exist or doesn't belong to user
    """
    # Verify project exists and belongs to user if project_id is provided
    if task_data.project_id:
        result = await db.execute(
            select(Project).where(
                Project.id == task_data.project_id,
                Project.user_id == current_user.id
            )
        )
        project = result.scalar_one_or_none()
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
    
    db_task = Task(
        **task_data.dict(),
        user_id=current_user.id
    )
    
    db.add(db_task)
    await db.commit()
    await db.refresh(db_task)
    
    return db_task


@router.get("/{task_id}", response_model=TaskWithProject)
async def get_task(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Task:
    """
    Get a specific task by ID with project information.
    
    Args:
        task_id: Task UUID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Task: Task with project information
        
    Raises:
        HTTPException: If task not found or not owned by user
    """
    result = await db.execute(
        select(Task)
        .options(selectinload(Task.project))
        .where(
            Task.id == task_id,
            Task.user_id == current_user.id
        )
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    return task


@router.put("/{task_id}", response_model=TaskSchema)
async def update_task(
    task_id: UUID,
    task_update: TaskUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Task:
    """
    Update a task.
    
    Args:
        task_id: Task UUID
        task_update: Task update data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Task: Updated task
        
    Raises:
        HTTPException: If task not found, not owned by user, or project doesn't exist
    """
    result = await db.execute(
        select(Task).where(
            Task.id == task_id,
            Task.user_id == current_user.id
        )
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    update_data = task_update.dict(exclude_unset=True)
    
    # Verify project exists and belongs to user if project_id is being updated
    if "project_id" in update_data and update_data["project_id"]:
        result = await db.execute(
            select(Project).where(
                Project.id == update_data["project_id"],
                Project.user_id == current_user.id
            )
        )
        project = result.scalar_one_or_none()
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
    
    # Update task fields
    for field, value in update_data.items():
        if hasattr(task, field):
            setattr(task, field, value)
    
    await db.commit()
    await db.refresh(task)
    
    return task


@router.patch("/{task_id}/status", response_model=TaskSchema)
async def update_task_status(
    task_id: UUID,
    status_update: TaskStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Task:
    """
    Update task status.
    
    Args:
        task_id: Task UUID
        status_update: Task status update data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Task: Updated task
        
    Raises:
        HTTPException: If task not found or not owned by user
    """
    result = await db.execute(
        select(Task).where(
            Task.id == task_id,
            Task.user_id == current_user.id
        )
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    task.status = status_update.status
    await db.commit()
    await db.refresh(task)
    
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> None:
    """
    Delete a task.
    
    Args:
        task_id: Task UUID
        current_user: Current authenticated user
        db: Database session
        
    Raises:
        HTTPException: If task not found or not owned by user
    """
    result = await db.execute(
        select(Task).where(
            Task.id == task_id,
            Task.user_id == current_user.id
        )
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    await db.delete(task)
    await db.commit()
