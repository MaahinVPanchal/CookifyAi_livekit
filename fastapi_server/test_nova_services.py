#!/usr/bin/env python3
"""
Test script for Nova services endpoints.
"""

import requests
import os
from pathlib import Path

# Configuration
API_BASE_URL = "http://localhost:8000"
TEST_IMAGE_PATH = "test_image.jpg"  # You'll need to provide a test image

def test_service(service_name: str, image_path: str, text: str = ""):
    """Test a specific service endpoint."""
    print(f"\n🧪 Testing {service_name} service...")
    
    if not os.path.exists(image_path):
        print(f"❌ Test image not found: {image_path}")
        print("Please add a test image file to run the tests.")
        return False
    
    try:
        with open(image_path, 'rb') as image_file:
            files = {
                'image': ('test.jpg', image_file, 'image/jpeg')
            }
            data = {
                'service': service_name,
                'text': text
            }
            
            print(f"📤 Sending request to /api/{service_name}...")
            response = requests.post(
                f"{API_BASE_URL}/api/{service_name}",
                files=files,
                data=data,
                timeout=300  # 5 minutes timeout for reel service
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ {service_name} service successful!")
                print(f"📝 Response: {result['response'][:100]}...")
                if result.get('image_url'):
                    print(f"🖼️ Generated content URL: {result['image_url']}")
                if result.get('processing_time'):
                    print(f"⏱️ Processing time: {result['processing_time']:.2f}s")
                return True
            else:
                print(f"❌ {service_name} service failed: {response.status_code}")
                print(f"Error: {response.text}")
                return False
                
    except requests.exceptions.Timeout:
        print(f"⏰ {service_name} service timed out (this is normal for reel service)")
        return False
    except Exception as e:
        print(f"❌ {service_name} service error: {e}")
        return False

def test_health_endpoint():
    """Test the health endpoint."""
    print("🏥 Testing health endpoint...")
    try:
        response = requests.get(f"{API_BASE_URL}/api/health")
        if response.status_code == 200:
            health_data = response.json()
            print("✅ Health check passed!")
            print(f"Status: {health_data['status']}")
            print(f"Bedrock initialized: {health_data['bedrock_initialized']}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 Starting Nova Services Tests")
    print("=" * 50)
    
    # Test health endpoint first
    if not test_health_endpoint():
        print("❌ Server is not healthy. Please check the server status.")
        return
    
    # Test each service
    services_to_test = [
        ("finishingtouch", "What ingredients would make this dish better?"),
        ("plating", "I want an elegant presentation style"),
        ("generate-plating-image", "modern minimalist plating style"),
        ("reel", "Create an engaging food reel")
    ]
    
    results = []
    for service, test_text in services_to_test:
        success = test_service(service, TEST_IMAGE_PATH, test_text)
        results.append((service, success))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    for service, success in results:
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"  {service}: {status}")
    
    successful_tests = sum(1 for _, success in results if success)
    total_tests = len(results)
    print(f"\nOverall: {successful_tests}/{total_tests} tests passed")
    
    if successful_tests == total_tests:
        print("🎉 All tests passed! Nova services are working correctly.")
    else:
        print("⚠️ Some tests failed. Please check the server logs and configuration.")

if __name__ == "__main__":
    main()