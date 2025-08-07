from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

import uvicorn
import logging

from dotenv import load_dotenv

from routers import webhooks, slots
from middleware.logger import LoggerMiddleware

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
app.include_router(slots.router)

app.add_middleware(LoggerMiddleware)

# Optionally: Custom exception handler
@app.exception_handler(Exception)
async def generic_exception_handler(request, exc):
    logging.error(f"Unexpected error: {exc}")
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})

# Availability checking is now done runtime via API endpoints
# No scheduled jobs needed

# No scheduler events needed - availability checking is now runtime

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000) 