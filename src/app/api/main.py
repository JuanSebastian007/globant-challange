"""FastAPI main application module."""

from fastapi import FastAPI, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel
from app.db.database import get_database
from app.db.database_model import EmployeeSchema, DepartmentSchema, JobSchema
import pandas as pd
import csv
import io
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

app = FastAPI(title="Template API")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "PASS"}


@app.post("/upload_csv")
async def upload_csv(
    file: UploadFile, table_name: str = Form(...)
):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Por favor sube un archivo CSV")

    async with get_database() as db:
        try:
            df = pd.read_csv(file.file)
            if table_name == "employees":
                if df.shape[1] != 5:
                    raise HTTPException(
                        status_code=400,
                        detail="El archivo CSV para employees debe contener 5 columnas",
                    )
                df = df.dropna()
                for _, row in df.iterrows():
                    # Convert to proper types, handling timezone-aware datetimes
                    hired_at = pd.to_datetime(row[2], utc=True).tz_localize(None)
                    
                    employee_data = EmployeeSchema(
                        id=int(row[0]),
                        name=str(row[1]),
                        hired_at=hired_at,
                        department_id=int(row[3]),
                        job_id=int(row[4]),
                    )
                    query = "INSERT INTO employees (id, name, hired_at, department_id, job_id) VALUES (:id, :name, :hired_at, :department_id, :job_id) ON CONFLICT (id) DO UPDATE SET name = :name, hired_at = :hired_at, department_id = :department_id, job_id = :job_id"
                    await db.execute(query=query, values=employee_data.dict())
            elif table_name == "jobs":
                if df.shape[1] != 2:
                    raise HTTPException(
                        status_code=400,
                        detail="El archivo CSV para jobs debe contener 2 columnas",
                    )
                for _, row in df.iterrows():
                    job_data = JobSchema(id=row[0], job=row[1])
                    query = "INSERT INTO jobs (id, job) VALUES (:id, :job)"
                    await db.execute(query=query, values=job_data.dict())
            elif table_name == "departments":
                if df.shape[1] != 2:
                    raise HTTPException(
                        status_code=400,
                        detail="El archivo CSV para departments debe contener 2 columnas",
                    )
                for _, row in df.iterrows():
                    department_data = DepartmentSchema(id=row[0], department=row[1])
                    query = "INSERT INTO departments (id, department) VALUES (:id, :department)"
                    await db.execute(query=query, values=department_data.dict())
            else:
                raise HTTPException(
                    status_code=400,
                    detail="Valor de table_name no válido. Debe ser 'employees', 'departments' o 'jobs'.",
                )
            return JSONResponse(
                content={
                    "status": "success",
                    "message": f"Datos cargados exitosamente en la tabla {table_name}",
                },
                status_code=200,
            )
        except Exception as e:
            logger.error(f"Error al procesar el archivo: {e}")
            raise HTTPException(status_code=500, detail=f"Error al procesar el archivo: {str(e)}")


@app.get("/employees_by_quarter")
async def employees_by_quarter():
    async with get_database() as db:
        query = """
            SELECT d.department, j.job,
                SUM(CASE WHEN EXTRACT(QUARTER FROM e.hired_at) = 1 THEN 1 ELSE 0 END) AS q1,
                SUM(CASE WHEN EXTRACT(QUARTER FROM e.hired_at) = 2 THEN 1 ELSE 0 END) AS q2,
                SUM(CASE WHEN EXTRACT(QUARTER FROM e.hired_at) = 3 THEN 1 ELSE 0 END) AS q3,
                SUM(CASE WHEN EXTRACT(QUARTER FROM e.hired_at) = 4 THEN 1 ELSE 0 END) AS q4
            FROM employees e
            JOIN departments d ON e.department_id = d.id
            JOIN jobs j ON e.job_id = j.id
            WHERE EXTRACT(YEAR FROM e.hired_at) = 2021
            GROUP BY d.department, j.job
            ORDER BY d.department, j.job;
            """

        result = await db.fetch_all(query=query)
        employees_by_quarter = [dict(row) for row in result]

        output = io.StringIO()
        writer = csv.DictWriter(
            output, fieldnames=["department", "job", "q1", "q2", "q3", "q4"]
        )
        writer.writeheader()
        writer.writerows(employees_by_quarter)

        csv_content = output.getvalue()
        output.close()

        return StreamingResponse(
            io.StringIO(csv_content),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment;filename=employees_by_quarter.csv"},
        )


@app.get("/departments_above_avg")
async def departments_above_avg():
    async with get_database() as db:
        query_avg = """
            WITH department_hires AS (
                SELECT d.id, d.department, COUNT(e.id) AS hires
                FROM employees e
                JOIN departments d ON e.department_id = d.id
                WHERE EXTRACT(YEAR FROM e.hired_at) = 2021
                GROUP BY d.id, d.department
            ),
            avg_hires AS (
                SELECT AVG(hires) AS avg_hires FROM department_hires
            )
            SELECT dh.id, dh.department, dh.hires
            FROM department_hires dh, avg_hires
            WHERE dh.hires > avg_hires.avg_hires
            """

        result = await db.fetch_all(query=query_avg)
        departments = [dict(row) for row in result]
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=["id", "department", "hires"])
        writer.writeheader()
        writer.writerows(departments)

        csv_content = output.getvalue()
        output.close()

        return StreamingResponse(
            io.StringIO(csv_content),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment;filename=departments_above_avg.csv"},
        )