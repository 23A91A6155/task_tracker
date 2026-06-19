import os
import logging

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.database.models import Base
from src.database.session import get_engine, get_session_local
from src.database.repository import UserRepository, ProjectRepository
from src.core.security import hash_password
from src.api import auth, projects, tasks

logger = logging.getLogger(__name__)

app = FastAPI(title="Project Management API", version="1.0.0")

app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(tasks.router)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


def seed_data():
    SessionLocal = get_session_local()
    db = SessionLocal()
    try:
        user_repo = UserRepository(db)
        if not user_repo.get_by_email("test@example.com"):
            user = user_repo.create(
                email="test@example.com",
                hashed_password=hash_password("password123"),
            )
            project_repo = ProjectRepository(db)
            project_repo.create(
                name="Default Project",
                description="A seed project for testing",
                owner_id=user.id,
            )
            logger.info("Seed data created successfully")
    finally:
        db.close()


@app.on_event("startup")
def on_startup():
    engine = get_engine()
    Base.metadata.create_all(bind=engine)
    seed_data()


@app.get("/health")
def health_check():
    return {"status": "healthy"}
