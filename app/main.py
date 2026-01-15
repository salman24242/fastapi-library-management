from fastapi import FastAPI
from .database import create_tables
from .routers import books, members, borrows, health

# Create tables
create_tables()

# Initialize FastAPI app
app = FastAPI(
    title="Library Management System API",
    description="A simple library management system built with FastAPI",
    version="1.0.0"
)

# Include routers
app.include_router(books.router)
app.include_router(members.router)
app.include_router(borrows.router)
app.include_router(health.router)


@app.get("/")
async def root():
    #Root endpoint
    return {
        "message": "Welcome to Library Management System API",
        "docs": "/docs",
        "redoc": "/redoc"
    }
