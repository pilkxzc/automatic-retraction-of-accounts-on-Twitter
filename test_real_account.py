#!/usr/bin/env python3
"""
Test script to create one real working X account
"""

import json
import time
import random
import logging
from datetime import datetime
import pytz

from x_account_creator import XAccountCreator

def main():
    print("Creating one test X account...")
    
    # Load config
    try:
        with open('config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
    except FileNotFoundError:
        print("Error: config.json not found")
        return
    
    # Initialize creator
    creator = XAccountCreator('config.json')
    
    # Generate test credentials
    username = f"testuser_{random.randint(10000, 99999)}"
    email = f"test_{random.randint(10000, 99999)}@guerrillamail.com"
    password = "TestPass123!"
    
    print(f"Attempting to create account: {username}")
    print(f"Email: {email}")
    
    # Create account
    result = creator.create_account(username, email, password)
    
    if result and result.get('success'):
        print("\nSUCCESS! Account created:")
        print(f"Username: {result['username']}")
        print(f"Email: {result['email']}")
        print(f"Password: {result['password']}")
        
        # Save to file
        with open('working_account.txt', 'w', encoding='utf-8') as f:
            f.write("=== WORKING X ACCOUNT ===\n\n")
            f.write(f"Username: {result['username']}\n")
            f.write(f"Email: {result['email']}\n")
            f.write(f"Password: {result['password']}\n")
            if result.get('auth_token'):
                f.write(f"Auth Token: {result['auth_token']}\n")
            if result.get('user_id'):
                f.write(f"User ID: {result['user_id']}\n")
            f.write(f"Created: {datetime.now(pytz.UTC).isoformat()}\n")
        
        print("\nAccount saved to: working_account.txt")
        print("You can now login to X.com with these credentials!")
        
    else:
        print("\nFAILED to create account")
        if result:
            print(f"Error: {result.get('error', 'Unknown error')}")

if __name__ == "__main__":
    main()
