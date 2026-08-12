from pathlib import Path
import sys

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import settings
from app.api import pages, chat

app = FastAPI(title=settings.app_name, debug=settings.debug)

BASE_DIR = Path(__file__).resolve().parent

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
app.include_router(pages.router)
app.include_router(chat.router)


@app.get("/health")
def health_check():
    return {"status": "ok", "app": settings.app_name}