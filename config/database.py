from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

import os

load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")

client = AsyncIOMotorClient(DB_HOST)
db = client[DB_NAME]

def get_database():
    return db 