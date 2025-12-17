"""
Application settings and configuration management.

Handles configuration loading from environment variables and AWS Secrets Manager.
Provides centralized settings for database connection, CORS, logging, and rate limiting.
"""

import json
import logging
import os
from urllib.parse import quote_plus

import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)


class Settings:  # pylint: disable=too-few-public-methods
    """Application settings and configuration management."""

    @staticmethod
    def _get_database_url() -> str:
        """Construct DATABASE_URL from environment variables or AWS Secrets Manager."""
        # Try environment variables first (Docker)
        env_host = os.getenv("DATABASE_HOST")
        if env_host:
            env_user = os.getenv("DATABASE_USER", "globant")
            env_password = os.getenv("DATABASE_PASSWORD", "globant")
            env_port = os.getenv("DATABASE_PORT", "5432")
            env_name = os.getenv("DATABASE_NAME", "globant_db")
            encoded_username = quote_plus(env_user)
            encoded_password = quote_plus(env_password)
            return (
                f"postgresql+asyncpg://{encoded_username}:{encoded_password}"
                f"@{env_host}:{env_port}/{env_name}?ssl=false"
            )
        
        # Fallback to AWS Secrets Manager
        try:
            session = boto3.Session()
            client = session.client("secretsmanager", region_name="us-east-2")
            response = client.get_secret_value(SecretId="template-api-dev-db-credentials")
            secret = json.loads(response["SecretString"])
            host = secret.get("host", "localhost")
            username = secret.get("username", "user")
            password = secret.get("password", "password")
            port = secret.get("port", 5432)
            dbname = secret.get("dbname", "postgres")
            encoded_username = quote_plus(username)
            encoded_password = quote_plus(password)
            return (
                f"postgresql+asyncpg://{encoded_username}:{encoded_password}"
                f"@{host}:{port}/{dbname}?ssl=require"
            )
        except (ClientError, json.JSONDecodeError, KeyError) as e:
            logger.error("Error fetching secret from AWS SecretManager: %s", e)
            raise

    DATABASE_URL: str = _get_database_url()

    # Application settings
    APP_NAME: str = os.getenv("APP_NAME", "Consent Management API")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.2")
    DEBUG: bool = os.getenv("DEBUG", "False").lower() in ("true", "1", "yes")

    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # CORS
    ALLOWED_ORIGINS: list = [
        s.strip() for s in os.getenv("ALLOWED_ORIGINS", "*").split(",")
    ]
    ALLOWED_METHODS: str = os.getenv("ALLOWED_METHODS", "POST,GET")
    ALLOWED_HEADERS: str = os.getenv("ALLOWED_HEADERS", "")

    # Rate limiting
    RATE_LIMIT_CALLS: int = int(os.getenv("RATE_LIMIT_CALLS", "100"))
    RATE_LIMIT_PERIOD: int = int(os.getenv("RATE_LIMIT_PERIOD", "60"))


settings = Settings()
