from fastapi import APIRouter, Request

from config.database import get_database
from controllers.webhooks import check_availability, add_order, remove_order, update_order, get_call_history

router = APIRouter(
    prefix="/orders",
    tags=["orders"],
)

@router.get("/health")
async def orders_health():
    return {"message": "Orders service is running"}

@router.get("/all_orders")
async def orders_webhook():
    return {"message": "Orders webhook received"}

