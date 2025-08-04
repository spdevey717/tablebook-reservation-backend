from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

import uvicorn
import logging

from dotenv import load_dotenv
from datetime import datetime, timedelta
import pytz

from routers import webhooks
from middleware.logger import LoggerMiddleware
from config.env_config import Config
from config.database import get_database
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
        
        # Get database connection
        db = get_database()
        
        # Convert to UK timezone
        uk_tz = pytz.timezone('Europe/London')
        today = datetime.now(uk_tz)
        one_week_later = today + timedelta(weeks=1)
        
        logger.info(f"Processing availability from {today.strftime('%Y-%m-%d')} to {one_week_later.strftime('%Y-%m-%d')}")
        
        # Process each date in the range
        current_date = today
        while current_date <= one_week_later:
            date_str = current_date.strftime('%Y-%m-%d')
            logger.info(f"Processing slots for date: {date_str}")
            
            try:
                # Get slots for current date
                slots = await get_available_slots(
                    date=date_str, 
                    adults=2, 
                    occasion_id=services["items"][1]["id"]
                )
                
                if slots and "dates" in slots:
                    for date_info in slots['dates']:
                        date_from_api = date_info['date']
                        date_obj = datetime.fromisoformat(date_from_api.replace('T00:00:00', '')).replace(tzinfo=uk_tz)
                        
                        # Process times for this date
                        for time_info in date_info['times']:
                            time_str = time_info['time']
                            slot_availability = time_info['slotAvailability']
                            is_closed = time_info.get('isClosed', False)
                            can_enquire = time_info.get('canEnquire', False)
                            slot = slot_availability[0]
                            
                            # Create availability record for each area
                            # for slot in slot_availability:
                            availability_record = {
                                "date": date_obj.strftime('%Y-%m-%d'),
                                "time": time_str,
                                "area_id": slot['areaId'],
                                "available": slot['available'],
                                "can_enquire": slot['canEnquire'],
                                "is_closed": is_closed,
                                "time_can_enquire": can_enquire,
                                "updated_at": datetime.utcnow(),
                                "site_id": company_info.get("id") if company_info else None,
                                "occasion_id": services["items"][1]["id"] if services and "items" in services else None
                            }
                            
                            # Upsert availability record (update if exists, insert if not)
                            query = {
                                "date": availability_record["date"],
                                "time": availability_record["time"],
                                "area_id": availability_record["area_id"]
                            }
                            
                            await db["slot_availability"].update_one(
                                query,
                                {"$set": availability_record},
                                upsert=True
                            )
                            
                            logger.info(f"Updated availability for {date_str} {time_str} area {slot['areaId']}: {'Available' if slot['available'] else 'Not Available'}")
                
                else:
                    logger.warning(f"No slot data received for date: {date_str}")
                    
            except Exception as date_error:
                logger.error(f"Error processing date {date_str}: {date_error}")
                continue
            
            # Move to next date
            current_date += timedelta(days=1)
        
        logger.info("✅ Availability check completed successfully")
        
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