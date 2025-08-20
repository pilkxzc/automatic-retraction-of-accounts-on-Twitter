
import requests
import json
from x_account_creator import XAccountCreator, ProxyConfig

def test_guest_token():
    """Test getting guest token"""
    print("Testing guest token...")
    
    creator = XAccountCreator()
    proxy = creator.get_random_proxy()
    session = creator.create_session(proxy)
    
    headers = {
        'authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
        'content-type': 'application/json',
    }
    
    try:
        response = session.post(
            'https://api.x.com/1.1/guest/activate.json',
            headers=headers,
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text[:200]}...")
        
        if response.status_code == 200:
            data = response.json()
            guest_token = data.get('guest_token')
            print(f"Guest token obtained: {guest_token[:20]}...")
            return guest_token, session
        else:
            print(f"Failed to get guest token")
            return None, None
            
    except Exception as e:
        print(f"Error: {e}")
        return None, None

def test_signup_flow(guest_token, session):
    """Test starting signup flow"""
    print("\nTesting signup flow...")
    
    headers = {
        'authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
        'content-type': 'application/json',
        'x-guest-token': guest_token,
    }
    
    payload = {
        "flow_name": "signup",
        "input_flow_data": {
            "flow_context": {
                "start_location": {
                    "location": "manual_link"
                }
            }
        }
    }
    
    try:
        response = session.post(
            'https://x.com/i/api/1.1/onboarding/task.json',
            headers=headers,
            json=payload,
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text[:500]}...")
        
        if response.status_code == 200:
            data = response.json()
            flow_token = data.get('flow_token')
            print(f"Flow token obtained: {flow_token[:20] if flow_token else 'None'}...")
            return flow_token
        else:
            print(f"Failed to start signup flow")
            return None
            
    except Exception as e:
        print(f"Error: {e}")
        return None

def test_basic_connection():
    """Test basic connection to X"""
    print("Testing basic connection to X...")
    
    try:
        response = requests.get('https://x.com', timeout=10)
        print(f"X.com Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print("Basic connection to X works")
        else:
            print("Connection issues to X")
            
    except Exception as e:
        print(f"Connection error: {e}")

def main():
    print("X API Diagnostic Tool\n")
    
    # Test 1: Basic connection
    test_basic_connection()
    
    # Test 2: Guest token
    guest_token, session = test_guest_token()
    
    if guest_token and session:
        # Test 3: Signup flow
        flow_token = test_signup_flow(guest_token, session)
        
        if flow_token:
            print("\nAll basic tests passed!")
        else:
            print("\nSignup flow failed")
    else:
        print("\nGuest token failed")
    
    print("\nSummary:")
    print("- Check logs above for specific error details")
    print("- X API may have changed endpoints or authentication")
    print("- Proxy issues could cause connection problems")

if __name__ == "__main__":
    main()
