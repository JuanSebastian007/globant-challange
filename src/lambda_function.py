"""AWS Lambda function handler for FastAPI application."""

import logging
from mangum import Mangum
from app.main import app

logging.basicConfig(level="INFO")
logger = logging.getLogger(__name__)

handler = Mangum(app, lifespan="off")


def lambda_handler(event, context):
    """AWS Lambda handler function."""
    return handler(event, context)
