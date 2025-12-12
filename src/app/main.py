"""FastAPI main application module."""

from fastapi import FastAPI

app = FastAPI(title="Template API")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "PASS"}
