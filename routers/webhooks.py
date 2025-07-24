from fastapi import APIRouter, Request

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
async def check_availability(request: Request):
    print("/* --------------------------- Check Availability ------------------------------ */")
    print(f"{await request.json()}")
    return {"message": "Check availability", "request": await request.json()}