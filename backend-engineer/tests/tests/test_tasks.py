"""
Task endpoint tests.
"""
import pytest
from httpx import AsyncClient

from app.models.user import User
from app.models.project import Project
from app.models.task import Task, TaskStatus, TaskPriority


class TestTasks:
    """Test task endpoints."""

    @pytest.mark.asyncio
    async def test_create_task(self, client: AsyncClient, auth_headers: dict, test_project: Project):
        """Test creating a new task."""
        task_data = {
            "title": "New Task",
            "description": "A new test task",
            "status": "pending",
            "priority": "high",
            "project_id": str(test_project.id)
        }
        
        response = await client.post(
            "/api/v1/tasks",
            json=task_data,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == task_data["title"]
        assert data["description"] == task_data["description"]
        assert data["status"] == task_data["status"]
        assert data["priority"] == task_data["priority"]
        assert data["project_id"] == task_data["project_id"]

    @pytest.mark.asyncio
    async def test_create_task_without_project(self, client: AsyncClient, auth_headers: dict):
        """Test creating a task without project."""
        task_data = {
            "title": "New Task",
            "description": "A new test task",
            "status": "pending",
            "priority": "medium"
        }
        
        response = await client.post(
            "/api/v1/tasks",
            json=task_data,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["project_id"] is None

    @pytest.mark.asyncio
    async def test_create_task_invalid_project(self, client: AsyncClient, auth_headers: dict):
        """Test creating task with invalid project fails."""
        fake_id = "00000000-0000-4000-8000-000000000000"
        task_data = {
            "title": "New Task",
            "description": "A new test task",
            "project_id": fake_id
        }
        
        response = await client.post(
            "/api/v1/tasks",
            json=task_data,
            headers=auth_headers
        )
        
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_get_tasks(self, client: AsyncClient, auth_headers: dict, test_task: Task):
        """Test getting user's tasks."""
        response = await client.get("/api/v1/tasks", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 1
        assert data[0]["title"] == test_task.title

    @pytest.mark.asyncio
    async def test_get_tasks_with_filters(self, client: AsyncClient, auth_headers: dict, test_task: Task):
        """Test getting tasks with filters."""
        # Test status filter
        response = await client.get(
            "/api/v1/tasks?status_filter=pending",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        
        # Test priority filter
        response = await client.get(
            "/api/v1/tasks?priority_filter=medium",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        
        # Test project filter
        response = await client.get(
            f"/api/v1/tasks?project_id={test_task.project_id}",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1

    @pytest.mark.asyncio
    async def test_get_task_by_id(self, client: AsyncClient, auth_headers: dict, test_task: Task):
        """Test getting a specific task."""
        response = await client.get(
            f"/api/v1/tasks/{test_task.id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(test_task.id)
        assert data["title"] == test_task.title

    @pytest.mark.asyncio
    async def test_update_task(self, client: AsyncClient, auth_headers: dict, test_task: Task):
        """Test updating a task."""
        update_data = {
            "title": "Updated Task",
            "description": "Updated description",
            "status": "in_progress",
            "priority": "high"
        }
        
        response = await client.put(
            f"/api/v1/tasks/{test_task.id}",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == update_data["title"]
        assert data["description"] == update_data["description"]
        assert data["status"] == update_data["status"]
        assert data["priority"] == update_data["priority"]

    @pytest.mark.asyncio
    async def test_update_task_status(self, client: AsyncClient, auth_headers: dict, test_task: Task):
        """Test updating only task status."""
        update_data = {"status": "completed"}
        
        response = await client.patch(
            f"/api/v1/tasks/{test_task.id}/status",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == update_data["status"]

    @pytest.mark.asyncio
    async def test_delete_task(self, client: AsyncClient, auth_headers: dict, test_task: Task):
        """Test deleting a task."""
        response = await client.delete(
            f"/api/v1/tasks/{test_task.id}",
            headers=auth_headers
        )
        
        assert response.status_code == 204
        
        # Verify task is deleted
        response = await client.get(
            f"/api/v1/tasks/{test_task.id}",
            headers=auth_headers
        )
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_task_pagination(self, client: AsyncClient, auth_headers: dict, test_project: Project):
        """Test task pagination."""
        # Create multiple tasks
        for i in range(5):
            await client.post(
                "/api/v1/tasks",
                json={
                    "title": f"Task {i}",
                    "description": f"Description {i}",
                    "project_id": str(test_project.id)
                },
                headers=auth_headers
            )
        
        # Test pagination
        response = await client.get(
            "/api/v1/tasks?skip=0&limit=3",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
