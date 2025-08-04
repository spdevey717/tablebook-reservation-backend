from motor.motor_asyncio import AsyncIOMotorDatabase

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
