from fastapi import APIRouter, Request

from config.database import get_database
from controllers.webhooks import check_availability, add_order, remove_order, update_order, get_call_history, get_all_availability, get_availability_by_date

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

    order_date = args.get("date")
    order_time = args.get("time")
    party_size = args.get("party_size")

    print(f"Agent Id: {agent_id}")
    print(f"Order date: {order_date}")
    print(f"Order time: {order_time}")
    print(f"Party Size: {party_size}")

    result = await check_availability(agent_id, order_date, order_time, party_size, db=get_database())
    return {
        "message": "Check availability", 
        "result": result,
        "params": {
            "agent_id": agent_id, 
            "order_date": order_date, 
            "order_time": order_time, 
            "party_size": party_size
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
    Get all availability data
    """
    db = get_database()
    return await get_all_availability(db)

@router.get("/availability/{date}")
async def get_availability_by_date_route(date: str):
    """
    Get availability data for a specific date
    """
    db = get_database()
    return await get_availability_by_date(db, date)
