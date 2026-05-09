# from fastapi import FastAPI
# from dotenv import load_dotenv
# from routes.auth_routes import router as auth_router
# from routes.email_routes import router as email_router
# from routes.draft_routes import router as draft_router

# load_dotenv()

# app = FastAPI(title="Draftly - Gmail AI Reply Agent")

# app.include_router(auth_router)
# app.include_router(email_router)
# app.include_router(draft_router)

# @app.get("/api/health")
# def health_check():
#     return {"status": "ok", "message": "Draftly is running!"}

from fastapi import FastAPI
from dotenv import load_dotenv
from contextlib import asynccontextmanager
from apscheduler.schedulers.background import BackgroundScheduler
from routes.auth_routes import router as auth_router
from routes.email_routes import router as email_router
from routes.draft_routes import router as draft_router
from services.scheduler_service import process_new_emails
import logging

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()

@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.add_job(
        process_new_emails,
        'interval',
        seconds=60,
        id='email_checker',
        replace_existing=True
    )
    scheduler.start()
    logger.info("✅ Scheduler started — checking every 60 seconds")
    # Run once immediately on startup
    process_new_emails()
    yield
    scheduler.shutdown()
    logger.info("Scheduler stopped")

app = FastAPI(
    title="Draftly - Gmail AI Reply Agent",
    lifespan=lifespan
)

app.include_router(auth_router)
app.include_router(email_router)
app.include_router(draft_router)

@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "message": "Draftly is running!",
        "scheduler": "active - checking emails every 60 seconds"
    }