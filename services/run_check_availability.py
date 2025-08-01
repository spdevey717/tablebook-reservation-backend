import httpx
from config.log_utils import setup_logger

logger = setup_logger()

async def check_availability(url: str) -> bool:
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{config.NEO_API_URL}/auth/signin",
                json={
                    "email": email,
                    "password": password
                },
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            return response.status_code == 200
    except httpx.HTTPError as e:
        logger.error(f"Error checking availability: {e}")
        return False