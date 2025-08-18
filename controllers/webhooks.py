from motor.motor_asyncio import AsyncIOMotorDatabase
from services.slots_service import get_available_slots, get_occasions

async def check_availability(agent_id: str, date: str, time: str, party_size: int, occasion: str = "main_dining", area: str = None):
    """
    Check availability for a specific date, time, party size, and occasion using the slots service.
    Based on the frontend availability logic.
    """
    import time as time_module
    start_time = time_module.time()
    start_time_ms = int(start_time * 1000)
    
    try:
        print(f"[LOG] Starting check_availability - agent_id: {agent_id}, date: {date}, time: {time}, party_size: {party_size}, occasion: {occasion}, area: {area}")
        print(f"[PERF] Function start time: {start_time_ms}ms")
        
        # Site ID from the frontend
        SITE_ID = "b4af62b5-f15c-48a5-8bd5-18ff5747e2bf"
        # print(f"[LOG] Using SITE_ID: {SITE_ID}")
        
        # Map occasion names to occasion IDs
        occasion_mapping = {
            "outside_dining": "Alfresco Dining ", 
            "main_dining": "Book a Table for Food",
            "dog_friendly": "Doggy Dining"
        }
        # print(f"[LOG] Occasion mapping: {occasion_mapping}")
        
        # Get the occasion ID - for now, we'll use the first available occasion
        # In a real implementation, you might want to fetch occasions and map them properly
        # print(f"[LOG] Fetching occasions for site: {SITE_ID}")
        occasions_start_time = time_module.time()
        occasions_start_ms = int(occasions_start_time * 1000)
        print(f"[PERF] get_occasions API call start: {occasions_start_ms}ms")
        
        occasions = await get_occasions(SITE_ID)
        
        occasions_end_time = time_module.time()
        occasions_end_ms = int(occasions_end_time * 1000)
        occasions_duration_ms = int((occasions_end_time - occasions_start_time) * 1000)
        print(f"[PERF] get_occasions API call end: {occasions_end_ms}ms, duration: {occasions_duration_ms}ms")
        # print(f"[LOG] Occasions response: {occasions}")
        
        if not occasions or not occasions.get("items"):
            print(f"[LOG] No occasions found or invalid response")
            return {
                "available": False,
                "error": "Could not fetch occasions",
                "message": "Unable to determine dining type"
            }
        
        # Use the first occasion as default, or find the matching one
        occasion_id = occasions["items"][0]["id"]
        # print(f"[LOG] Default occasion_id: {occasion_id}")
        
        if occasion in occasion_mapping:
            # Try to find the matching occasion
            print(f"[LOG] Looking for matching occasion: {occasion}")
            for occ in occasions["items"]:
                print(f"[LOG] Checking occasion: {occ.get('name', '')} against {occasion_mapping[occasion]}")
                if occ.get("name", "").lower() == occasion_mapping[occasion].lower():
                    occasion_id = occ["id"]
                    print(f"[LOG] Found matching occasion_id: {occasion_id}")
                    break
        
        # print(f"[LOG] Final selected occasion_id: {occasion_id}")
        
        # Get available slots for the date
        # print(f"[LOG] Fetching available slots - site_id: {SITE_ID}, occasion_id: {occasion_id}, date: {date}, party_size: {party_size}")
        slots_start_time = time_module.time()
        slots_start_ms = int(slots_start_time * 1000)
        print(f"[PERF] get_available_slots API call start: {slots_start_ms}ms")
        
        slots_data = await get_available_slots(SITE_ID, occasion_id, date, party_size)
        
        slots_end_time = time_module.time()
        slots_end_ms = int(slots_end_time * 1000)
        slots_duration_ms = int((slots_end_time - slots_start_time) * 1000)
        print(f"[PERF] get_available_slots API call end: {slots_end_ms}ms, duration: {slots_duration_ms}ms")
        # print(f"[LOG] Slots data response: {slots_data}")
        
        if not slots_data or "dates" not in slots_data:
            # print(f"[LOG] No slots data or invalid response structure")
            return {
                "available": False,
                "error": "No availability data received",
                "message": "Unable to check availability"
            }
        
        # Find the specific date and time slots
        target_time = time
        # print(f"[LOG] Target time: {target_time}")
        current_slot = None
        previous_available_slot = None
        next_available_slot = None
        
        # Helper function to check if a time slot is available
        def is_slot_available(time_info, area_id=None):
            # print(f"[LOG] Checking slot availability for time_info: {time_info}, area_id: {area_id}")
            can_enquire = time_info.get('canEnquire', False)
            is_closed = time_info.get('isClosed', False)
            # print(f"[LOG] can_enquire: {can_enquire}, is_closed: {is_closed}")
            
            if time_info.get('slotAvailability'):
                # print(f"[LOG] Using real API structure with slotAvailability")
                # Real API structure with slotAvailability array
                if area_id:
                    for slot in time_info['slotAvailability']:
                        # print(f"[LOG] Checking slot: {slot}")
                        if slot.get('areaId') == area_id:
                            result = slot.get('available', False)
                            # print(f"[LOG] Found matching area, availability: {result}")
                            return result
                    # print(f"[LOG] No matching area found, returning False")
                    return False
                else:
                    # No specific area requested, check if any area is available
                    result = time_info['slotAvailability'][0]['available']
                    # print(f"[LOG] No area specified, checking any area availability: {result}")
                    return result
            elif isinstance(time_info.get('available'), list):
                # print(f"[LOG] Using mock data structure with available array: {time_info.get('available')}")
                # Mock data structure with available array
                if area_id:
                    # For mock data, we'll assume area index 0 for now
                    area_index = 0  # Default to first area
                    if len(time_info['available']) > area_index:
                        result = time_info['available'][area_index] and not is_closed and can_enquire
                        # print(f"[LOG] Mock data with area, availability: {result}")
                        return result
                    # print(f"[LOG] Mock data area index out of range, returning False")
                    return False
                else:
                    # No specific area requested, check if any area is available
                    result = any(time_info['available']) and not is_closed and can_enquire
                    # print(f"[LOG] Mock data no area specified, availability: {result}")
                    return result
            else:
                # Fallback to general availability
                result = not is_closed and can_enquire
                # print(f"[LOG] Using fallback availability: {result}")
                return result
        
        # Helper function to create slot info
        def create_slot_info(time_info, slot_time):
            # print(f"[LOG] Creating slot info for time_info: {time_info}, slot_time: {slot_time}")
            can_enquire = time_info.get('canEnquire', False)
            is_closed = time_info.get('isClosed', False)
            area_availability = None
            
            if area:
                # print(f"[LOG] Processing area-specific availability for area: {area}")
                if time_info.get('slotAvailability'):
                    for slot in time_info['slotAvailability']:
                        if slot.get('areaId') == area:
                            area_availability = {
                                "area_id": area,
                                "available": slot.get('available', False),
                                "can_enquire": slot.get('canEnquire', False)
                            }
                            # print(f"[LOG] Found area availability: {area_availability}")
                            break
                elif isinstance(time_info.get('available'), list):
                    area_index = 0
                    if len(time_info['available']) > area_index:
                        area_availability = {
                            "area_id": area,
                            "available": time_info['available'][area_index],
                            "can_enquire": can_enquire
                        }
                        # print(f"[LOG] Mock data area availability: {area_availability}")
            
            slot_info = {
                "time": slot_time,
                "available": is_slot_available(time_info, area),
                "can_enquire": can_enquire,
                "is_closed": is_closed,
                "area_availability": area_availability
            }
            # print(f"[LOG] Created slot info: {slot_info}")
            return slot_info
        
        # Find the target date and process all time slots
        target_date_found = False
        all_times = []
        
        # print(f"[LOG] Looking for target date: {date}")
        # print(f"[LOG] Available dates in slots_data: {[d['date'] for d in slots_data['dates']]}")
        
        for date_info in slots_data['dates']:
            # print(f"[LOG] Checking date_info: {date_info['date']} against target: {date}")
            if date_info['date'].startswith(date):  # Match the date
                target_date_found = True
                all_times = date_info['times']
                # print(f"[LOG] Found target date, times count: {len(all_times)}")
                break
        
        if not target_date_found:
            # print(f"[LOG] Target date not found")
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
        
        # Add previous and next available slots only if current slot is not available
        if not current_slot["available"]:
            # print(f"[LOG] Current slot is not available, adding alternative slots")
            # Add previous available slot if found
            if previous_available_slot:
                # print(f"[LOG] Adding previous available slot to response")
                response["previous_available_slot"] = create_slot_info(previous_available_slot[2], previous_available_slot[1])
            
            # Add next available slot if found
            if next_available_slot:
                # print(f"[LOG] Adding next available slot to response")
                response["next_available_slot"] = create_slot_info(next_available_slot[2], next_available_slot[1])
        else:
            print(f"[LOG] Current slot is available, not adding alternative slots")
        
        end_time = time_module.time()
        end_time_ms = int(end_time * 1000)
        total_duration_ms = int((end_time - start_time) * 1000)
        print(f"[PERF] Function end time: {end_time_ms}ms")
        print(f"[PERF] Total function duration: {total_duration_ms}ms")
        
        return response
        
    except Exception as e:
        end_time = time_module.time()
        end_time_ms = int(end_time * 1000)
        total_duration_ms = int((end_time - start_time) * 1000)
        print(f"[PERF] Function failed at: {end_time_ms}ms")
        print(f"[PERF] Total function duration before error: {total_duration_ms}ms")
        print(f"[LOG] Exception occurred: {str(e)}")
        import traceback
        print(f"[LOG] Traceback: {traceback.format_exc()}")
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
