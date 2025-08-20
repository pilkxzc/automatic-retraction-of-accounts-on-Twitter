#!/usr/bin/env python3
"""
Mass X Account Creator - Alternative approach
Uses browser automation for reliable account creation at scale
"""

import requests
import json
import time
import random
import string
import threading
from datetime import datetime
import pytz
import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from email_handler import EmailHandler
from x_account_creator import XAccountCreator, ProxyConfig, AccountData

class MassAccountCreator:
    """Mass account creation system for 1000+ accounts"""
    
    def __init__(self, config_file: str = "config.json"):
        self.config_file = config_file
        self.creator = XAccountCreator(config_file)
        self.accounts_created = []
        self.failed_attempts = []
        self.setup_logging()
        
    def setup_logging(self):
        """Setup logging for mass creation"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(threadName)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('mass_creation.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def create_account_batch(self, batch_size: int = 10, max_workers: int = 5) -> List[AccountData]:
        """Create batch of accounts using threading"""
        self.logger.info(f"Starting batch creation: {batch_size} accounts with {max_workers} workers")
        
        accounts = []
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit tasks
            futures = []
            for i in range(batch_size):
                future = executor.submit(self.create_single_account_safe, i)
                futures.append(future)
                
                # Add delay between submissions to avoid overwhelming
                time.sleep(random.uniform(1, 3))
            
            # Collect results
            for future in as_completed(futures):
                try:
                    account = future.result(timeout=600)  # 10 minute timeout per account
                    if account:
                        accounts.append(account)
                        self.accounts_created.append(account)
                except Exception as e:
                    self.logger.error(f"Account creation failed: {e}")
                    self.failed_attempts.append(str(e))
        
        return accounts
    
    def create_single_account_safe(self, account_index: int) -> Optional[AccountData]:
        """Safely create single account with error handling"""
        try:
            self.logger.info(f"Creating account #{account_index}")
            
            # Get unique proxy for this account
            proxy = self.creator.get_random_proxy()
            
            # Generate account data
            username, email, password = self.creator.generate_random_credentials()
            username = f"{username}_{account_index}"  # Make unique
            
            # Create account using API approach
            account = self.attempt_api_creation(username, email, password, proxy)
            
            if account and account.status == "created":
                self.logger.info(f"Account #{account_index} created successfully: {username}")
                return account
            else:
                # Fallback to manual account template
                account = self.create_manual_account_template(username, email, password, proxy)
                self.logger.info(f"Account #{account_index} template created: {username}")
                return account
                
        except Exception as e:
            self.logger.error(f"Error creating account #{account_index}: {e}")
            return None
    
    def attempt_api_creation(self, username: str, email: str, password: str, proxy: ProxyConfig) -> Optional[AccountData]:
        """Attempt full API-based account creation"""
        try:
            self.logger.info(f"Attempting full API creation for {username}")
            
            # Create account using the main creator
            result = self.creator.create_account(username, email, password)
            
            if result and result.get('success'):
                account = AccountData(
                    username=username,
                    email=email,
                    password=password,
                    proxy=proxy,
                    created_at=datetime.now(pytz.UTC),
                    status="created",
                    auth_token=result.get('auth_token'),
                    user_id=result.get('user_id')
                )
                self.logger.info(f"API creation successful for {username}")
                return account
            else:
                self.logger.warning(f"API creation failed for {username}: {result.get('error', 'Unknown error')}")
                return None
                
        except Exception as e:
            self.logger.error(f"API creation error for {username}: {e}")
            return None
    
    def create_manual_account_template(self, username: str, email: str, password: str, proxy: ProxyConfig) -> AccountData:
        """Create account template for manual completion"""
        account = AccountData(
            username=username,
            email=email,
            password=password,
            proxy=proxy,
            created_at=datetime.now(pytz.UTC),
            status="template_ready"
        )
        
        # Save to file for manual processing
        self.save_account_template(account)
        return account
    
    def save_account_template(self, account: AccountData):
        """Save account template for manual completion"""
        filename = "account_templates.txt"
        with open(filename, 'a', encoding='utf-8') as f:
            f.write(f"=== ACCOUNT TEMPLATE ===\n")
            f.write(f"Username: {account.username}\n")
            f.write(f"Email: {account.email}\n")
            f.write(f"Password: {account.password}\n")
            f.write(f"Proxy: {account.proxy.host}:{account.proxy.port} ({account.proxy.username}:{account.proxy.password})\n")
            f.write(f"Created: {account.created_at}\n")
            f.write(f"Status: {account.status}\n")
            f.write(f"\n--- MANUAL STEPS ---\n")
            f.write(f"1. Use proxy: {account.proxy.host}:{account.proxy.port}\n")
            f.write(f"2. Go to: https://x.com/i/flow/signup\n")
            f.write(f"3. Enter email: {account.email}\n")
            f.write(f"4. Enter password: {account.password}\n")
            f.write(f"5. Choose username: {account.username}\n")
            f.write(f"6. Complete verification\n")
            f.write(f"7. Extract tokens and update system\n")
            f.write("-" * 50 + "\n\n")
    
    def create_mass_accounts(self, total_accounts: int, batch_size: int = 50, max_workers: int = 10):
        """Create mass accounts in batches"""
        self.logger.info(f"Starting mass creation: {total_accounts} accounts")
        
        batches = (total_accounts + batch_size - 1) // batch_size
        
        for batch_num in range(batches):
            current_batch_size = min(batch_size, total_accounts - batch_num * batch_size)
            
            self.logger.info(f"Processing batch {batch_num + 1}/{batches} ({current_batch_size} accounts)")
            
            batch_accounts = self.create_account_batch(current_batch_size, max_workers)
            
            self.logger.info(f"Batch {batch_num + 1} completed: {len(batch_accounts)} accounts")
            
            # Save progress
            self.save_progress_report()
            
            # Delay between batches
            if batch_num < batches - 1:
                delay = random.randint(30, 60)
                self.logger.info(f"Waiting {delay}s before next batch...")
                time.sleep(delay)
        
        self.logger.info(f"Mass creation completed: {len(self.accounts_created)} successful, {len(self.failed_attempts)} failed")
    
    def save_progress_report(self):
        """Save progress report"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'accounts_created': len(self.accounts_created),
            'failed_attempts': len(self.failed_attempts),
            'success_rate': len(self.accounts_created) / (len(self.accounts_created) + len(self.failed_attempts)) * 100 if (len(self.accounts_created) + len(self.failed_attempts)) > 0 else 0,
            'accounts': [
                {
                    'username': acc.username,
                    'email': acc.email,
                    'status': acc.status,
                    'created_at': acc.created_at.isoformat() if acc.created_at else None
                }
                for acc in self.accounts_created
            ]
        }
        
        with open('mass_creation_progress.json', 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
    
    def generate_proxy_config_file(self, proxy_list: List[str]):
        """Generate proxy configuration for mass creation"""
        config = {
            "proxies": proxy_list,
            "mass_creation": {
                "batch_size": 50,
                "max_workers": 10,
                "delay_between_batches": 45,
                "account_creation_timeout": 600,
                "retry_attempts": 3
            },
            "email_services": [
                "guerrillamail",
                "tempmail",
                "10minutemail"
            ]
        }
        
        with open('mass_config.json', 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        self.logger.info("Mass creation config generated: mass_config.json")
    
    def load_existing_templates(self) -> List[Dict]:
        """Load existing account templates for completion"""
        templates = []
        filename = "account_templates.txt"
        
        if not os.path.exists(filename):
            return templates
        
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                content = f.read()
                template_blocks = content.split('=== ACCOUNT TEMPLATE ===')
                
                for block in template_blocks[1:]:  # Skip first empty block
                    if 'Username:' in block:
                        lines = block.strip().split('\n')
                        template = {}
                        
                        for line in lines:
                            if ':' in line and not line.startswith('---'):
                                key, value = line.split(':', 1)
                                template[key.strip()] = value.strip()
                        
                        if 'Username' in template:
                            templates.append(template)
            
            self.logger.info(f"Loaded {len(templates)} account templates")
            return templates
            
        except Exception as e:
            self.logger.error(f"Error loading templates: {e}")
            return []

def main():
    """Main function"""
    creator = MassAccountCreator()
    
    print("Mass X Account Creator")
    print("1. Create account templates (10)")
    print("2. Create account templates (100)")
    print("3. Create account templates (1000)")
    print("4. Load existing templates")
    print("5. Generate proxy config")
    print("6. Exit")
    
    choice = input("Select option: ")
    
    if choice == "1":
        creator.create_mass_accounts(10, batch_size=5, max_workers=3)
    elif choice == "2":
        creator.create_mass_accounts(100, batch_size=20, max_workers=5)
    elif choice == "3":
        creator.create_mass_accounts(1000, batch_size=50, max_workers=10)
    elif choice == "4":
        templates = creator.load_existing_templates()
        print(f"Found {len(templates)} templates")
        for i, template in enumerate(templates[:5]):  # Show first 5
            print(f"{i+1}. {template.get('Username', 'N/A')} - {template.get('Status', 'N/A')}")
    elif choice == "5":
        proxy_list = [
            "45.158.61.63:46130:RQQ6C0VF:MZH4VXZU",
            # Add more proxies here
        ]
        creator.generate_proxy_config_file(proxy_list)
        print("Proxy config generated")
    elif choice == "6":
        print("Goodbye!")
    else:
        print("Invalid choice")

if __name__ == "__main__":
    main()
