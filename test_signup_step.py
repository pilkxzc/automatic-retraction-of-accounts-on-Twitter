#!/usr/bin/env python3
"""
Test the next step in signup process
"""

import requests
from x_account_creator import XAccountCreator
from email_handler import EmailHandler

def test_next_signup_step():
    """Test submitting email to signup flow"""
    print("Testing signup step with email submission...")
    
    creator = XAccountCreator()
    proxy = creator.get_random_proxy()
    session = creator.create_session(proxy)
    
    # Step 1: Get guest token
    headers = {
        'authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
        'content-type': 'application/json',
    }
    
    response = session.post(
        'https://api.x.com/1.1/guest/activate.json',
        headers=headers,
        timeout=30
    )
    
    if response.status_code != 200:
        print(f"Failed to get guest token: {response.status_code}")
        return
    
    guest_token = response.json().get('guest_token')
    print(f"Guest token: {guest_token}")
    
    # Step 2: Start signup flow
    headers['x-guest-token'] = guest_token
    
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
    
    response = session.post(
        'https://x.com/i/api/1.1/onboarding/task.json',
        headers=headers,
        json=payload,
        timeout=30
    )
    
    if response.status_code != 200:
        print(f"Failed to start signup flow: {response.status_code}")
        print(f"Response: {response.text}")
        return
    
    data = response.json()
    flow_token = data.get('flow_token')
    print(f"Flow token: {flow_token}")
    print(f"Subtasks: {[task.get('subtask_id') for task in data.get('subtasks', [])]}")
    
    # Step 3: Try to submit email
    email_handler = EmailHandler()
    email_data = email_handler.generate_temp_email()
    
    if not email_data:
        print("Failed to generate email")
        return
    
    print(f"Generated email: {email_data['email']}")
    
    # Try different subtask IDs based on what we got
    subtasks_to_try = [
        "Signup"
    ]
    
    for subtask_id in subtasks_to_try:
        print(f"\nTrying subtask_id: {subtask_id}")
        
        # Try different payload structures for Signup
        payloads_to_try = [
            # Structure 1: Basic signup with email
            {
                "flow_token": flow_token,
                "subtask_inputs": [
                    {
                        "subtask_id": "Signup",
                        "signup_data": {
                            "email": email_data['email']
                        }
                    }
                ]
            },
            # Structure 2: Settings list approach
            {
                "flow_token": flow_token,
                "subtask_inputs": [
                    {
                        "subtask_id": "Signup",
                        "settings_list": {
                            "setting_responses": [
                                {
                                    "key": "email",
                                    "response_data": {
                                        "text_data": {
                                            "result": email_data['email']
                                        }
                                    }
                                }
                            ],
                            "link": "next_link"
                        }
                    }
                ]
            },
            # Structure 3: Enter text with specific format
            {
                "flow_token": flow_token,
                "subtask_inputs": [
                    {
                        "subtask_id": "Signup",
                        "enter_text": {
                            "text": email_data['email'],
                            "link": "next_link"
                        }
                    }
                ]
            }
        ]
        
        for i, payload in enumerate(payloads_to_try):
            print(f"\nTrying payload structure {i+1}:")
            print(f"Payload: {payload}")
            
            response = session.post(
                'https://x.com/i/api/1.1/onboarding/task.json',
                headers=headers,
                json=payload,
                timeout=30
            )
            
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"Success! New flow token: {result.get('flow_token', 'None')}")
                print(f"New subtasks: {[task.get('subtask_id') for task in result.get('subtasks', [])]}")
                return
            else:
                print(f"Failed: {response.text[:300]}...")
                
        print("All payload structures failed")

if __name__ == "__main__":
    test_next_signup_step()
