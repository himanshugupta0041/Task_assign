from fastapi import APIRouter, HTTPException, Body, status
from typing import List
from ..database import get_database
from ..models import EmployeeModel
from .notifications import create_notification
from datetime import datetime
import aiomysql

router = APIRouter()

@router.post("/", response_model=EmployeeModel, status_code=status.HTTP_201_CREATED)
async def create_employee(employee: EmployeeModel = Body(...)):
    pool = await get_database()

    async with pool.acquire() as conn:
        async with conn.cursor() as cursor:

            # Check duplicate
            await cursor.execute(
                "SELECT * FROM employees WHERE employee_id=%s",
                (employee.employee_id,)
            )
            existing = await cursor.fetchone()

            if existing:
                raise HTTPException(status_code=400, detail="Employee already exists")

            # Insert
            await cursor.execute("""
                INSERT INTO employees (employee_id, full_name, email, department, created_at)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                employee.employee_id,
                employee.full_name,
                employee.email,
                employee.department,
                datetime.now()
            ))

    await create_notification(
        "New Employee Onboarded",
        f"{employee.full_name} added to {employee.department}",
        "success"
    )

    return employee


@router.get("/", response_model=List[EmployeeModel])
async def list_employees():
    pool = await get_database()

    async with pool.acquire() as conn:
        async with conn.cursor(aiomysql.DictCursor) as cursor:
            await cursor.execute("SELECT * FROM employees")
            employees = await cursor.fetchall()

    return employees


@router.get("/{id}", response_model=EmployeeModel)
async def get_employee(id: str):
    pool = await get_database()

    async with pool.acquire() as conn:
        async with conn.cursor(aiomysql.DictCursor) as cursor:
            await cursor.execute(
                "SELECT * FROM employees WHERE employee_id=%s",
                (id,)
            )
            employee = await cursor.fetchone()

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    return employee


@router.delete("/{id}")
async def delete_employee(id: str):
    pool = await get_database()

    async with pool.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute(
                "DELETE FROM employees WHERE employee_id=%s",
                (id,)
            )

            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Employee not found")

            await cursor.execute(
                "DELETE FROM attendance WHERE employee_id=%s",
                (id,)
            )

    return {"message": "Employee deleted"}