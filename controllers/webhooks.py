from motor.motor_asyncio import AsyncIOMotorDatabase
from services.slots_service import get_available_slots, get_occasions

async def check_availability(agent_id: str, date: str, time: str, party_size: int, occasion: str = "main_dining", area: str = None):
    """
    Check availability for a specific date, time, party size, and occasion using the slots service.
    Based on the frontend availability logic.
    """
    try:
        # Site ID from the frontend
        SITE_ID = "b4af62b5-f15c-48a5-8bd5-18ff5747e2bf"
        
        # Map occasion names to occasion IDs
        occasion_mapping = {
            "outside_dining": "Alfresco Dining ", 
            "main_dining": "Book a Table for Food",
            "dog_friendly": "Doggy Dining"
        }
        
        # Get the occasion ID - for now, we'll use the first available occasion
        # In a real implementation, you might want to fetch occasions and map them properly
        occasions = await get_occasions(SITE_ID)
        if not occasions or not occasions.get("items"):
            return {
                "available": False,
                "error": "Could not fetch occasions",
                "message": "Unable to determine dining type"
            }
        
        # Use the first occasion as default, or find the matching one
        occasion_id = occasions["items"][0]["id"]
        if occasion in occasion_mapping:
            # Try to find the matching occasion
            for occ in occasions["items"]:
                if occ.get("name", "").lower() == occasion_mapping[occasion].lower():
                    occasion_id = occ["id"]
                    break
        
        print(f"Selected Occation_id: {occasion_id}")
        
        # Get available slots for the date
        slots_data = await get_available_slots(SITE_ID, occasion_id, date, party_size)
        
        if not slots_data or "dates" not in slots_data:
            return {
                "available": False,
                "error": "No availability data received",
                "message": "Unable to check availability"
            }
        
        # Find the specific date and time slots
        target_time = time
        current_slot = None
        previous_available_slot = None
        next_available_slot = None
        
        # Helper function to check if a time slot is available
        def is_slot_available(time_info, area_id=None):
            can_enquire = time_info.get('canEnquire', False)
            is_closed = time_info.get('isClosed', False)
            
            if time_info.get('slotAvailability'):
                # Real API structure with slotAvailability array
                if area_id:
                    for slot in time_info['slotAvailability']:
                        if slot.get('areaId') == area_id:
                            return slot.get('available', False) and not is_closed and can_enquire
                    return False
                else:
                    # No specific area requested, check if any area is available
                    return any(slot.get('available', False) for slot in time_info['slotAvailability']) and not is_closed and can_enquire
            elif isinstance(time_info.get('available'), list):
                # Mock data structure with available array
                if area_id:
                    # For mock data, we'll assume area index 0 for now
                    area_index = 0  # Default to first area
                    if len(time_info['available']) > area_index:
                        return time_info['available'][area_index] and not is_closed and can_enquire
                    return False
                else:
                    # No specific area requested, check if any area is available
                    return any(time_info['available']) and not is_closed and can_enquire
            else:
                # Fallback to general availability
                return not is_closed and can_enquire
        
        # Helper function to create slot info
        def create_slot_info(time_info, slot_time):
            can_enquire = time_info.get('canEnquire', False)
            is_closed = time_info.get('isClosed', False)
            area_availability = None
            
            if area:
                if time_info.get('slotAvailability'):
                    for slot in time_info['slotAvailability']:
                        if slot.get('areaId') == area:
                            area_availability = {
                                "area_id": area,
                                "available": slot.get('available', False),
                                "can_enquire": slot.get('canEnquire', False)
                            }
                            break
                elif isinstance(time_info.get('available'), list):
                    area_index = 0
                    if len(time_info['available']) > area_index:
                        area_availability = {
                            "area_id": area,
                            "available": time_info['available'][area_index],
                            "can_enquire": can_enquire
                        }
            
            return {
                "time": slot_time,
                "available": is_slot_available(time_info, area),
                "can_enquire": can_enquire,
                "is_closed": is_closed,
                "area_availability": area_availability
            }
        
        # Find the target date and process all time slots
        target_date_found = False
        all_times = []
        
        for date_info in slots_data['dates']:
            if date_info['date'].startswith(date):  # Match the date
                target_date_found = True
                all_times = date_info['times']
                break
        
        if not target_date_found:
            return {
                "available": False,
                "error": "Date not found",
                "message": f"Date {date} not available",
                "time": target_time,
                "date": date,
                "party_size": party_size,
                "occasion": occasion
            }
        
        # Find the current slot and collect all available slots
        available_slots = []
        current_slot_index = -1
        
        for i, time_info in enumerate(all_times):
            slot_time = time_info['time']
            # Handle different time formats (with/without seconds)
            if slot_time == target_time or slot_time == f"{target_time}:00" or slot_time == target_time.replace(":00", ""):
                current_slot_index = i
                current_slot = create_slot_info(time_info, target_time)
            
            # Check if this slot is available
            if is_slot_available(time_info, area):
                available_slots.append((i, slot_time, time_info))
        
        # If current slot not found
        if current_slot_index == -1:
            return {
                "available": False,
                "error": "Time slot not found",
                "message": f"Time {target_time} not found for {date}",
                "time": target_time,
                "date": date,
                "party_size": party_size,
                "occasion": occasion
            }
        
        # Find nearest available slots before and after
        for slot_index, slot_time, time_info in available_slots:
            if slot_index < current_slot_index:
                # This is a slot before the current time
                if previous_available_slot is None or slot_index > previous_available_slot[0]:
                    previous_available_slot = (slot_index, slot_time, time_info)
            elif slot_index > current_slot_index:
                # This is a slot after the current time
                if next_available_slot is None or slot_index < next_available_slot[0]:
                    next_available_slot = (slot_index, slot_time, time_info)
        
        # Prepare response
        response = {
            "current_slot": current_slot,
            "available": current_slot["available"],
            "time": target_time,
            "date": date,
            "party_size": party_size,
            "occasion": occasion,
            "occasion_id": occasion_id,
            "area": area,
            "message": "Available" if current_slot["available"] else "Not available"
        }
        
        # Add previous available slot if found
        if previous_available_slot:
            response["previous_available_slot"] = create_slot_info(previous_available_slot[2], previous_available_slot[1])
        
        # Add next available slot if found
        if next_available_slot:
            response["next_available_slot"] = create_slot_info(next_available_slot[2], next_available_slot[1])
        
        return response
        
    except Exception as e:
        return {
            "available": False,
            "error": f"Error checking availability: {str(e)}",
            "message": "An error occurred while checking availability"
        }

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
