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
from services.run_check_availability import get_company_info, get_availability_service, get_available_slots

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

@app.on_event("startup")
async def start_scheduler():
    company_info = await get_company_info()
    services = await get_availability_service()
    slots = await get_available_slots(date="2025-08-04", adults=2, occasion_id=services["items"][0]["id"])

    print(f"company_info: {company_info}")
    print(f"services: {services}")
    print(f"slots: {slots}")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000) 