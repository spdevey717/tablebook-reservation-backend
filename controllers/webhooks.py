from motor.motor_asyncio import AsyncIOMotorDatabase
from services.run_check_availability import get_available_slots, get_availability_service

async def check_availability(agent_id: str, order_date: str, order_time: str, party_size: int, db: AsyncIOMotorDatabase):
    # Check availability in slot_availability table using predefined argument names
    result = await db["slot_availability"].find_one({
        "date": order_date, 
        "time": order_time
    })
    return result

async def add_order(agent_id: str, order_date: str, order_time: str, party_size: int, db: AsyncIOMotorDatabase):
    order = {
        "agent_id": agent_id,
        "order_date": order_date,
        "order_time": order_time,
        "party_size": party_size
    }

    # Check if order already exists
    existing = await db["orders"].find_one(order)
    if existing:
        return {"status": "duplicate", "order": existing}

    await db["orders"].insert_one(order)
    await db["call_history"].insert_one({"action": "add", "order": order})
    return {"status": "added", "order": order}

async def remove_order(agent_id: str, order_date: str, order_time: str, db: AsyncIOMotorDatabase):
    query = {
        "agent_id": agent_id,
        "order_date": order_date,
        "order_time": order_time
    }

    result = await db["orders"].find_one_and_delete(query)
    if result:
        await db["call_history"].insert_one({"action": "remove", "order": result})
        return {"status": "removed", "order": result}

    return {"status": "not_found"}

async def update_order(agent_id: str, order_date: str, order_time: str, party_size: int, db: AsyncIOMotorDatabase):
    query = {
        "agent_id": agent_id,
        "order_date": order_date,
        "order_time": order_time
    }
    update = {"$set": {"party_size": party_size}}

    result = await db["orders"].find_one_and_update(query, update, return_document=True)
    if result:
        await db["call_history"].insert_one({"action": "update", "order": {**result, "party_size": party_size}})
        return {"status": "updated", "order": {**result, "party_size": party_size}}

    return {"status": "not_found"}

async def get_call_history(db: AsyncIOMotorDatabase):
    cursor = db["call_history"].find().sort("_id", -1)
    history = await cursor.to_list(length=100)
    
    # Convert ObjectId to string for JSON serialization
    for item in history:
        if "_id" in item:
            item["_id"] = str(item["_id"])
    
    return {"history": history}

async def get_all_availability(db: AsyncIOMotorDatabase):
    """
    Get all availability data from slot_availability table
    """
    cursor = db["slot_availability"].find().sort("date", 1).sort("time", 1)
    availability = await cursor.to_list(length=1000)
    
    # Convert ObjectId to string for JSON serialization
    for item in availability:
        if "_id" in item:
            item["_id"] = str(item["_id"])
    
    return {"availability": availability}

async def get_availability_by_date(db: AsyncIOMotorDatabase, date: str):
    """
    Get availability data for a specific date
    """
    cursor = db["slot_availability"].find({"date": date}).sort("time", 1)
    availability = await cursor.to_list(length=100)
    
    # Convert ObjectId to string for JSON serialization
    for item in availability:
        if "_id" in item:
            item["_id"] = str(item["_id"])
    
    return {"availability": availability}

async def get_availability_runtime(date: str, adults: int = 2, occasion_id: str = None) -> dict:
    """
    Get availability data for a specific date using runtime API calls
    """
    try:
        # If occasion_id is not provided, get it from the availability service
        if not occasion_id:
            services = await get_availability_service()
            if services and "items" in services and len(services["items"]) > 1:
                occasion_id = services["items"][1]["id"]
            else:
                return {"error": "Could not determine occasion_id"}
        
        # Get available slots from the API
        slots = await get_available_slots(date=date, adults=adults, occasion_id=occasion_id)
        
        if not slots or "dates" not in slots:
            return {"availability": [], "error": "No availability data received"}
        
        # Process the slots data
        availability_data = []
        for date_info in slots['dates']:
            date_from_api = date_info['date']
            
            for time_info in date_info['times']:
                time_str = time_info['time']
                slot_availability = time_info['slotAvailability']
                is_closed = time_info.get('isClosed', False)
                can_enquire = time_info.get('canEnquire', False)
                
                # Process each area slot
                for slot in slot_availability:
                    availability_record = {
                        "date": date_from_api.split('T')[0],  # Extract date part
                        "time": time_str,
                        "area_id": slot['areaId'],
                        "available": slot['available'],
                        "can_enquire": slot['canEnquire'],
                        "is_closed": is_closed,
                        "time_can_enquire": can_enquire,
                        "occasion_id": occasion_id
                    }
                    availability_data.append(availability_record)
        
        return {"availability": availability_data}
        
    except Exception as e:
        return {"error": f"Error fetching availability: {str(e)}"}
