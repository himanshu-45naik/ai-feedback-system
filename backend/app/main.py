from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from . import models  # noqa: F401  (registers tables on Base before create_all)
from .api import reviews
from .config import FRONTEND_DIR, SERVE_FRONTEND
from .db import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI-Feedback-System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(reviews.router)


@app.get("/health")
def health():
    return {"status": "ok"}


# Local dev: serve the dashboards from the same origin as the API, so one
# process and one port run the whole app. Mounted last so API routes win.
if SERVE_FRONTEND and FRONTEND_DIR.is_dir():
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
