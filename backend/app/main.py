from app.routers import inventory
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app import models

from app.routers import (
    requests,
    shelters,
    volunteers,
    simulation,
    priority,
    allocation,
    routing
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    print("WinterRescue AI database initialized")

    yield

    print("WinterRescue AI server stopped")


app = FastAPI(
    title="WinterRescue AI",
    description=(
        "Intelligent Cold Wave Emergency "
        "Resource Allocation System. "
        "Demonstration using simulated data only."
    ),
    version="1.0.0",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Register API routers
app.include_router(requests.router)
app.include_router(shelters.router)
app.include_router(volunteers.router)
app.include_router(simulation.router)
app.include_router(priority.router)
app.include_router(allocation.router)

@app.get("/")
def root():
    return {
        "project": "WinterRescue AI",
        "version": "1.0.0",
        "status": "running",
        "mode": "simulation"
    }


@app.get("/api/health")
def health_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))

    return {
        "status": "healthy",
        "database": "connected",
        "mode": "simulation"
    }
app.include_router(routing.router)

app.include_router(inventory.router)

from app.routers import agent
app.include_router(agent.router)

from app.routers import dashboard
app.include_router(dashboard.router)

from app.routers import benchmark
app.include_router(benchmark.router)

from app.routers import admin
app.include_router(admin.router)
