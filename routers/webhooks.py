from fastapi import APIRouter, Request, Query
from typing import Optional

from config.database import get_database
from controllers.webhooks import check_availability, add_order, remove_order, update_order, get_call_history, get_all_availability, get_availability_by_date, get_availability_runtime

router = APIRouter(
    prefix="/webhooks",
    tags=["webhooks"],
)

@router.get("/health")
async def webhook_health():
    return {"message": "Webhook service is running"}

@router.post("/check_availability")
async def webhook_check_availability(request: Request):
    data = await request.json()
    print(f"Data type: {type(data)}")

    # FIX: Don't overwrite `request`
    call = data.get("call", {})
    agent_id = call.get("agent_id", "")
    args = data.get("args", {})

    # Extract parameters according to the new JSON schema
    date = args.get("date")
    time = args.get("time")
    party_size = args.get("party_size")
    occasion = args.get("occasion", "main_dining")  # Default to main_dining
    area = args.get("area")  # Optional sub-area

    print(f"Agent Id: {agent_id}")
    print(f"Date: {date}")
    print(f"Time: {time}")
    print(f"Party Size: {party_size}")
    print(f"Occasion: {occasion}")
    print(f"Area: {area}")

    result = await check_availability(agent_id, date, time, party_size, occasion, area)
    return {
        "message": "Check availability", 
        "result": result,
        "params": {
            "agent_id": agent_id, 
            "date": date, 
            "time": time, 
            "party_size": party_size,
            "occasion": occasion,
            "area": area
        }
    }
@router.post("/add_order")
async def add_order_route(request: Request):
    data = await request.json()
    call = data.get("call", {})
    args = data.get("args", {})

    return await add_order(
        agent_id=call.get("agent_id", ""),
        order_date=args.get("date"),
        order_time=args.get("time"),
        party_size=args.get("party_size"),
        db=get_database()
    )

@router.post("/remove_order")
async def remove_order_route(request: Request):
    data = await request.json()
    call = data.get("call", {})
    args = data.get("args", {})

    agent_id = call.get("agent_id", "")
    order_date = args.get("date")
    order_time = args.get("time")

    if not all([agent_id, order_date, order_time]):
        return {"status": "error", "message": "Missing required fields"}

    result = await remove_order(
        agent_id=agent_id,
        order_date=order_date,
        order_time=order_time,
        db=get_database()
    )

    if result:
        return {"status": "removed", "order": result}

@router.post("/update_order")
async def update_order_route(request: Request):
    data = await request.json()
    call = data.get("call", {})
    args = data.get("args", {})

    agent_id = call.get("agent_id", "")
    order_date = args.get("date")
    order_time = args.get("time")
    party_size = args.get("party_size")

    if not all([agent_id, order_date, order_time, party_size]):
        return {"status": "error", "message": "Missing required fields"}

    result = await update_order(
        agent_id=agent_id,
        order_date=order_date,
        order_time=order_time,
        party_size=party_size,
        db=get_database()
    )

    if result:
        return {"status": "updated", "order": result}

@router.get("/availability")
async def get_availability_route():
    """
    DEPRECATED: Get all availability data from database
    This endpoint is deprecated. Use /availability/{date} for runtime availability checking.
    """
    return {
        "message": "This endpoint is deprecated. Use /availability/{date} for runtime availability checking.",
        "status": "deprecated"
    }

@router.get("/availability/{date}")
async def get_availability_by_date_route(
    date: str,
    adults: Optional[int] = Query(default=2, description="Number of adults"),
    occasion_id: Optional[str] = Query(default=None, description="Occasion ID")
):
    """
    Get availability data for a specific date using runtime API calls
    """
    return await get_availability_runtime(date=date, adults=adults, occasion_id=occasion_id)
