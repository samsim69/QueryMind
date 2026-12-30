
from pathlib import Path

from fastapi import FastAPI, Depends, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from sqlalchemy import text
from sqlalchemy.orm import Session

from database.connection import get_db
from backend.routes.query import router as query_router


# Locate project directories
BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"


# Initialise FastAPI
app = FastAPI(
    title="QueryMind API",
    description="An AI-powered natural language to SQL assistant.",
    version="1.0.0"
)


# Configure frontend
app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR / "static"),
    name="static"
)

templates = Jinja2Templates(
    directory=FRONTEND_DIR / "templates"
)


# Register API routes
app.include_router(query_router)


# Home page
@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


# API health check
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# Database health check
@app.get("/db-health")
def database_health_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))

    return {
        "status": "healthy",
        "database": "connected"
    }
