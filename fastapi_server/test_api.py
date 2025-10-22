#!/usr/bin/env python3
"""
Simple test script for the Bedrock FastAPI server.
"""

import requests
import json
import time

API_BASE = "http://localhost:8000"

def test_health():
    """Test the health endpoint."""
    print("🏥 Testing health endpoint...")
    try:
        response = requests.get(f"{API_BASE}/api/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_query(query: str):
    """Test the query endpoint."""
    print(f"💬 Testing query: '{query}'")
    try:
        response = requests.post(
            f"{API_BASE}/api/query",
            json={"user_query": query},
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Response: {data['response']}")
            print(f"Session ID: {data.get('session_id', 'None')}")
        else:
            print(f"Error: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Query failed: {e}")
        return False

def test_reset_session():
    """Test the reset session endpoint."""
    print("🔄 Testing session reset...")
    try:
        response = requests.post(f"{API_BASE}/api/reset-session")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Session reset failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🧪 Starting Bedrock FastAPI Server Tests")
    print("="*50)
    
    # Test health
    if not test_health():
        print("❌ Server is not healthy. Make sure it's running!")
        return
    
    print("\n" + "-"*30)
    
    # Test query
    test_query("Hello, can you help me with cooking?")
    
    print("\n" + "-"*30)
    
    # Wait a bit
    time.sleep(1)
    
    # Test another query
    test_query("What ingredients do I need for pasta?")
    
    print("\n" + "-"*30)
    
    # Test session reset
    test_reset_session()
    
    print("\n" + "="*50)
    print("✅ Tests completed!")

if __name__ == "__main__":
    main()