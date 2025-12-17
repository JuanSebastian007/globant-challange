"""Database setup for FastAPI application.

Defines the SQLAlchemy database instance and session for the application.
"""

import logging
from contextlib import asynccontextmanager
from urllib.parse import urlparse

from databases import Database
from sqlalchemy import MetaData
from sqlalchemy.ext.declarative import declarative_base

from app.config.settings import settings

logger = logging.getLogger(__name__)

database_url = settings.DATABASE_URL

# Database setup
metadata = MetaData()
Base = declarative_base()

# Global variable to hold cached database connection
_cached_database = None  # pylint: disable=invalid-name

def set_cached_database(database: Database):
    """Set the cached database connection from lambda function"""
    global _cached_database  # pylint: disable=W0603
    _cached_database = database

def get_cached_database() -> Database:
    """Get the cached database connection"""
    return _cached_database

async def ensure_cached_connection():
    """Ensure the cached database connection is established"""
    if _cached_database and not _cached_database.is_connected:
        try:
            await _cached_database.connect()
            logger.info("Cached database connection established")
        except Exception as e:
            logger.error("Failed to establish cached database connection: %s", e)
            raise

@asynccontextmanager
async def get_database():
    """Get database connection - uses cached connection if available, otherwise creates new one"""

    db = None

    # Use cached connection if available
    if _cached_database:
        try:
            # Ensure connection is established
            if not _cached_database.is_connected:
                await _cached_database.connect()
            db = _cached_database
        except Exception as e:  # pylint: disable=broad-exception-caught
            logger.warning("Cached database connection failed: %s", e)
            db = None

    # Create new connection if cached one failed or doesn't exist
    if db is None:
        db = Database(database_url)
        try:
            # Validate URL format before attempting connection
            parsed_url = urlparse(database_url)
            if not all([parsed_url.scheme, parsed_url.hostname]):
                raise ValueError("Invalid database URL format")

            logger.debug("Connecting to database...")
            await db.connect()
            logger.info("Database connection established successfully")
        except Exception as e:  # pylint: disable=broad-exception-caught
            logger.error("Database connection error: %s", e)
            raise

    try:
        # Handle all exceptions before the yield, ensuring the generator can complete
        yield db
    finally:
        # Only disconnect if this is not the cached connection
        if db != _cached_database and db and db.is_connected:
            try:
                logger.debug("Disconnecting from database...")
                await db.disconnect()
            except Exception as e:  # pylint: disable=broad-exception-caught
                logger.warning("Error during database disconnect: %s", e)
