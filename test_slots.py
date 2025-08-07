import asyncio
import httpx
import json

async def test_slots_endpoints():
    base_url = "http://localhost:8000"
    
    # Test 1: Health endpoint
    print("Testing /slots/health...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{base_url}/slots/health")
            print(f"Health Status: {response.status_code}")
            print(f"Health Response: {response.json()}")
    except Exception as e:
        print(f"Health test failed: {e}")
    
    # Test 2: Occasions endpoint
    print("\nTesting /slots/occasions...")
    site_id = "b4af62b5-f15c-48a5-8bd5-18ff5747e2bf"  # From your example
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{base_url}/slots/occasions?site_id={site_id}")
            print(f"Occasions Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"Found {len(data.get('items', []))} occasions")
                for item in data.get('items', []):
                    print(f"  - {item.get('name')} (ID: {item.get('id')})")
            else:
                print(f"Error: {response.text}")
    except Exception as e:
        print(f"Occasions test failed: {e}")
    
    # Test 3: Areas endpoint
    print("\nTesting /slots/areas...")
    occasion_id = "0c86aec3-80ac-49fb-b1ac-bd9674b5e237"  # From your example
    datetime = "2025-08-07 12:00"
    party_size = 2
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{base_url}/slots/areas?site_id={site_id}&occasion_id={occasion_id}&datetime={datetime}&party_size={party_size}"
            )
            print(f"Areas Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"Found {len(data.get('items', []))} areas")
                for item in data.get('items', []):
                    print(f"  - {item.get('displayName')} (Available: {item.get('isAvailable')})")
            else:
                print(f"Error: {response.text}")
    except Exception as e:
        print(f"Areas test failed: {e}")
    
    # Test 4: Timeslots endpoint
    print("\nTesting /slots/timeslots...")
    date = "2025-08-07"
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{base_url}/slots/timeslots?site_id={site_id}&occasion_id={occasion_id}&date={date}&party_size={party_size}"
            )
            print(f"Timeslots Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                dates = data.get('dates', [])
                if dates:
                    times = dates[0].get('times', [])
                    print(f"Found {len(times)} available timeslots")
                    for i, time_slot in enumerate(times[:5]):  # Show first 5
                        print(f"  - {time_slot.get('time')} (Available: {time_slot.get('canEnquire')})")
                    if len(times) > 5:
                        print(f"  ... and {len(times) - 5} more")
            else:
                print(f"Error: {response.text}")
    except Exception as e:
        print(f"Timeslots test failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_slots_endpoints()) 