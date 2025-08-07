import asyncio
import httpx
from config.consts import LIVERES_API

async def test_liveres_api():
    """Test LiveRes API connectivity"""
    site_id = "b4af62b5-f15c-48a5-8bd5-18ff5747e2bf"
    
    print(f"Testing LiveRes API connectivity...")
    print(f"Base URL: {LIVERES_API}")
    print(f"Site ID: {site_id}")
    print("-" * 50)
    
    # Test 1: Basic connectivity
    print("1. Testing basic connectivity...")
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(LIVERES_API)
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text[:200]}...")
    except Exception as e:
        print(f"   Error: {e}")
    
    print()
    
    # Test 2: Occasions endpoint
    print("2. Testing occasions endpoint...")
    occasions_url = f"{LIVERES_API}/sites/{site_id}/occasions/availability"
    print(f"   URL: {occasions_url}")
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(occasions_url)
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                items = data.get('items', [])
                print(f"   Success! Found {len(items)} occasions")
                for item in items:
                    print(f"     - {item.get('name')} (ID: {item.get('id')})")
            else:
                print(f"   Error: {response.text}")
                
    except httpx.TimeoutException:
        print("   Error: Request timed out")
    except Exception as e:
        print(f"   Error: {e}")
    
    print()
    
    # Test 3: Direct curl-like test
    print("3. Testing with curl-like approach...")
    import subprocess
    import sys
    
    try:
        result = subprocess.run([
            'curl', '-s', '-w', '%{http_code}', '-o', '/tmp/liveres_test.json',
            occasions_url
        ], capture_output=True, text=True, timeout=30)
        
        print(f"   Curl exit code: {result.returncode}")
        print(f"   HTTP status: {result.stdout}")
        
        if result.returncode == 0:
            with open('/tmp/liveres_test.json', 'r') as f:
                content = f.read()
                print(f"   Response length: {len(content)} characters")
                print(f"   First 200 chars: {content[:200]}...")
        else:
            print(f"   Curl error: {result.stderr}")
            
    except Exception as e:
        print(f"   Error running curl: {e}")

if __name__ == "__main__":
    asyncio.run(test_liveres_api()) 