"""Pytest configuration and fixtures for API tests."""

import os
import sys

# Add src to path BEFORE any imports
src_path = os.path.join(os.path.dirname(__file__), '..', 'src')
if src_path not in sys.path:
    sys.path.insert(0, src_path)

import pytest
import pytest_asyncio
from httpx import AsyncClient
from databases import Database

# Debug: verify app module can be imported
try:
    import app
    print(f"Successfully imported app from: {app.__file__}")
except ImportError as e:
    print(f"WARNING: Could not import app: {e}")

# Set test database URL
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

os.environ["DATABASE_URL"] = TEST_DATABASE_URL

# Global test DB instance
_test_db_instance = None


async def create_tables(db):
    """Create all tables in the database."""
    async with db.connection() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS departments (
                id INTEGER PRIMARY KEY,
                department TEXT NOT NULL
            )
        """)
        
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY,
                job TEXT NOT NULL
            )
        """)
        
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                hired_at DATETIME NOT NULL,
                department_id INTEGER NOT NULL,
                job_id INTEGER NOT NULL,
                FOREIGN KEY (department_id) REFERENCES departments(id),
                FOREIGN KEY (job_id) REFERENCES jobs(id)
            )
        """)


@pytest_asyncio.fixture(scope="function")
async def test_db():
    """Create and setup test database."""
    from app.db.database import set_cached_database
    
    global _test_db_instance
    
    # Reuse DB instance but recreate tables for each test
    if _test_db_instance is None:
        db = Database(TEST_DATABASE_URL)
        await db.connect()
        _test_db_instance = db
    else:
        db = _test_db_instance
    
    # Set cached database
    set_cached_database(db)
    
    # Create tables
    await create_tables(db)
    
    yield db
    
    # Clear tables after test
    async with db.connection() as conn:
        try:
            await conn.execute("DELETE FROM employees")
            await conn.execute("DELETE FROM jobs")
            await conn.execute("DELETE FROM departments")
        except Exception:
            pass  # Tables might not exist yet in some tests


@pytest_asyncio.fixture(scope="function")
async def client(test_db):
    """Create test client."""
    # Import here to ensure path is setup first
    from app.api.main import app
    
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture(scope="function")
async def sample_data(test_db):
    """Insert sample data for testing."""
    # Insert departments
    await test_db.execute(
        "INSERT INTO departments (id, department) VALUES (:id, :department)",
        {"id": 1, "department": "Sales"}
    )
    await test_db.execute(
        "INSERT INTO departments (id, department) VALUES (:id, :department)",
        {"id": 2, "department": "IT"}
    )
    
    # Insert jobs
    await test_db.execute(
        "INSERT INTO jobs (id, job) VALUES (:id, :job)",
        {"id": 1, "job": "Manager"}
    )
    await test_db.execute(
        "INSERT INTO jobs (id, job) VALUES (:id, :job)",
        {"id": 2, "job": "Developer"}
    )
    
    # Insert employees
    await test_db.execute(
        """INSERT INTO employees (id, name, hired_at, department_id, job_id) 
           VALUES (:id, :name, :hired_at, :department_id, :job_id)""",
        {
            "id": 1,
            "name": "John Doe",
            "hired_at": "2021-01-15",
            "department_id": 1,
            "job_id": 1
        }
    )
    await test_db.execute(
        """INSERT INTO employees (id, name, hired_at, department_id, job_id) 
           VALUES (:id, :name, :hired_at, :department_id, :job_id)""",
        {
            "id": 2,
            "name": "Jane Smith",
            "hired_at": "2021-02-20",
            "department_id": 2,
            "job_id": 2
        }
    )
    
    return test_db
