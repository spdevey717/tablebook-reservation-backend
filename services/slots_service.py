import httpx
from typing import Optional, Dict, Any
from config.env_config import config
from config.log_utils import setup_logger
from config.consts import LIVERES_API

logger = setup_logger()

def get_mock_occasions() -> Dict[str, Any]:
    """Return mock occasions data for testing when API is unavailable"""
    return {
        "items": [
            {
                "id": "bcefa404-3bd7-4302-933a-7c9f44781353",
                "name": "Alfresco Dining",
                "description": "Guarantee a table outside with one of our bookable outside dining tables, if the weather is to turn on the day we will try our best to accomodate you inside. If you are running late, tables will be held for no longer than 15 minutes. The largest table bookable for our outside space is for 6 people.",
                "minimumAllowableCovers": None,
                "maximumAllowableCovers": 6,
                "earliestBookableDate": "2025-08-07T00:00:00",
                "latestBookableDate": None,
                "schedule": {
                    "scheduleEvents": [
                        {
                            "startDate": "2025-05-12T00:00:00",
                            "endDate": "2025-05-12T23:59:00",
                            "recurrenceRule": "RRULE:FREQ=DAILY;UNTIL=20250930T000000Z;INTERVAL=1;BYDAY=SU,MO,TU,WE,TH,FR,SA",
                            "excludedDates": []
                        }
                    ],
                    "enabled": True
                },
                "isDefault": False,
                "widgetChannel": True
            },
            {
                "id": "0c86aec3-80ac-49fb-b1ac-bd9674b5e237",
                "name": "Book a Table for Food",
                "description": "Main Restaurant Dining",
                "minimumAllowableCovers": None,
                "maximumAllowableCovers": None,
                "earliestBookableDate": None,
                "latestBookableDate": None,
                "schedule": {
                    "scheduleEvents": [
                        {
                            "startDate": "2023-06-22T00:00:00",
                            "endDate": "2023-06-22T23:59:00",
                            "recurrenceRule": "RRULE:FREQ=DAILY;UNTIL=20281122T000000Z;BYDAY=SU,MO,TU,WE,TH,FR,SA",
                            "excludedDates": []
                        }
                    ],
                    "enabled": True
                },
                "isDefault": False,
                "widgetChannel": True
            },
            {
                "id": "a3981b14-7a56-41ef-8f1b-60aef9e43ad9",
                "name": "Doggy Dining",
                "description": "Dine with your dog",
                "minimumAllowableCovers": 1,
                "maximumAllowableCovers": 20,
                "earliestBookableDate": None,
                "latestBookableDate": "2026-02-07T00:00:00",
                "schedule": {
                    "scheduleEvents": [
                        {
                            "startDate": "2021-12-31T11:00:00",
                            "endDate": "2021-12-31T23:59:00",
                            "recurrenceRule": "RRULE:FREQ=DAILY;UNTIL=20500101T000000Z;BYDAY=SU,MO,TU,WE,TH,FR,SA",
                            "excludedDates": []
                        }
                    ],
                    "enabled": True
                },
                "isDefault": False,
                "widgetChannel": True
            }
        ]
    }

def get_mock_areas() -> Dict[str, Any]:
    """Return mock areas data for testing when API is unavailable"""
    return {
        "items": [
            {
                "id": "bd291998-3ea3-4f0a-8e1e-ae556551fbb3",
                "internalName": "Dining Area",
                "displayName": "Dining Area",
                "description": "Book a table for food",
                "isAvailable": True,
                "isDefault": True,
                "isLinked": True
            },
            {
                "id": "88a3ae95-35cf-4964-941a-e2b2807a2e06",
                "internalName": "Outside",
                "displayName": "Outside",
                "description": "Reserve a table for our outside dining space. This table will be allocated to outside and would not be guaranteed if we can accommodate you inside on the day if the weather can change. This area offers table service and will be based under our pergola. This area is non smoking",
                "isAvailable": True,
                "isDefault": False,
                "isLinked": True
            }
        ],
        "areaSelectionIsRequired": True,
        "areaAlwaysShowsOnWidget": True
    }

def get_mock_timeslots() -> Dict[str, Any]:
    """Return mock timeslots data for testing when API is unavailable"""
    return {
        "dates": [
            {
                "date": "2025-08-07T00:00:00",
                "times": [
                    {
                        "time": "12:00:00", 
                        "canEnquire": True, 
                        "isClosed": False,
                        "available": [True, False, True]  # [Area1, Area2, Area3]
                    },
                    {
                        "time": "12:15:00", 
                        "canEnquire": True, 
                        "isClosed": False,
                        "available": [True, True, False]
                    },
                    {
                        "time": "12:30:00", 
                        "canEnquire": True, 
                        "isClosed": False,
                        "available": [False, True, True]
                    },
                    {
                        "time": "12:45:00", 
                        "canEnquire": True, 
                        "isClosed": False,
                        "available": [True, True, True]
                    },
                    {
                        "time": "13:00:00", 
                        "canEnquire": True, 
                        "isClosed": False,
                        "available": [False, False, True]
                    },
                    {
                        "time": "13:15:00", 
                        "canEnquire": True, 
                        "isClosed": False,
                        "available": [True, False, False]
                    },
                    {
                        "time": "13:30:00", 
                        "canEnquire": True, 
                        "isClosed": False,
                        "available": [True, True, True]
                    },
                    {
                        "time": "13:45:00", 
                        "canEnquire": True, 
                        "isClosed": False,
                        "available": [False, True, False]
                    },
                    {
                        "time": "14:00:00", 
                        "canEnquire": True, 
                        "isClosed": False,
                        "available": [True, False, True]
                    },
                    {
                        "time": "18:00:00", 
                        "canEnquire": True, 
                        "isClosed": False,
                        "available": [True, True, True]
                    },
                    {
                        "time": "18:15:00", 
                        "canEnquire": True, 
                        "isClosed": False,
                        "available": [False, True, True]
                    },
                    {
                        "time": "18:30:00", 
                        "canEnquire": True, 
                        "isClosed": False,
                        "available": [True, False, True]
                    },
                    {
                        "time": "18:45:00", 
                        "canEnquire": True, 
                        "isClosed": False,
                        "available": [True, True, False]
                    },
                    {
                        "time": "19:00:00", 
                        "canEnquire": True, 
                        "isClosed": False,
                        "available": [False, True, True]
                    },
                    {
                        "time": "19:15:00", 
                        "canEnquire": True, 
                        "isClosed": False,
                        "available": [True, False, True]
                    },
                    {
                        "time": "19:30:00", 
                        "canEnquire": True, 
                        "isClosed": False,
                        "available": [True, True, True]
                    },
                    {
                        "time": "19:45:00", 
                        "canEnquire": True, 
                        "isClosed": False,
                        "available": [False, True, False]
                    },
                    {
                        "time": "20:00:00", 
                        "canEnquire": True, 
                        "isClosed": False,
                        "available": [True, False, True]
                    },
                    {
                        "time": "20:15:00", 
                        "canEnquire": True, 
                        "isClosed": False,
                        "available": [True, True, True]
                    },
                    {
                        "time": "20:30:00", 
                        "canEnquire": True, 
                        "isClosed": False,
                        "available": [False, True, True]
                    },
                    {
                        "time": "20:45:00", 
                        "canEnquire": True, 
                        "isClosed": False,
                        "available": [True, False, True]
                    }
                ]
            }
        ]
    }

async def get_occasions(site_id: str) -> Optional[Dict[str, Any]]:
    """
    Retrieve occasions list using the site id
    """
    # Check if we should use mock data
    use_mock = getattr(config, 'USE_MOCK_SLOTS_DATA', False)
    if use_mock:
        logger.info("Using mock occasions data")
        return get_mock_occasions()
    
    url = f"{LIVERES_API}/sites/{site_id}/occasions/availability"
    logger.info(f"Fetching occasions from: {url}")
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                url,
                headers={"Content-Type": "application/json"}
            )
            logger.info(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"Successfully fetched {len(data.get('items', []))} occasions")
                return data
            else:
                logger.error(f"HTTP {response.status_code}: {response.text}")
                return None
                
    except httpx.TimeoutException as e:
        logger.error(f"Timeout error fetching occasions for site {site_id}: {e}")
        logger.info("Using mock data as fallback")
        return get_mock_occasions()
    except httpx.HTTPError as e:
        logger.error(f"HTTP error fetching occasions for site {site_id}: {e}")
        logger.info("Using mock data as fallback")
        return get_mock_occasions()
    except Exception as e:
        logger.error(f"Unexpected error fetching occasions for site {site_id}: {e}")
        logger.info("Using mock data as fallback")
        return get_mock_occasions()

async def get_areas(site_id: str, occasion_id: str, datetime: str, party_size: int) -> Optional[Dict[str, Any]]:
    """
    Retrieve areas list using site id, occasion id, datetime, and party size
    """
    # URL encode the datetime parameter
    import urllib.parse
    encoded_datetime = urllib.parse.quote(datetime)
    
    url = f"{LIVERES_API}/sites/{site_id}/occasions/{occasion_id}/areas/availability?dateTime={encoded_datetime}&adultCovers={party_size}&childCovers=0"
    logger.info(f"Fetching areas from: {url}")
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                url,
                headers={"Content-Type": "application/json"}
            )
            logger.info(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"Successfully fetched {len(data.get('items', []))} areas")
                return data
            else:
                logger.error(f"HTTP {response.status_code}: {response.text}")
                return None
                
    except httpx.TimeoutException as e:
        logger.error(f"Timeout error fetching areas for site {site_id}, occasion {occasion_id}: {e}")
        logger.info("Using mock data as fallback")
        return get_mock_areas()
    except httpx.HTTPError as e:
        logger.error(f"HTTP error fetching areas for site {site_id}, occasion {occasion_id}: {e}")
        logger.info("Using mock data as fallback")
        return get_mock_areas()
    except Exception as e:
        logger.error(f"Unexpected error fetching areas for site {site_id}, occasion {occasion_id}: {e}")
        logger.info("Using mock data as fallback")
        return get_mock_areas()

async def get_available_slots(site_id: str, occasion_id: str, date: str, party_size: int) -> Optional[Dict[str, Any]]:
    """
    Retrieve available timeslots using site id, occasion id, date, and party size
    """
    url = f"{LIVERES_API}/sites/{site_id}/area/slots?Dates={date}&SiteId={site_id}&adults={party_size}&children=0&occasionId={occasion_id}"
    logger.info(f"Fetching timeslots from: {url}")
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                url,
                headers={"Content-Type": "application/json"}
            )
            logger.info(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                dates = data.get('dates', [])
                if dates:
                    times = dates[0].get('times', [])
                    logger.info(f"Successfully fetched {len(times)} timeslots")
                else:
                    logger.info("No timeslots available")
                return data
            else:
                logger.error(f"HTTP {response.status_code}: {response.text}")
                return None
                
    except httpx.TimeoutException as e:
        logger.error(f"Timeout error fetching slots for site {site_id}, occasion {occasion_id}: {e}")
        logger.info("Using mock data as fallback")
        return get_mock_timeslots()
    except httpx.HTTPError as e:
        logger.error(f"HTTP error fetching slots for site {site_id}, occasion {occasion_id}: {e}")
        logger.info("Using mock data as fallback")
        return get_mock_timeslots()
    except Exception as e:
        logger.error(f"Unexpected error fetching slots for site {site_id}, occasion {occasion_id}: {e}")
        logger.info("Using mock data as fallback")
        return get_mock_timeslots() 