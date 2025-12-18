from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.services.scheduler import scheduler
from app.routers import reminders

@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.start()
    yield
    scheduler.shutdown()

app = FastAPI(
    title="Scheduled Reminder Notification System",
    lifespan=lifespan
)

app.include_router(reminders.router)
