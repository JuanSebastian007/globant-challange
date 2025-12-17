from sqlalchemy import Column, Integer, String, DateTime
from app.db.database import Base
from pydantic import BaseModel as PydanticBaseModel
from pydantic import Field
from datetime import datetime


# Pydantic models for validation
class EmployeeSchema(PydanticBaseModel):
    id: int = Field(..., description="Employee ID")
    name: str = Field(..., description="Employee name")
    hired_at: datetime = Field(..., description="Hiring date and time")
    department_id: int = Field(..., description="Department ID")
    job_id: int = Field(..., description="Job ID")

class DepartmentSchema(PydanticBaseModel):
    id: int = Field(..., description="Department ID")
    department: str = Field(..., description="Department name")

class JobSchema(PydanticBaseModel):
    id: int = Field(..., description="Job ID")
    job: str = Field(..., description="Job name")