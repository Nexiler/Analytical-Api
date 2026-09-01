from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.db.session import init_db
from api.events import router as events_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # before app startup
    init_db()
    yield
    # cleanup here


app = FastAPI(lifespan=lifespan)

app.include_router(events_router, prefix="/api/events")


@app.get("/")
def read_root():
    return {"Hello": "World Man whats going on"}


@app.get("/healthz")
def read_api_health():
    return {"status": "ok"}
