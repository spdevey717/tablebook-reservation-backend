#!/usr/bin/env python3
"""
Test script for the updated check_availability function using mock data
"""

import asyncio
import json
from services.slots_service import get_mock_timeslots, get_mock_occasions

async def test_check_availability_mock():
    """Test the availability logic using mock data"""
    
    # Get mock data
    mock_occasions = get_mock_occasions()
    mock_slots = get_mock_timeslots()
    
    print("=== Mock Data Test ===")
    print(f"Mock occasions: {len(mock_occasions.get('items', []))} items")
    print(f"Mock slots date: {mock_slots['dates'][0]['date']}")
    print(f"Mock slots times: {len(mock_slots['dates'][0]['times'])} time slots")
    print()
    
    # Test the availability logic manually
    target_date = "2025-08-07"
    target_time = "19:00"
    
    print(f"=== Testing availability for {target_date} at {target_time} ===")
    
    # Find the time slot
    found_slot = None
    for date_info in mock_slots['dates']:
        if date_info['date'].startswith(target_date):
            for time_info in date_info['times']:
                if time_info['time'] == target_time:
                    found_slot = time_info
                    break
            break
    
    if found_slot:
        print(f"Found slot: {found_slot}")
        print(f"Can enquire: {found_slot.get('canEnquire', False)}")
        print(f"Is closed: {found_slot.get('isClosed', False)}")
        print(f"Available areas: {found_slot.get('available', [])}")
        
        # Test area-specific availability
        if isinstance(found_slot.get('available'), list):
            for i, available in enumerate(found_slot['available']):
                print(f"Area {i}: {'Available' if available else 'Not available'}")
    else:
        print(f"Time slot {target_time} not found for {target_date}")
    
    print()
    
    # Test with a time that exists in mock data
    target_time2 = "19:00:00"  # Note the seconds
    print(f"=== Testing availability for {target_date} at {target_time2} ===")
    
    found_slot2 = None
    for date_info in mock_slots['dates']:
        if date_info['date'].startswith(target_date):
            for time_info in date_info['times']:
                if time_info['time'] == target_time2:
                    found_slot2 = time_info
                    break
            break
    
    if found_slot2:
        print(f"Found slot: {found_slot2}")
        print(f"Can enquire: {found_slot2.get('canEnquire', False)}")
        print(f"Is closed: {found_slot2.get('isClosed', False)}")
        print(f"Available areas: {found_slot2.get('available', [])}")
    else:
        print(f"Time slot {target_time2} not found for {target_date}")

if __name__ == "__main__":
    asyncio.run(test_check_availability_mock())
