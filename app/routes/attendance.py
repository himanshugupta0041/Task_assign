from fastapi import APIRouter, HTTPException, Body, status
from typing import List
from datetime import date, datetime, timedelta
import aiomysql

from ..database import get_database
from ..models import AttendanceModel
from .notifications import create_notification

router = APIRouter()


# ✅ MARK ATTENDANCE
@router.post("/", response_model=AttendanceModel, status_code=status.HTTP_201_CREATED)
async def mark_attendance(attendance: AttendanceModel = Body(...)):
    pool = await get_database()

    async with pool.acquire() as conn:
        async with conn.cursor(aiomysql.DictCursor) as cursor:

            # Check employee exists
            await cursor.execute(
                "SELECT * FROM employees WHERE employee_id=%s",
                (attendance.employee_id,)
            )
            employee = await cursor.fetchone()

            if not employee:
                raise HTTPException(status_code=404, detail="Employee not found")

            # Check if already marked
            await cursor.execute("""
                SELECT * FROM attendance 
                WHERE employee_id=%s AND date=%s
            """, (attendance.employee_id, attendance.date))

            existing = await cursor.fetchone()

            if existing:
                # UPDATE
                await cursor.execute("""
                    UPDATE attendance 
                    SET status=%s, marked_at=%s
                    WHERE id=%s
                """, (attendance.status, datetime.now(), existing["id"]))

                return {
                    **existing,
                    "status": attendance.status,
                    "marked_at": datetime.now()
                }

            # INSERT
            await cursor.execute("""
                INSERT INTO attendance (employee_id, date, status, marked_at)
                VALUES (%s, %s, %s, %s)
            """, (
                attendance.employee_id,
                attendance.date,
                attendance.status,
                datetime.now()
            ))

    # Notification
    if attendance.status == "Absent":
        await create_notification(
            "Employee Absent Alert",
            f"{employee['full_name']} marked Absent",
            "warning"
        )
    else:
        await create_notification(
            "Attendance Marked",
            f"{employee['full_name']} marked Present",
            "success"
        )

    return attendance


# ✅ GET BY DATE
@router.get("/date/{date_str}", response_model=List[AttendanceModel])
async def get_attendance_by_date(date_str: str):
    pool = await get_database()

    async with pool.acquire() as conn:
        async with conn.cursor(aiomysql.DictCursor) as cursor:
            await cursor.execute(
                "SELECT * FROM attendance WHERE date=%s",
                (date_str,)
            )
            return await cursor.fetchall()


# ✅ HISTORY BY EMPLOYEE
@router.get("/{employee_id}", response_model=List[AttendanceModel])
async def get_attendance_history(employee_id: str):
    pool = await get_database()

    async with pool.acquire() as conn:
        async with conn.cursor(aiomysql.DictCursor) as cursor:
            await cursor.execute("""
                SELECT * FROM attendance 
                WHERE employee_id=%s
                ORDER BY date DESC
            """, (employee_id,))
            return await cursor.fetchall()


# ✅ SUMMARY STATS
@router.get("/stats/summary")
async def get_stats():
    pool = await get_database()
    today_str = date.today().isoformat()

    async with pool.acquire() as conn:
        async with conn.cursor() as cursor:

            await cursor.execute("SELECT COUNT(*) FROM employees")
            total = (await cursor.fetchone())[0]

            await cursor.execute("""
                SELECT COUNT(*) FROM attendance 
                WHERE date=%s AND status='Present'
            """, (today_str,))
            present = (await cursor.fetchone())[0]

            await cursor.execute("""
                SELECT COUNT(*) FROM attendance 
                WHERE date=%s AND status='Absent'
            """, (today_str,))
            absent = (await cursor.fetchone())[0]

    return {
        "total_employees": total,
        "present_today": present,
        "absent_today": absent
    }


# ✅ WEEKLY STATS
@router.get("/stats/weekly")
async def get_weekly_stats():
    pool = await get_database()
    today = date.today()

    async with pool.acquire() as conn:
        async with conn.cursor() as cursor:

            await cursor.execute("SELECT COUNT(*) FROM employees")
            total_employees = (await cursor.fetchone())[0]

            weekly_stats = []

            for i in range(6, -1, -1):
                current_date = today - timedelta(days=i)
                date_str = current_date.isoformat()

                await cursor.execute("""
                    SELECT COUNT(*) FROM attendance 
                    WHERE date=%s AND status='Present'
                """, (date_str,))
                present = (await cursor.fetchone())[0]

                await cursor.execute("""
                    SELECT COUNT(*) FROM attendance 
                    WHERE date=%s AND status='Absent'
                """, (date_str,))
                absent = (await cursor.fetchone())[0]

                weekly_stats.append({
                    "day": current_date.strftime("%a"),
                    "date": date_str,
                    "present": round((present / total_employees) * 100) if total_employees else 0,
                    "absent": round((absent / total_employees) * 100) if total_employees else 0,
                    "present_count": present,
                    "absent_count": absent,
                    "total_marked": present + absent
                })

    return weekly_stats


# ✅ RECENT ACTIVITY
@router.get("/stats/recent")
async def get_recent_activity():
    pool = await get_database()

    async with pool.acquire() as conn:
        async with conn.cursor(aiomysql.DictCursor) as cursor:

            await cursor.execute("""
                SELECT * FROM attendance 
                ORDER BY marked_at DESC 
                LIMIT 5
            """)
            recent = await cursor.fetchall()

            activity = []

            for entry in recent:
                await cursor.execute(
                    "SELECT full_name FROM employees WHERE employee_id=%s",
                    (entry["employee_id"],)
                )
                emp = await cursor.fetchone()

                name = emp["full_name"] if emp else "Unknown"

                diff = datetime.now() - entry["marked_at"]

                if diff.seconds < 3600:
                    time_str = f"{diff.seconds // 60} mins ago"
                elif diff.days == 0:
                    time_str = f"{diff.seconds // 3600} hours ago"
                else:
                    time_str = f"{diff.days} days ago"

                activity.append({
                    "user": name,
                    "action": f"marked {entry['status']}",
                    "time": time_str,
                    "initial": name[0],
                    "color": "bg-blue-100 text-blue-600" if entry["status"] == "Present"
                             else "bg-rose-100 text-rose-600"
                })

    return activity