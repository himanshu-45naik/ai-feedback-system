from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import models  # noqa: F401  (registers tables on Base before create_all)
from .api import reviews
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
