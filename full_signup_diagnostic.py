#!/usr/bin/env python3
"""
Complete X Account Creation Diagnostic Tool
Tests every step of the signup process with email verification
"""

import requests
import json
import time
import random
import string
import re
from typing import Dict, Optional, List
import logging
from email_handler import EmailHandler
from x_account_creator import XAccountCreator

class FullSignupDiagnostic:
    """Complete diagnostic tool for X signup process"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.creator = XAccountCreator()
        self.email_handler = EmailHandler()
        self.session = None
        self.proxy = None
        
    def setup_session(self):
        """Setup session with proxy"""
        self.proxy = self.creator.get_random_proxy()
        self.session = self.creator.create_session(self.proxy)
        self.logger.info(f"Session setup with proxy: {self.proxy.host if self.proxy else 'None'}")
    
    def step1_test_connectivity(self) -> bool:
        """Step 1: Test basic connectivity"""
        print("\n=== STEP 1: Testing Basic Connectivity ===")
        
        try:
            response = requests.get('https://x.com', timeout=10)
            if response.status_code == 200:
                print("X.com connectivity: OK")
                return True
            else:
                print(f"X.com connectivity failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"Connectivity error: {e}")
            return False
    
    def step2_get_guest_token(self) -> Optional[str]:
        """Step 2: Get guest token"""
        print("\n=== STEP 2: Getting Guest Token ===")
        
        headers = {
            'authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
            'content-type': 'application/json',
        }
        
        try:
            response = self.session.post(
                'https://api.x.com/1.1/guest/activate.json',
                headers=headers,
                timeout=30
            )
            
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                guest_token = data.get('guest_token')
                print(f"Guest token obtained: {guest_token[:20]}...")
                return guest_token
            else:
                print(f"Failed to get guest token: {response.text[:200]}")
                return None
                
        except Exception as e:
            print(f"Guest token error: {e}")
            return None
    
    def step3_start_signup_flow(self, guest_token: str) -> Optional[Dict]:
        """Step 3: Start signup flow"""
        print("\n=== STEP 3: Starting Signup Flow ===")
        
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
            response = self.session.post(
                'https://x.com/i/api/1.1/onboarding/task.json',
                headers=headers,
                json=payload,
                timeout=30
            )
            
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                flow_token = data.get('flow_token')
                subtasks = [task.get('subtask_id') for task in data.get('subtasks', [])]
                
                print(f"Flow token: {flow_token[:30]}...")
                print(f"Available subtasks: {subtasks}")
                
                return {
                    'flow_token': flow_token,
                    'subtasks': subtasks,
                    'headers': headers,
                    'full_response': data
                }
            else:
                print(f"Failed to start flow: {response.text[:300]}")
                return None
                
        except Exception as e:
            print(f"Signup flow error: {e}")
            return None
    
    def step4_create_temp_email(self) -> Optional[Dict]:
        """Step 4: Create temporary email"""
        print("\n=== STEP 4: Creating Temporary Email ===")
        
        try:
            email_data = self.email_handler.generate_temp_email("guerrillamail")
            if email_data:
                print(f"Email created: {email_data['email']}")
                print(f"Service: {email_data['service']}")
                return email_data
            else:
                print("Failed to create email")
                return None
        except Exception as e:
            print(f"Email creation error: {e}")
            return None
    
    def step5_test_all_subtasks(self, flow_data: Dict, email_data: Dict) -> Optional[Dict]:
        """Step 5: Test all available subtasks with email"""
        print("\n=== STEP 5: Testing All Subtasks ===")
        
        flow_token = flow_data['flow_token']
        headers = flow_data['headers']
        subtasks = flow_data['subtasks']
        
        # Test each subtask
        for subtask_id in subtasks:
            print(f"\n--- Testing subtask: {subtask_id} ---")
            
            # Try different payload structures
            payloads = [
                # Structure 1: enter_text
                {
                    "flow_token": flow_token,
                    "subtask_inputs": [
                        {
                            "subtask_id": subtask_id,
                            "enter_text": {
                                "text": email_data['email'],
                                "link": "next_link"
                            }
                        }
                    ]
                },
                # Structure 2: settings_list
                {
                    "flow_token": flow_token,
                    "subtask_inputs": [
                        {
                            "subtask_id": subtask_id,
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
                }
            ]
            
            for i, payload in enumerate(payloads):
                print(f"  Trying payload structure {i+1}...")
                
                try:
                    response = self.session.post(
                        'https://x.com/i/api/1.1/onboarding/task.json',
                        headers=headers,
                        json=payload,
                        timeout=30
                    )
                    
                    print(f"  Status: {response.status_code}")
                    
                    if response.status_code == 200:
                        result = response.json()
                        new_flow_token = result.get('flow_token')
                        new_subtasks = [task.get('subtask_id') for task in result.get('subtasks', [])]
                        
                        print(f"  SUCCESS! New flow token: {new_flow_token[:30] if new_flow_token else 'None'}...")
                        print(f"  New subtasks: {new_subtasks}")
                        
                        return {
                            'successful_subtask': subtask_id,
                            'successful_payload': payload,
                            'new_flow_token': new_flow_token,
                            'new_subtasks': new_subtasks,
                            'headers': headers,
                            'response': result
                        }
                    else:
                        error_text = response.text[:200]
                        print(f"  Failed: {error_text}")
                        
                except Exception as e:
                    print(f"  Error: {e}")
        
        print("All subtasks failed")
        return None
    
    def step6_wait_for_verification_email(self, email_data: Dict, timeout: int = 300) -> Optional[str]:
        """Step 6: Wait for and extract verification code from email"""
        print(f"\n=== STEP 6: Waiting for Verification Email (timeout: {timeout}s) ===")
        
        start_time = time.time()
        check_interval = 10
        
        while time.time() - start_time < timeout:
            remaining = timeout - (time.time() - start_time)
            print(f"Checking inbox... (remaining: {int(remaining)}s)")
            
            try:
                verification_link = self.email_handler.check_verification_email(email_data, timeout=30)
                
                if verification_link:
                    print(f"Verification email received!")
                    print(f"Link: {verification_link[:100]}...")
                    
                    # Extract verification code
                    code = self.extract_verification_code(verification_link)
                    if code:
                        print(f"Verification code extracted: {code}")
                        return code
                    else:
                        print("Could not extract verification code")
                        return None
                
                time.sleep(check_interval)
                
            except Exception as e:
                print(f"Email check error: {e}")
                time.sleep(check_interval)
        
        print("Verification email timeout")
        return None
    
    def extract_verification_code(self, verification_link: str) -> Optional[str]:
        """Extract verification code from email link"""
        patterns = [
            r'code=([A-Za-z0-9]+)',
            r'token=([A-Za-z0-9]+)',
            r'verify/([A-Za-z0-9]+)',
            r'confirmation/([A-Za-z0-9]+)',
            r'[A-Za-z0-9]{6,8}',  # Generic 6-8 character codes
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, verification_link)
            if matches:
                return matches[0]
        
        return None
    
    def step7_submit_verification_code(self, flow_data: Dict, verification_code: str) -> Optional[Dict]:
        """Step 7: Submit verification code"""
        print(f"\n=== STEP 7: Submitting Verification Code: {verification_code} ===")
        
        flow_token = flow_data['new_flow_token']
        headers = flow_data['headers']
        subtasks = flow_data['new_subtasks']
        
        # Try verification subtasks
        verification_subtasks = [
            'EmailVerification',
            'VerifyEmail',
            'SignupVerifyEmail',
            'ConfirmEmail'
        ]
        
        for subtask_id in verification_subtasks:
            if subtask_id in subtasks:
                print(f"Trying verification subtask: {subtask_id}")
                
                payload = {
                    "flow_token": flow_token,
                    "subtask_inputs": [
                        {
                            "subtask_id": subtask_id,
                            "enter_text": {
                                "text": verification_code,
                                "link": "next_link"
                            }
                        }
                    ]
                }
                
                try:
                    response = self.session.post(
                        'https://x.com/i/api/1.1/onboarding/task.json',
                        headers=headers,
                        json=payload,
                        timeout=30
                    )
                    
                    print(f"Status: {response.status_code}")
                    
                    if response.status_code == 200:
                        result = response.json()
                        print(f"Email verification successful!")
                        return result
                    else:
                        print(f"Verification failed: {response.text[:200]}")
                        
                except Exception as e:
                    print(f"Verification error: {e}")
        
        return None
    
    def run_full_diagnostic(self) -> Dict:
        """Run complete diagnostic of signup process"""
        print("Starting Full X Signup Diagnostic")
        print("=" * 50)
        
        results = {
            'step1_connectivity': False,
            'step2_guest_token': None,
            'step3_signup_flow': None,
            'step4_email_creation': None,
            'step5_subtask_test': None,
            'step6_email_verification': None,
            'step7_code_submission': None,
            'overall_success': False
        }
        
        # Setup session
        self.setup_session()
        
        # Step 1: Connectivity
        if not self.step1_test_connectivity():
            return results
        results['step1_connectivity'] = True
        
        # Step 2: Guest token
        guest_token = self.step2_get_guest_token()
        if not guest_token:
            return results
        results['step2_guest_token'] = guest_token
        
        # Step 3: Signup flow
        flow_data = self.step3_start_signup_flow(guest_token)
        if not flow_data:
            return results
        results['step3_signup_flow'] = flow_data
        
        # Step 4: Email creation
        email_data = self.step4_create_temp_email()
        if not email_data:
            return results
        results['step4_email_creation'] = email_data
        
        # Step 5: Subtask testing
        subtask_result = self.step5_test_all_subtasks(flow_data, email_data)
        if not subtask_result:
            return results
        results['step5_subtask_test'] = subtask_result
        
        # Step 6: Email verification
        verification_code = self.step6_wait_for_verification_email(email_data)
        if not verification_code:
            return results
        results['step6_email_verification'] = verification_code
        
        # Step 7: Code submission
        verification_result = self.step7_submit_verification_code(subtask_result, verification_code)
        if verification_result:
            results['step7_code_submission'] = verification_result
            results['overall_success'] = True
        
        return results
    
    def save_diagnostic_results(self, results: Dict):
        """Save diagnostic results to file"""
        filename = "diagnostic_results.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False, default=str)
        print(f"\nResults saved to: {filename}")

def main():
    """Main function"""
    diagnostic = FullSignupDiagnostic()
    results = diagnostic.run_full_diagnostic()
    
    print("\n" + "=" * 50)
    print("DIAGNOSTIC SUMMARY")
    print("=" * 50)
    
    for step, result in results.items():
        status = "PASS" if result else "FAIL"
        print(f"{status} {step}: {bool(result)}")
    
    if results['overall_success']:
        print("\nFULL DIAGNOSTIC PASSED! Ready for mass account creation.")
    else:
        print("\nDiagnostic incomplete. Check failed steps above.")
    
    diagnostic.save_diagnostic_results(results)

if __name__ == "__main__":
    main()
