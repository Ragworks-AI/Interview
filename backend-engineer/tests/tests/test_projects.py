"""
Project endpoint tests.
"""
import pytest
from httpx import AsyncClient

from app.models.user import User
from app.models.project import Project


class TestProjects:
    """Test project endpoints."""

    @pytest.mark.asyncio
    async def test_create_project(self, client: AsyncClient, auth_headers: dict):
        """Test creating a new project."""
        project_data = {
            "name": "New Project",
            "description": "A new test project"
        }
        
        response = await client.post(
            "/api/v1/projects",
            json=project_data,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == project_data["name"]
        assert data["description"] == project_data["description"]
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    @pytest.mark.asyncio
    async def test_create_project_unauthorized(self, client: AsyncClient):
        """Test creating project without authentication fails."""
        project_data = {
            "name": "New Project",
            "description": "A new test project"
        }
        
        response = await client.post("/api/v1/projects", json=project_data)
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_get_projects(self, client: AsyncClient, auth_headers: dict, test_project: Project):
        """Test getting user's projects."""
        response = await client.get("/api/v1/projects", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 1
        assert data[0]["name"] == test_project.name

    @pytest.mark.asyncio
    async def test_get_projects_pagination(self, client: AsyncClient, auth_headers: dict):
        """Test project pagination."""
        # Create multiple projects
        for i in range(5):
            await client.post(
                "/api/v1/projects",
                json={"name": f"Project {i}", "description": f"Description {i}"},
                headers=auth_headers
            )
        
        # Test pagination
        response = await client.get(
            "/api/v1/projects?skip=0&limit=3",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3

    @pytest.mark.asyncio
    async def test_get_project_by_id(self, client: AsyncClient, auth_headers: dict, test_project: Project):
        """Test getting a specific project."""
        response = await client.get(
            f"/api/v1/projects/{test_project.id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(test_project.id)
        assert data["name"] == test_project.name

    @pytest.mark.asyncio
    async def test_get_project_not_found(self, client: AsyncClient, auth_headers: dict):
        """Test getting non-existent project returns 404."""
        fake_id = "00000000-0000-4000-8000-000000000000"
        response = await client.get(
            f"/api/v1/projects/{fake_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_update_project(self, client: AsyncClient, auth_headers: dict, test_project: Project):
        """Test updating a project."""
        update_data = {
            "name": "Updated Project",
            "description": "Updated description"
        }
        
        response = await client.put(
            f"/api/v1/projects/{test_project.id}",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == update_data["name"]
        assert data["description"] == update_data["description"]

    @pytest.mark.asyncio
    async def test_partial_update_project(self, client: AsyncClient, auth_headers: dict, test_project: Project):
        """Test partially updating a project."""
        update_data = {"name": "Partially Updated Project"}
        
        response = await client.put(
            f"/api/v1/projects/{test_project.id}",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == update_data["name"]
        assert data["description"] == test_project.description  # Should remain unchanged

    @pytest.mark.asyncio
    async def test_delete_project(self, client: AsyncClient, auth_headers: dict, test_project: Project):
        """Test deleting a project."""
        response = await client.delete(
            f"/api/v1/projects/{test_project.id}",
            headers=auth_headers
        )
        
        assert response.status_code == 204
        
        # Verify project is deleted
        response = await client.get(
            f"/api/v1/projects/{test_project.id}",
            headers=auth_headers
        )
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_get_project_tasks(self, client: AsyncClient, auth_headers: dict, test_project: Project, test_task):
        """Test getting tasks for a project."""
        response = await client.get(
            f"/api/v1/projects/{test_project.id}/tasks",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 1
        assert data[0]["title"] == test_task.title
