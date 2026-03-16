from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import os

from app.database import engine, Base
from app.models import models
from app.api import ingest_routes
from app.api import quiz_routes

app = FastAPI(title="Peblo Quiz Engine")

Base.metadata.create_all(bind=engine)

app.include_router(ingest_routes.router, prefix="/api")
app.include_router(quiz_routes.router, prefix="/api")

# Serve static files for frontend
static_dir = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(static_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/", response_class=HTMLResponse)
@app.get("/{catchall:path}", response_class=HTMLResponse)
def root(catchall: str = None):
    with open(os.path.join(static_dir, "index.html"), "r", encoding="utf-8") as f:
        return f.read()