import os
import ssl
import aiomysql
from dotenv import load_dotenv

# Load environment variables (works locally; Railway uses its own env system)
load_dotenv()

# Environment variables
MYSQL_HOST = os.getenv("MYSQL_HOST")
port_value = os.getenv("MYSQL_PORT")
MYSQL_PORT = int(port_value) if port_value and port_value.strip() else 3306

MYSQL_USER = os.getenv("MYSQL_USER")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD")
MYSQL_DB = os.getenv("MYSQL_DB")

# Global connection pool
pool = None

async def init_db():
    global pool
    if pool is None:
        # SSL context (important for Railway MySQL)
        ssl_ctx = ssl.create_default_context()

        pool = await aiomysql.create_pool(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            db=MYSQL_DB,
            autocommit=True,
            minsize=1,
            maxsize=10,
            ssl=ssl_ctx  # Remove this line only if SSL causes issues
        )

async def get_database():
    return pool

async def close_db():
    global pool
    if pool:
        pool.close()
        await pool.wait_closed()
        pool = None
