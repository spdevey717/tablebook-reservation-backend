from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

import uvicorn
import logging

from dotenv import load_dotenv

from routers import webhooks
from middleware.logger import LoggerMiddleware
from config.env_config import Config
from controllers.webhooks import get_availability_runtime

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
async def test_runtime_availability():
    # Test the new runtime availability function
    result = await get_availability_runtime(date="2025-08-04", adults=2)
    print(f"Runtime availability result: {result}")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000) 