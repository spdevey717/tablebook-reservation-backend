from fastapi import APIRouter, Query, HTTPException
from typing import Optional
from services.slots_service import get_occasions, get_areas, get_available_slots

router = APIRouter(
    prefix="/slots",
    tags=["slots"],
)

@router.get("/health")
async def slots_health():
    return {"message": "Slots service is running"}

@router.get("/test")
async def slots_test():
    """Test endpoint to check if the router is working"""
    return {"message": "Slots test endpoint working", "status": "ok"}

@router.get("/occasions")
async def get_occasions_endpoint(
    site_id: str = Query(..., description="Site ID to retrieve occasions for")
):
    try:
        result = await get_occasions(site_id)
        if result is None:
            raise HTTPException(status_code=500, detail="Failed to fetch occasions from external API")
        return result
    except Exception as e:
        # Log the full error for debugging
        import logging
        logging.error(f"Error in occasions endpoint: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/areas")
async def get_areas_endpoint(
    site_id: str = Query(..., description="Site ID"),
    occasion_id: str = Query(..., description="Occasion ID"),
    datetime: str = Query(..., description="Date and time in format YYYY-MM-DD HH:MM"),
    party_size: int = Query(..., description="Number of adults (party size)")
):
    try:
        result = await get_areas(site_id, occasion_id, datetime, party_size)
        if result is None:
            raise HTTPException(status_code=500, detail="Failed to fetch areas from external API")
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/timeslots")
async def get_timeslots_endpoint(
    site_id: str = Query(..., description="Site ID"),
    occasion_id: str = Query(..., description="Occasion ID"),
    date: str = Query(..., description="Date in format YYYY-MM-DD"),
    party_size: int = Query(..., description="Number of adults (party size)")
):
    try:
        result = await get_available_slots(site_id, occasion_id, date, party_size)
        if result is None:
            raise HTTPException(status_code=500, detail="Failed to fetch timeslots from external API")
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}") 