"""AWS Lambda function handler for FastAPI application."""

import json
import logging
import os
import sys

from mangum import Mangum
from app.api.main import app

# Configure logging
logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger(__name__)

# Add paths to sys.path
sys.path.insert(0, "/var/task/src")
sys.path.insert(0, "/opt/python/lib/python3.13/site-packages")
sys.path.insert(0, "/opt/python")
sys.path.insert(0, "/var/task")

# Initialize Mangum handler
try:
    handler = Mangum(app, lifespan="off")
    logger.info("Successfully initialized Mangum handler")
except ImportError as e:
    logger.error("Import error: %s", str(e))
    logger.error("Python path: %s", sys.path)
    handler = None


def lambda_handler(event, context):
    """AWS Lambda handler function."""
    try:
        logger.debug("Lambda event: %s", json.dumps(event, default=str))
        if handler is None:
            raise RuntimeError("Failed to initialize Mangum handler - check dependencies")

        response = handler(event, context)
        logger.debug("Lambda response: %s", json.dumps(response, default=str))
        return response

    except Exception as e:
        logger.error("Error in lambda_handler: %s", str(e))
        return {
            "statusCode": 500,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
            },
            "body": json.dumps({
                "error": "Internal server error",
                "message": str(e),
                "python_path": sys.path,
                "working_dir": os.getcwd(),
            }),
        }
