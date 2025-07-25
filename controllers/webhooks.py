from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

router = APIRouter()

async def check_availability(agent_id: str, order_date: str, order_time: str, party_size: int, db: AsyncIOMotorDatabase):
    result = await db["orders"].find_one({"agent_id": agent_id, "order_date": order_date, "order_time": order_time, "party_size":party_size})

    return result
