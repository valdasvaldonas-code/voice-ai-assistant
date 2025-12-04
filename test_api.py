"""
Simple API test script
Tests the backend endpoints without needing the frontend
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health check endpoint"""
    print("Testing health check...")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_memories():
    """Test memories endpoint"""
    print("Testing memories endpoint...")
    response = requests.get(f"{BASE_URL}/api/memories")
    print(f"Status: {response.status_code}")
    print(f"Memories: {json.dumps(response.json(), indent=2)}")
    print()

def test_clear_conversation():
    """Test clear conversation endpoint"""
    print("Testing clear conversation...")
    response = requests.delete(f"{BASE_URL}/api/conversation/clear")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def main():
    """Run all tests"""
    print("=" * 50)
    print("Voice AI Assistant - API Tests")
    print("=" * 50)
    print()

    try:
        test_health()
        test_memories()
        test_clear_conversation()

        print("=" * 50)
        print("All tests completed!")
        print("=" * 50)

    except requests.exceptions.ConnectionError:
        print("ERROR: Could not connect to backend!")
        print("Make sure the backend is running on http://localhost:8000")
        print()
        print("Start the backend with:")
        print("  cd backend")
        print("  python main.py")

if __name__ == "__main__":
    main()
