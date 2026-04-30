from fastapi import APIRouter, HTTPException
from typing import List
from ..database import get_database
from datetime import datetime
import aiomysql

router = APIRouter()

@router.get("/", response_model=List[dict])
async def get_notifications():
    pool = await get_database()

    async with pool.acquire() as conn:
        async with conn.cursor(aiomysql.DictCursor) as cursor:
            await cursor.execute(
                "SELECT * FROM notifications ORDER BY created_at DESC LIMIT 100"
            )
            return await cursor.fetchall()


@router.get("/unread/count")
async def get_unread_count():
    pool = await get_database()

    async with pool.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute(
                "SELECT COUNT(*) FROM notifications WHERE is_read=0"
            )
            count = await cursor.fetchone()

    return {"count": count[0]}


@router.put("/{id}/read")
async def mark_as_read(id: int):
    pool = await get_database()

    async with pool.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute(
                "UPDATE notifications SET is_read=1 WHERE id=%s",
                (id,)
            )

            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Not found")

    return {"message": "Marked as read"}


@router.put("/read-all")
async def mark_all():
    pool = await get_database()

    async with pool.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute(
                "UPDATE notifications SET is_read=1 WHERE is_read=0"
            )

    return {"message": "All marked as read"}


async def create_notification(title: str, message: str, n_type: str = "info"):
    pool = await get_database()

    async with pool.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute("""
                INSERT INTO notifications (title, message, type, is_read, created_at)
                VALUES (%s, %s, %s, %s, %s)
            """, (title, message, n_type, 0, datetime.now()))