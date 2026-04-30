import asyncio
import os
from datetime import datetime, timedelta
import random
import aiomysql
from dotenv import load_dotenv

load_dotenv()

# ---------- SAFE ENV HANDLING ----------
def get_env(key, default=None, required=False):
    value = os.getenv(key, default)
    if required and (value is None or str(value).strip() == ""):
        raise ValueError(f"Missing environment variable: {key}")
    return value

MYSQL_HOST = get_env("MYSQL_HOST", "localhost")
port_value = os.getenv("MYSQL_PORT")
MYSQL_PORT = int(port_value) if port_value and port_value.strip() else 3306
MYSQL_USER = get_env("MYSQL_USER", required=True)
MYSQL_PASSWORD = get_env("MYSQL_PASSWORD", required=True)
MYSQL_DB = get_env("MYSQL_DB", "hrms_lite")

# ---------- MAIN SEED FUNCTION ----------
async def seed_data():
    print("\n🔌 Connecting to MySQL...")
    print("HOST:", MYSQL_HOST)
    print("PORT:", MYSQL_PORT)
    print("USER:", MYSQL_USER)
    print("DB:", MYSQL_DB)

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
        print("\n👨‍💼 Seeding Employees...")
        await cursor.execute("TRUNCATE TABLE employees")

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
        print("\n📅 Seeding Attendance...")
        await cursor.execute("TRUNCATE TABLE attendance")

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
        print("\n🔔 Seeding Notifications...")
        await cursor.execute("TRUNCATE TABLE notifications")

        notifications = [
            ("New Employee Onboarded", "Rishav Kumar added to Engineering", "success", 0, datetime.now()),
            ("Attendance Updated", "Daily attendance recorded", "info", 0, datetime.now()),
            ("System Update", "HRMS Lite v1.0 deployed", "info", 1, datetime.now() - timedelta(days=1)),
        ]

        await cursor.executemany("""
            INSERT INTO notifications (title, message, type, is_read, created_at)
            VALUES (%s, %s, %s, %s, %s)
        """, notifications)

        print(f"✓ Inserted {len(notifications)} notifications")

    conn.close()
    print("\n✅ Database seeded successfully!")

# ---------- RUN ----------
if __name__ == "__main__":
    asyncio.run(seed_data())
