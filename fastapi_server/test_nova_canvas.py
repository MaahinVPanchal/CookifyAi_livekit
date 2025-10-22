#!/usr/bin/env python3
"""
Test script specifically for Nova Canvas plating image generation.
"""

import requests
import os
import json
from pathlib import Path

# Configuration
API_BASE_URL = "http://localhost:8000"
TEST_IMAGE_PATH = "test_food_image.jpg"  # Add your test food image

def test_nova_canvas_direct():
    """Test Nova Canvas image generation directly."""
    print("🎨 Testing Nova Canvas plating image generation...")
    
    if not os.path.exists(TEST_IMAGE_PATH):
        print(f"❌ Test image not found: {TEST_IMAGE_PATH}")
        print("Please add a food image file to test Nova Canvas.")
        return False
    
    try:
        with open(TEST_IMAGE_PATH, 'rb') as image_file:
            files = {
                'image': ('test_food.jpg', image_file, 'image/jpeg')
            }
            data = {
                'text': 'elegant fine dining presentation with artistic garnishing and modern plating techniques'
            }
            
            print("📤 Sending request to /api/generate-plating-image...")
            response = requests.post(
                f"{API_BASE_URL}/api/generate-plating-image",
                files=files,
                data=data,
                timeout=120  # 2 minutes timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                print("✅ Nova Canvas image generation successful!")
                print(f"📝 Response: {result['response']}")
                if result.get('image_url'):
                    print(f"🖼️ Generated image URL: {result['image_url']}")
                if result.get('processing_time'):
                    print(f"⏱️ Processing time: {result['processing_time']:.2f}s")
                return True
            else:
                print(f"❌ Nova Canvas generation failed: {response.status_code}")
                print(f"Error: {response.text}")
                return False
                
    except requests.exceptions.Timeout:
        print("⏰ Nova Canvas generation timed out")
        return False
    except Exception as e:
        print(f"❌ Nova Canvas generation error: {e}")
        return False

def test_enhanced_plating_service():
    """Test the enhanced plating service with image generation."""
    print("\n🍽️ Testing enhanced plating service with image generation...")
    
    if not os.path.exists(TEST_IMAGE_PATH):
        print(f"❌ Test image not found: {TEST_IMAGE_PATH}")
        return False
    
    try:
        with open(TEST_IMAGE_PATH, 'rb') as image_file:
            files = {
                'image': ('test_food.jpg', image_file, 'image/jpeg')
            }
            data = {
                'service': 'plating',
                'text': 'modern minimalist style with clean lines',
                'generate_image': 'true'
            }
            
            print("📤 Sending request to /api/plating with image generation...")
            response = requests.post(
                f"{API_BASE_URL}/api/plating",
                files=files,
                data=data,
                timeout=120
            )
            
            if response.status_code == 200:
                result = response.json()
                print("✅ Enhanced plating service successful!")
                print(f"📝 Plating suggestions: {result['response'][:200]}...")
                if result.get('image_url'):
                    print(f"🖼️ Generated plating image: {result['image_url']}")
                if result.get('processing_time'):
                    print(f"⏱️ Processing time: {result['processing_time']:.2f}s")
                return True
            else:
                print(f"❌ Enhanced plating service failed: {response.status_code}")
                print(f"Error: {response.text}")
                return False
                
    except Exception as e:
        print(f"❌ Enhanced plating service error: {e}")
        return False

def test_health_check():
    """Test health endpoint to verify Nova Canvas model availability."""
    print("\n🏥 Testing health endpoint for Nova Canvas...")
    try:
        response = requests.get(f"{API_BASE_URL}/api/health")
        if response.status_code == 200:
            health_data = response.json()
            print("✅ Health check passed!")
            print(f"Nova Canvas Model: {health_data['models'].get('nova_canvas', 'Not configured')}")
            print(f"Bedrock Access: {health_data.get('bedrock_access', 'Unknown')}")
            print(f"S3 Configured: {health_data['aws_clients'].get('s3_configured', False)}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def main():
    """Run Nova Canvas specific tests."""
    print("🚀 Starting Nova Canvas Tests")
    print("=" * 60)
    
    # Test health endpoint first
    health_ok = test_health_check()
    
    if not health_ok:
        print("❌ Health check failed. Please verify server is running and configured.")
        return
    
    # Test Nova Canvas functionality
    tests = [
        ("Nova Canvas Direct", test_nova_canvas_direct),
        ("Enhanced Plating Service", test_enhanced_plating_service)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        success = test_func()
        results.append((test_name, success))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Nova Canvas Test Results:")
    for test_name, success in results:
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"  {test_name}: {status}")
    
    successful_tests = sum(1 for _, success in results if success)
    total_tests = len(results)
    print(f"\nOverall: {successful_tests}/{total_tests} tests passed")
    
    if successful_tests == total_tests:
        print("🎉 All Nova Canvas tests passed! Image generation is working correctly.")
    else:
        print("⚠️ Some tests failed. Check the setup guide and troubleshooting section.")
        print("📖 See NOVA_CANVAS_SETUP.md for detailed setup instructions.")

if __name__ == "__main__":
    main()