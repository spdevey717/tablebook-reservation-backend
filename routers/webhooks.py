from fastapi import APIRouter, Request

router = APIRouter(
    prefix="/webhooks",
    tags=["webhooks"],
)

@router.get("/health")
async def webhook_health():
    return {"message": "Webhook service is running"}

@router.post("/")
async def webhook(request: Request):
    return {"message": "Webhook received"}