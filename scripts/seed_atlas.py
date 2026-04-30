import asyncio
import os
import sys
from datetime import datetime, timedelta
import random
import aiomysql
from dotenv import load_dotenv

# Load env
load_dotenv()

MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", 3306))
MYSQL_USER = os.getenv("MYSQL_USER")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD")
MYSQL_DB = os.getenv("MYSQL_DB", "hrms_lite")

async def seed_data():
    print(f"Connecting to MySQL: {MYSQL_DB}...")

    conn = await aiomysql.connect(
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        db=MYSQL_DB,
        autocommit=True
    )

    async with conn.cursor() as cursor:

        # ------------------ EMPLOYEES ------------------
        print("Seeding Employees...")

        await cursor.execute("DELETE FROM employees")

        employees = [
            ("EMP001", "Rishav Kumar", "rishav@hrmslite.com", "Engineering"),
            ("EMP002", "Anjali Sharma", "anjali@hrmslite.com", "Design"),
            ("EMP003", "Rahul Singh", "rahul@hrmslite.com", "Marketing"),
            ("EMP004", "Priya Verma", "priya@hrmslite.com", "HR"),
        ]

        await cursor.executemany("""
            INSERT INTO employees (employee_id, full_name, email, department, created_at)
            VALUES (%s, %s, %s, %s, %s)
        """, [(e[0], e[1], e[2], e[3], datetime.now()) for e in employees])

        print(f"✓ Inserted {len(employees)} employees")


        # ------------------ ATTENDANCE ------------------
        print("Seeding Attendance (last 7 days)...")

        await cursor.execute("DELETE FROM attendance")

        today = datetime.now()
        attendance_records = []

        for i in range(7):
            date = today - timedelta(days=i)
            date_str = date.strftime("%Y-%m-%d")

            for emp in employees:
                status = random.choice(["Present", "Present", "Present", "Absent"])
                attendance_records.append((
                    emp[0],
                    date_str,
                    status,
                    datetime.now()
                ))

        await cursor.executemany("""
            INSERT INTO attendance (employee_id, date, status, marked_at)
            VALUES (%s, %s, %s, %s)
        """, attendance_records)

        print(f"✓ Inserted {len(attendance_records)} attendance records")


        # ------------------ NOTIFICATIONS ------------------
        print("Seeding Notifications...")

        await cursor.execute("DELETE FROM notifications")

        notifications = [
            ("New Employee Onboarded", "Rishav Kumar has been added to Engineering department", "success", 0, datetime.now()),
            ("Attendance Marked", "Daily attendance has been updated", "info", 0, datetime.now()),
            ("System Update", "HRMS Lite has been updated to v1.0", "info", 1, datetime.now() - timedelta(days=1)),
        ]

        await cursor.executemany("""
            INSERT INTO notifications (title, message, type, is_read, created_at)
            VALUES (%s, %s, %s, %s, %s)
        """, notifications)

        print(f"✓ Inserted {len(notifications)} notifications")

    conn.close()
    print("\n✅ Success! MySQL Database Seeded.")

if __name__ == "__main__":
    asyncio.run(seed_data())