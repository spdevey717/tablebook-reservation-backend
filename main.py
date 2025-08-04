from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

import uvicorn
import logging

from dotenv import load_dotenv

from routers import webhooks
from middleware.logger import LoggerMiddleware
from config.env_config import Config

# Load .env file
load_dotenv()

app = FastAPI(
    title="Tablebook.me Middleware",
    description="Middleware service for Tablebook.me",
    version="0.1.0",
    contact={
        "name": "Tablebook.me",
        "url": "https://tablebook.me",
        "email": "akari.hiroshi@tablebook.me",
    },
)
scheduler = AsyncIOScheduler()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(webhooks.router)

app.add_middleware(LoggerMiddleware)

# Optionally: Custom exception handler
@app.exception_handler(Exception)
async def generic_exception_handler(request, exc):
    logging.error(f"Unexpected error: {exc}")
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})

# Schedule Jobs
async def run_check_availability():
    logger.info("🕐 Scheduled job: Checking availability")
    try:
        company_info = await get_company_info()
        services = await get_availability_service()
        slots = await get_available_slots(date="2025-08-04", adults=2, occasion_id=services["items"][1]["id"])

        
        db=get_database()
        print(f"company_info: {company_info}")
        print(f"services: {services}")
        print(f"slots: {slots}")
    except Exception as e:
        logger.error(f"Error occurred while checking availability: {e}")

@app.on_event("startup")
async def start_scheduler():
    scheduler.add_job(run_check_availability, CronTrigger(minute="*/30"))
    scheduler.start()

@app.on_event("shutdown")
async def shutdown_scheduler():
    scheduler.shutdown()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000) 