import asyncio
import httpx
from services.slots_service import get_occasions, get_areas, get_available_slots

async def test_slots_service():
    """Test the slots service functions directly"""
    site_id = "b4af62b5-f15c-48a5-8bd5-18ff5747e2bf"
    occasion_id = "0c86aec3-80ac-49fb-b1ac-bd9674b5e237"
    
    print("Testing slots service functions directly...")
    print("-" * 50)
    
    # Test occasions
    print("1. Testing get_occasions...")
    try:
        occasions = await get_occasions(site_id)
        if occasions:
            items = occasions.get('items', [])
            print(f"   Success! Found {len(items)} occasions")
            for item in items:
                print(f"     - {item.get('name')} (ID: {item.get('id')})")
        else:
            print("   Failed: No data returned")
    except Exception as e:
        print(f"   Error: {e}")
    
    print()
    
    # Test areas
    print("2. Testing get_areas...")
    try:
        areas = await get_areas(site_id, occasion_id, "2025-08-07 12:00", 2)
        if areas:
            items = areas.get('items', [])
            print(f"   Success! Found {len(items)} areas")
            for item in items:
                print(f"     - {item.get('displayName')} (Available: {item.get('isAvailable')})")
        else:
            print("   Failed: No data returned")
    except Exception as e:
        print(f"   Error: {e}")
    
    print()
    
    # Test timeslots
    print("3. Testing get_available_slots...")
    try:
        timeslots = await get_available_slots(site_id, occasion_id, "2025-08-07", 2)
        if timeslots:
            dates = timeslots.get('dates', [])
            if dates:
                times = dates[0].get('times', [])
                print(f"   Success! Found {len(times)} timeslots")
                for i, time_slot in enumerate(times[:5]):  # Show first 5
                    print(f"     - {time_slot.get('time')} (Available: {time_slot.get('canEnquire')})")
                if len(times) > 5:
                    print(f"     ... and {len(times) - 5} more")
            else:
                print("   No dates available")
        else:
            print("   Failed: No data returned")
    except Exception as e:
        print(f"   Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_slots_service()) 