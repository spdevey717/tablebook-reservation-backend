from fastapi import APIRouter, Request

from config.database import get_database
from controllers.webhooks import check_availability

router = APIRouter(
    prefix="/webhooks",
    tags=["webhooks"],
)

@router.get("/health")
async def webhook_health():
    return {"message": "Webhook service is running"}

@router.get("/")
async def webhook():
    return {"message": "Webhook received"}

@router.post("/")
async def webhook(request: Request):
    return {"message": "Webhook received", "request": await request.json()}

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
    # agent_id = data.get("request")["call"]
    # order_date = data.get("order_date")
    # order_time = data.get("order_time")
    # party_size = data.get("party_size")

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