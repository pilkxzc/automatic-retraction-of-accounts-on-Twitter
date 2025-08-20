#!/usr/bin/env python3
"""
Automated X Account Creator - Creates real working accounts
"""

import json
import time
import random
import logging
from datetime import datetime
from typing import List, Dict, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import pytz

from x_account_creator import XAccountCreator
from email_handler import EmailHandler
from x_signup_api import XSignupAPI

class AutomatedAccountCreator:
    def __init__(self, config_file: str = 'config.json'):
        self.config = self.load_config(config_file)
        self.setup_logging()
        
        self.created_accounts = []
        self.failed_accounts = []
        
        # Initialize components
        self.email_handler = EmailHandler()
        
    def load_config(self, config_file: str) -> dict:
        """Load configuration"""
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            self.logger.error(f"Config file {config_file} not found")
            return {}
    
    def setup_logging(self):
        """Setup logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('automated_creation.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def create_single_account(self, account_index: int) -> Optional[Dict]:
        """Create a single working account"""
        try:
            self.logger.info(f"Creating account #{account_index}")
            
            # Get proxy
            proxy_list = self.config.get('proxies', [])
            if not proxy_list:
                self.logger.error("No proxies configured")
                return None
                
            proxy = random.choice(proxy_list)
            
            # Create temporary email
            email_result = self.email_handler.create_temporary_email()
            if not email_result or not email_result.get('success'):
                self.logger.error(f"Failed to create email for account #{account_index}")
                return None
                
            temp_email = email_result['email']
            self.logger.info(f"Created temporary email: {temp_email}")
            
            # Generate credentials
            username = f"user_{random.randint(10000, 99999)}_{account_index}"
            password = self.generate_strong_password()
            
            # Initialize X API
            signup_api = XSignupAPI()
            
            # Step 1: Get guest token
            guest_token = signup_api.get_guest_token()
            if not guest_token:
                self.logger.error(f"Failed to get guest token for account #{account_index}")
                return None
                
            self.logger.info(f"Got guest token for account #{account_index}")
            
            # Step 2: Start signup flow
            flow_token = signup_api.start_signup_flow(guest_token)
            if not flow_token:
                self.logger.error(f"Failed to start signup flow for account #{account_index}")
                return None
                
            self.logger.info(f"Started signup flow for account #{account_index}")
            
            # Step 3: Submit email
            email_flow_token = signup_api.submit_signup_data(flow_token, temp_email, username)
            if not email_flow_token:
                self.logger.error(f"Failed to submit email for account #{account_index}")
                return None
                
            self.logger.info(f"Submitted email for account #{account_index}")
            
            # Step 4: Wait for verification email and extract code
            verification_code = None
            max_attempts = 30
            
            for attempt in range(max_attempts):
                self.logger.info(f"Checking for verification email (attempt {attempt + 1}/{max_attempts})")
                
                emails = self.email_handler.check_emails(temp_email)
                if emails and emails.get('success') and emails.get('emails'):
                    for email in emails['emails']:
                        code = self.email_handler.extract_verification_code(email.get('content', ''))
                        if code:
                            verification_code = code
                            self.logger.info(f"Found verification code: {code}")
                            break
                    
                    if verification_code:
                        break
                        
                time.sleep(10)  # Wait 10 seconds between checks
            
            if not verification_code:
                self.logger.error(f"No verification code received for account #{account_index}")
                return None
            
            # Step 5: Submit verification code
            verified_flow_token = signup_api.submit_verification_code(email_flow_token, verification_code)
            if not verified_flow_token:
                self.logger.error(f"Failed to verify code for account #{account_index}")
                return None
                
            self.logger.info(f"Verified code for account #{account_index}")
            
            # Step 6: Set password
            password_flow_token = signup_api.set_password(verified_flow_token, password)
            if not password_flow_token:
                self.logger.error(f"Failed to set password for account #{account_index}")
                return None
                
            self.logger.info(f"Set password for account #{account_index}")
            
            # Step 7: Complete signup
            final_result = signup_api.complete_signup(password_flow_token, username)
            if not final_result:
                self.logger.error(f"Failed to complete signup for account #{account_index}")
                return None
            
            # Account created successfully
            account_data = {
                'index': account_index,
                'username': username,
                'email': temp_email,
                'password': password,
                'proxy': proxy,
                'created_at': datetime.now(pytz.UTC).isoformat(),
                'status': 'created',
                'auth_token': final_result.get('auth_token'),
                'user_id': final_result.get('user_id')
            }
            
            self.logger.info(f"✅ Account #{account_index} created successfully: {username}")
            return account_data
            
        except Exception as e:
            self.logger.error(f"Error creating account #{account_index}: {e}")
            return None
    
    def generate_strong_password(self) -> str:
        """Generate a strong random password"""
        import string
        chars = string.ascii_letters + string.digits + "!@#$%^&*"
        return ''.join(random.choice(chars) for _ in range(12))
    
    def create_accounts_batch(self, num_accounts: int, max_workers: int = 3) -> List[Dict]:
        """Create multiple accounts in parallel"""
        self.logger.info(f"Creating {num_accounts} accounts with {max_workers} workers")
        
        accounts = []
        failed = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_index = {
                executor.submit(self.create_single_account, i): i 
                for i in range(num_accounts)
            }
            
            # Process completed tasks
            for future in as_completed(future_to_index):
                index = future_to_index[future]
                try:
                    result = future.result()
                    if result:
                        accounts.append(result)
                        self.created_accounts.append(result)
                    else:
                        failed.append(index)
                        self.failed_accounts.append(index)
                        
                except Exception as e:
                    self.logger.error(f"Account #{index} failed with exception: {e}")
                    failed.append(index)
                    self.failed_accounts.append(index)
                
                # Add delay between account creations
                time.sleep(random.randint(5, 15))
        
        self.logger.info(f"Batch completed: {len(accounts)} successful, {len(failed)} failed")
        return accounts
    
    def save_accounts(self, accounts: List[Dict], filename: str = 'working_accounts.txt'):
        """Save working accounts to file"""
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("=== WORKING X ACCOUNTS ===\n\n")
            
            for account in accounts:
                f.write(f"Account #{account['index']}\n")
                f.write(f"Username: {account['username']}\n")
                f.write(f"Email: {account['email']}\n")
                f.write(f"Password: {account['password']}\n")
                f.write(f"Status: {account['status']}\n")
                f.write(f"Created: {account['created_at']}\n")
                if account.get('auth_token'):
                    f.write(f"Auth Token: {account['auth_token']}\n")
                if account.get('user_id'):
                    f.write(f"User ID: {account['user_id']}\n")
                f.write("-" * 50 + "\n\n")
    
    def create_mass_accounts(self, total_accounts: int, batch_size: int = 10):
        """Create mass accounts in batches"""
        self.logger.info(f"Starting mass creation: {total_accounts} accounts")
        
        all_accounts = []
        batches = (total_accounts + batch_size - 1) // batch_size
        
        for batch_num in range(batches):
            current_batch_size = min(batch_size, total_accounts - batch_num * batch_size)
            
            self.logger.info(f"Processing batch {batch_num + 1}/{batches} ({current_batch_size} accounts)")
            
            batch_accounts = self.create_accounts_batch(current_batch_size)
            all_accounts.extend(batch_accounts)
            
            # Save progress after each batch
            self.save_accounts(all_accounts, f'working_accounts_batch_{batch_num + 1}.txt')
            
            # Delay between batches
            if batch_num < batches - 1:
                delay = random.randint(60, 120)
                self.logger.info(f"Waiting {delay}s before next batch...")
                time.sleep(delay)
        
        # Save final results
        self.save_accounts(all_accounts, 'working_accounts_final.txt')
        
        self.logger.info(f"Mass creation completed!")
        self.logger.info(f"Total successful: {len(all_accounts)}")
        self.logger.info(f"Total failed: {len(self.failed_accounts)}")
        self.logger.info(f"Success rate: {len(all_accounts)/(len(all_accounts) + len(self.failed_accounts))*100:.1f}%")
        
        return all_accounts

def main():
    print("Automated X Account Creator")
    print("Creates real working accounts with full verification")
    print()
    
    creator = AutomatedAccountCreator()
    
    while True:
        print("Options:")
        print("1. Create 1 test account")
        print("2. Create 5 accounts")
        print("3. Create 10 accounts")
        print("4. Create 50 accounts")
        print("5. Create 100 accounts")
        print("6. Exit")
        
        try:
            choice = input("Select option: ").strip()
            
            if choice == '1':
                accounts = creator.create_accounts_batch(1)
                if accounts:
                    creator.save_accounts(accounts)
                    print(f"Created {len(accounts)} working account(s)")
                
            elif choice == '2':
                accounts = creator.create_mass_accounts(5, batch_size=5)
                print(f"Created {len(accounts)} working account(s)")
                
            elif choice == '3':
                accounts = creator.create_mass_accounts(10, batch_size=5)
                print(f"Created {len(accounts)} working account(s)")
                
            elif choice == '4':
                accounts = creator.create_mass_accounts(50, batch_size=10)
                print(f"Created {len(accounts)} working account(s)")
                
            elif choice == '5':
                accounts = creator.create_mass_accounts(100, batch_size=10)
                print(f"Created {len(accounts)} working account(s)")
                
            elif choice == '6':
                print("Exiting...")
                break
                
            else:
                print("Invalid option")
                
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()
