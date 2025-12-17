"""Tests for FastAPI main application endpoints."""

import io
import pytest
from httpx import AsyncClient


class TestHealthCheck:
    """Tests for the health check endpoint."""

    @pytest.mark.asyncio
    async def test_health_check_success(self, client: AsyncClient):
        """Test that health check endpoint returns PASS status."""
        response = await client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "PASS"}


class TestUploadCSV:
    """Tests for CSV upload endpoint."""

    @pytest.mark.asyncio
    async def test_upload_invalid_file_format(self, client: AsyncClient, test_db):
        """Test uploading non-CSV file fails."""
        files = {
            "file": ("data.txt", io.BytesIO(b"not a csv"), "text/plain"),
            "table_name": (None, "employees")
        }
        
        response = await client.post("/upload_csv", files=files)
        
        assert response.status_code == 400
        assert "CSV" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_upload_employees_valid_structure(self, client: AsyncClient, test_db):
        """Test uploading employees CSV with valid structure."""
        # First upload departments and jobs
        dept_csv = b"1,Sales"
        files = {
            "file": ("departments.csv", io.BytesIO(dept_csv), "text/csv"),
            "table_name": (None, "departments")
        }
        await client.post("/upload_csv", files=files)
        
        job_csv = b"1,Manager"
        files = {
            "file": ("jobs.csv", io.BytesIO(job_csv), "text/csv"),
            "table_name": (None, "jobs")
        }
        await client.post("/upload_csv", files=files)
        
        # Now upload employees with valid data
        emp_csv = b"1,John Doe,2021-01-15,1,1"
        files = {
            "file": ("employees.csv", io.BytesIO(emp_csv), "text/csv"),
            "table_name": (None, "employees")
        }
        response = await client.post("/upload_csv", files=files)
        
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_upload_missing_table_name(self, client: AsyncClient, test_db):
        """Test that missing table_name fails."""
        csv_content = b"1,John Doe,2021-01-15,1,1"
        
        files = {"file": ("employees.csv", io.BytesIO(csv_content), "text/csv")}
        
        response = await client.post("/upload_csv", files=files)
        
        assert response.status_code == 422  # Unprocessable Entity


class TestErrorHandling:
    """Tests for error handling across endpoints."""

    @pytest.mark.asyncio
    async def test_nonexistent_endpoint(self, client: AsyncClient):
        """Test that nonexistent endpoint returns 404."""
        response = await client.get("/nonexistent")
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_health_endpoint_always_works(self, client: AsyncClient):
        """Test that health endpoint works without database."""
        response = await client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "PASS"
