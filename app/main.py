from fastapi import FastAPI
from app.router import router
from app.database import init_db

app = FastAPI(title="Travel Planner API")


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}


app.include_router(router)
