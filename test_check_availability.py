#!/usr/bin/env python3
"""
Test script for the updated check_availability function
"""

import asyncio
import json
from controllers.webhooks import check_availability

async def test_check_availability():
    """Test the updated check_availability function"""
    
    # Test case 1: Basic availability check
    print("=== Test Case 1: Basic availability check ===")
    result1 = await check_availability(
        agent_id="test_agent_1",
        date="2025-08-07",  # Use date from mock data
        time="19:00",
        party_size=2,
        occasion="main_dining"
    )
    print(f"Result: {json.dumps(result1, indent=2)}")
    print()
    
    # Test case 2: Availability check with area
    print("=== Test Case 2: Availability check with area ===")
    result2 = await check_availability(
        agent_id="test_agent_2",
        date="2025-08-07",  # Use date from mock data
        time="20:00",
        party_size=4,
        occasion="outside_dining",
        area="bd291998-3ea3-4f0a-8e1e-ae556551fbb3"
    )
    print(f"Result: {json.dumps(result2, indent=2)}")
    print()
    
    # Test case 3: Availability check for dog friendly
    print("=== Test Case 3: Dog friendly availability check ===")
    result3 = await check_availability(
        agent_id="test_agent_3",
        date="2025-08-07",  # Use date from mock data
        time="18:30",
        party_size=3,
        occasion="dog_friendly"
    )
    print(f"Result: {json.dumps(result3, indent=2)}")
    print()
    
    # Test case 4: Available time slot
    print("=== Test Case 4: Available time slot ===")
    result4 = await check_availability(
        agent_id="test_agent_4",
        date="2025-08-07",  # Use date from mock data
        time="19:30",  # This should be available based on mock data
        party_size=2,
        occasion="main_dining"
    )
    print(f"Result: {json.dumps(result4, indent=2)}")
    print()

if __name__ == "__main__":
    asyncio.run(test_check_availability())
