from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routes import employees, attendance, notifications
from fastapi.middleware.cors import CORSMiddleware
from app.database import init_db, close_db

app = FastAPI(title="HRMS Lite API", version="1.0.0")

# ✅ TEMP FIX (best for debugging)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow everything for now
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# CORS
origins = [
    "http://localhost:5173",
    "http://localhost:5174",
    "http://localhost:5175",
    "http://localhost:5176",
    "http://localhost:5177",
    "http://localhost:5178",
    "http://localhost:5179",
    "http://localhost:3000",
]

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=origins,
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# Include Routers
app.include_router(employees.router, tags=["Employees"], prefix="/api/employees")
app.include_router(attendance.router, tags=["Attendance"], prefix="/api/attendance")
app.include_router(notifications.router, tags=["Notifications"], prefix="/api/notifications")

@app.get("/", tags=["Root"])
async def read_root():
    return {"message": "Welcome to HRMS Lite API"}



app = FastAPI()

@app.on_event("startup")
async def startup():
    await init_db()

@app.on_event("shutdown")
async def shutdown():
    await close_db()

