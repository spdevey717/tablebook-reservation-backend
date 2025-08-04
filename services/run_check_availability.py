import httpx
from config.env_config import config
from config.log_utils import setup_logger
from config.consts import LIVERES_API

logger = setup_logger()

async def get_company_info() -> dict:
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{config.LIVERES_API}/sites/{config.SITE_ID}",
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            # print(response.json())
            return response.json()
    except httpx.HTTPError as e:
        logger.error(f"Error checking availability: {e}")
        return None

async def get_availability_service() -> dict:
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{config.LIVERES_API}/sites/{config.SITE_ID}/occasions/availability",
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            # print(response.json())
            return response.json()
    except httpx.HTTPError as e:
        logger.error(f"Error checking availability: {e}")
        return None

async def get_available_slots(date:str, adults:int, occasion_id:str) -> dict:
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{config.LIVERES_API}/sites/{config.SITE_ID}/area/slots?Dates={date}&SiteId={config.SITE_ID}&adults={adults}&children=0&occasionId={occasion_id}",
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            # print(response.json())
            return response.json()
    except httpx.HTTPError as e:
        logger.error(f"Error checking availability: {e}")
        return None
