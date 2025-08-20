#!/usr/bin/env python3
"""
X (Twitter) Signup API Implementation
Handles the actual account creation process through X's API endpoints
"""

import requests
import json
import time
import random
import string
import re
from typing import Dict, Optional, Tuple
import logging
from email_handler import EmailHandler

class XSignupAPI:
    """Handle X account signup process"""
    
    def __init__(self, session: requests.Session, proxy_config=None):
        self.session = session
        self.proxy_config = proxy_config
        self.logger = logging.getLogger(__name__)
        self.email_handler = EmailHandler()
        
        # X API endpoints
        self.endpoints = {
            'guest_token': 'https://api.x.com/1.1/guest/activate.json',
            'flow_token': 'https://x.com/i/api/1.1/onboarding/task.json',
            'signup_begin': 'https://x.com/i/api/1.1/onboarding/task.json',
            'verify_email': 'https://x.com/i/api/1.1/onboarding/task.json',
            'create_password': 'https://x.com/i/api/1.1/onboarding/task.json',
            'complete_signup': 'https://x.com/i/api/1.1/onboarding/task.json'
        }
        
        # Common headers for X API
        self.base_headers = {
            'authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
            'content-type': 'application/json',
            'x-twitter-client-language': 'en',
            'x-twitter-active-user': 'yes',
            'accept': '*/*',
            'accept-language': 'en-US,en;q=0.9',
            'accept-encoding': 'gzip, deflate, br',
            'origin': 'https://x.com',
            'referer': 'https://x.com/',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'same-origin',
        }
    
    def get_guest_token(self) -> Optional[str]:
        """Get guest token for unauthenticated requests"""
        try:
            headers = self.base_headers.copy()
            
            response = self.session.post(
                self.endpoints['guest_token'],
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                guest_token = data.get('guest_token')
                if guest_token:
                    self.session.headers.update({'x-guest-token': guest_token})
                    self.logger.info("Guest token obtained successfully")
                    return guest_token
            
            self.logger.error(f"Failed to get guest token: {response.status_code}")
            return None
            
        except Exception as e:
            self.logger.error(f"Error getting guest token: {e}")
            return None
    
    def start_signup_flow(self) -> Optional[str]:
        """Start the signup flow and get flow token"""
        try:
            headers = self.base_headers.copy()
            
            # Simplified payload structure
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
            
            response = self.session.post(
                self.endpoints['flow_token'],
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                flow_token = data.get('flow_token')
                if flow_token:
                    self.logger.info("Signup flow started successfully")
                    return flow_token
            
            self.logger.error(f"Failed to start signup flow: {response.status_code}")
            self.logger.error(f"Response: {response.text[:500]}")
            return None
            
        except Exception as e:
            self.logger.error(f"Error starting signup flow: {e}")
            return None
    
    def submit_signup_data(self, flow_token: str, email: str, name: str, phone: str = "") -> Optional[str]:
        """Submit initial signup data (email, name, phone)"""
        try:
            headers = self.base_headers.copy()
            
            # Try settings_list approach based on error analysis
            payload = {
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
                                            "result": email
                                        }
                                    }
                                },
                                {
                                    "key": "name", 
                                    "response_data": {
                                        "text_data": {
                                            "result": name
                                        }
                                    }
                                }
                            ],
                            "link": "next_link"
                        }
                    }
                ]
            }
            
            response = self.session.post(
                self.endpoints['signup_begin'],
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                new_flow_token = data.get('flow_token')
                self.logger.info("Signup data submitted successfully")
                return new_flow_token
            else:
                # Log response details for debugging
                self.logger.error(f"Failed to submit signup data: {response.status_code}")
                self.logger.error(f"Response: {response.text[:500]}")
                return None
            
        except Exception as e:
            self.logger.error(f"Error submitting signup data: {e}")
            return None
    
    def verify_email_code(self, flow_token: str, verification_code: str) -> Optional[str]:
        """Submit email verification code"""
        try:
            headers = self.base_headers.copy()
            
            payload = {
                "flow_token": flow_token,
                "subtask_inputs": [
                    {
                        "subtask_id": "SignupVerifyEmail",
                        "enter_text": {
                            "text": verification_code,
                            "link": "next_link"
                        }
                    }
                ]
            }
            
            response = self.session.post(
                self.endpoints['verify_email'],
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                new_flow_token = data.get('flow_token')
                self.logger.info("Email verification successful")
                return new_flow_token
            
            self.logger.error(f"Failed to verify email: {response.status_code}")
            return None
            
        except Exception as e:
            self.logger.error(f"Error verifying email: {e}")
            return None
    
    def create_password(self, flow_token: str, password: str) -> Optional[str]:
        """Set account password"""
        try:
            headers = self.base_headers.copy()
            
            payload = {
                "flow_token": flow_token,
                "subtask_inputs": [
                    {
                        "subtask_id": "SignupCreatePassword",
                        "enter_text": {
                            "text": password,
                            "link": "next_link"
                        }
                    }
                ]
            }
            
            response = self.session.post(
                self.endpoints['create_password'],
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                new_flow_token = data.get('flow_token')
                self.logger.info("Password created successfully")
                return new_flow_token
            
            self.logger.error(f"Failed to create password: {response.status_code}")
            return None
            
        except Exception as e:
            self.logger.error(f"Error creating password: {e}")
            return None
    
    def complete_signup(self, flow_token: str) -> Optional[Dict]:
        """Complete the signup process and get account tokens"""
        try:
            headers = self.base_headers.copy()
            
            payload = {
                "flow_token": flow_token,
                "subtask_inputs": [
                    {
                        "subtask_id": "SignupComplete",
                        "check_logged_in_account": {
                            "link": "AccountDuplicationCheck_false"
                        }
                    }
                ]
            }
            
            response = self.session.post(
                self.endpoints['complete_signup'],
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Extract tokens from cookies or response
                auth_token = None
                csrf_token = None
                
                # Check cookies
                for cookie in self.session.cookies:
                    if cookie.name == 'auth_token':
                        auth_token = cookie.value
                    elif cookie.name == 'ct0':
                        csrf_token = cookie.value
                
                if auth_token and csrf_token:
                    self.logger.info("Signup completed successfully")
                    return {
                        'auth_token': auth_token,
                        'csrf_token': csrf_token,
                        'flow_data': data
                    }
            
            self.logger.error(f"Failed to complete signup: {response.status_code}")
            return None
            
        except Exception as e:
            self.logger.error(f"Error completing signup: {e}")
            return None
    
    def full_signup_process(self, email_data: Dict, name: str, password: str, phone: str = "") -> Optional[Dict]:
        """Execute the complete signup process"""
        try:
            self.logger.info(f"Starting full signup process for {email_data['email']}")
            
            # Step 1: Get guest token
            guest_token = self.get_guest_token()
            if not guest_token:
                return None
            
            # Step 2: Start signup flow
            flow_token = self.start_signup_flow()
            if not flow_token:
                return None
            
            # Step 3: Submit signup data
            flow_token = self.submit_signup_data(flow_token, email_data['email'], name, phone)
            if not flow_token:
                return None
            
            # Step 4: Wait for and verify email
            self.logger.info("Waiting for verification email...")
            verification_link = self.email_handler.check_verification_email(email_data, timeout=300)
            
            if not verification_link:
                self.logger.error("No verification email received")
                return None
            
            # Extract verification code from link
            verification_code = self.extract_verification_code(verification_link)
            if not verification_code:
                self.logger.error("Could not extract verification code")
                return None
            
            # Step 5: Verify email
            flow_token = self.verify_email_code(flow_token, verification_code)
            if not flow_token:
                return None
            
            # Step 6: Create password
            flow_token = self.create_password(flow_token, password)
            if not flow_token:
                return None
            
            # Step 7: Complete signup
            result = self.complete_signup(flow_token)
            if result:
                self.logger.info("Account created successfully!")
                return result
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error in full signup process: {e}")
            return None
    
    def extract_verification_code(self, verification_link: str) -> Optional[str]:
        """Extract verification code from email link"""
        try:
            # Different patterns for verification codes
            patterns = [
                r'code=([A-Za-z0-9]+)',
                r'token=([A-Za-z0-9]+)',
                r'verify/([A-Za-z0-9]+)',
                r'confirmation/([A-Za-z0-9]+)'
            ]
            
            for pattern in patterns:
                match = re.search(pattern, verification_link)
                if match:
                    return match.group(1)
            
            self.logger.error(f"Could not extract code from: {verification_link}")
            return None
            
        except Exception as e:
            self.logger.error(f"Error extracting verification code: {e}")
            return None
