#!/usr/bin/env python3
"""
Browser-based X Account Creator using Selenium
"""

import json
import time
import random
import logging
from datetime import datetime
import pytz
from typing import Optional, Dict

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.proxy import Proxy, ProxyType

from email_handler import EmailHandler

class BrowserAccountCreator:
    def __init__(self, config_file: str = 'config.json'):
        self.config = self.load_config(config_file)
        self.setup_logging()
        self.email_handler = EmailHandler()
        
    def load_config(self, config_file: str) -> dict:
        """Load configuration"""
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
    
    def setup_logging(self):
        """Setup logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('browser_creation.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def create_driver(self, proxy: str = None) -> webdriver.Chrome:
        """Create Chrome driver with proxy"""
        options = Options()
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # Add proxy if provided
        if proxy:
            proxy_parts = proxy.split(':')
            if len(proxy_parts) >= 2:
                proxy_host = proxy_parts[0]
                proxy_port = proxy_parts[1]
                options.add_argument(f'--proxy-server=http://{proxy_host}:{proxy_port}')
                self.logger.info(f"Using proxy: {proxy_host}:{proxy_port}")
        
        # User agent
        options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        driver = webdriver.Chrome(options=options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        return driver
    
    def generate_strong_password(self) -> str:
        """Generate a strong random password"""
        import string
        chars = string.ascii_letters + string.digits + "!@#$%^&*"
        return ''.join(random.choice(chars) for _ in range(12))
    
    def create_account(self, username: str = None, email: str = None, password: str = None) -> Dict:
        """Create account using browser automation"""
        driver = None
        
        try:
            # Get proxy
            proxy_list = self.config.get('proxies', [])
            proxy = random.choice(proxy_list) if proxy_list else None
            
            # Create temporary email if not provided
            if not email:
                email_result = self.email_handler.generate_temp_email()
                if not email_result or not email_result.get('email'):
                    return {'success': False, 'error': 'Failed to create temporary email'}
                email = email_result['email']
            
            # Generate credentials if not provided
            if not username:
                username = f"user_{random.randint(10000, 99999)}"
            if not password:
                password = self.generate_strong_password()
            
            self.logger.info(f"Creating account: {username} with email: {email}")
            
            # Create driver
            driver = self.create_driver(proxy)
            wait = WebDriverWait(driver, 20)
            
            # Navigate to X signup page
            self.logger.info("Navigating to X signup page...")
            driver.get("https://x.com/i/flow/signup")
            time.sleep(3)
            
            # Step 1: Enter email
            self.logger.info("Step 1: Entering email...")
            try:
                email_input = wait.until(EC.presence_of_element_located((By.NAME, "email")))
                email_input.clear()
                email_input.send_keys(email)
                time.sleep(1)
                
                # Click Next
                next_button = driver.find_element(By.XPATH, "//span[text()='Next']/..")
                next_button.click()
                time.sleep(3)
                
            except Exception as e:
                self.logger.error(f"Failed to enter email: {e}")
                return {'success': False, 'error': f'Failed to enter email: {e}'}
            
            # Step 2: Enter name and password
            self.logger.info("Step 2: Entering name and password...")
            try:
                # Enter name
                name_input = wait.until(EC.presence_of_element_located((By.NAME, "name")))
                name_input.clear()
                name_input.send_keys(username)
                time.sleep(1)
                
                # Enter password
                password_input = driver.find_element(By.NAME, "password")
                password_input.clear()
                password_input.send_keys(password)
                time.sleep(1)
                
                # Click Next
                next_button = driver.find_element(By.XPATH, "//span[text()='Next']/..")
                next_button.click()
                time.sleep(3)
                
            except Exception as e:
                self.logger.error(f"Failed to enter name/password: {e}")
                return {'success': False, 'error': f'Failed to enter name/password: {e}'}
            
            # Step 3: Handle verification
            self.logger.info("Step 3: Handling email verification...")
            
            # Wait for verification email
            verification_code = None
            max_attempts = 30
            
            for attempt in range(max_attempts):
                self.logger.info(f"Checking for verification email (attempt {attempt + 1}/{max_attempts})")
                
                emails = self.email_handler.check_emails(email)
                if emails and emails.get('success') and emails.get('emails'):
                    for email_msg in emails['emails']:
                        content = email_msg.get('content', '')
                        code = self.email_handler.extract_verification_code(content)
                        if code:
                            verification_code = code
                            self.logger.info(f"Found verification code: {code}")
                            break
                    
                    if verification_code:
                        break
                        
                time.sleep(10)
            
            if verification_code:
                # Enter verification code
                try:
                    code_input = wait.until(EC.presence_of_element_located((By.NAME, "verfication_code")))
                    code_input.clear()
                    code_input.send_keys(verification_code)
                    time.sleep(1)
                    
                    # Click Next
                    next_button = driver.find_element(By.XPATH, "//span[text()='Next']/..")
                    next_button.click()
                    time.sleep(5)
                    
                except Exception as e:
                    self.logger.warning(f"Could not enter verification code: {e}")
            
            # Step 4: Complete signup
            self.logger.info("Step 4: Completing signup...")
            
            # Wait for completion or additional steps
            time.sleep(5)
            
            # Check if we're on the home page or profile setup
            current_url = driver.current_url
            if "home" in current_url or "welcome" in current_url:
                self.logger.info("Account creation successful!")
                
                # Save account data
                account_data = {
                    'username': username,
                    'email': email,
                    'password': password,
                    'proxy': proxy,
                    'created_at': datetime.now(pytz.UTC).isoformat(),
                    'status': 'created',
                    'signup_method': 'browser'
                }
                
                return {'success': True, **account_data}
            
            else:
                self.logger.warning("Account creation may not be complete")
                return {'success': False, 'error': 'Account creation incomplete'}
                
        except Exception as e:
            self.logger.error(f"Error creating account: {e}")
            return {'success': False, 'error': str(e)}
            
        finally:
            if driver:
                driver.quit()
    
    def create_multiple_accounts(self, count: int) -> list:
        """Create multiple accounts"""
        accounts = []
        
        for i in range(count):
            self.logger.info(f"Creating account {i + 1}/{count}")
            
            result = self.create_account()
            
            if result.get('success'):
                accounts.append(result)
                self.logger.info(f"Account {i + 1} created successfully")
                
                # Save account immediately
                self.save_account(result)
            else:
                self.logger.error(f"Account {i + 1} failed: {result.get('error')}")
            
            # Delay between accounts
            if i < count - 1:
                delay = random.randint(30, 60)
                self.logger.info(f"Waiting {delay}s before next account...")
                time.sleep(delay)
        
        return accounts
    
    def save_account(self, account_data: dict, filename: str = 'browser_accounts.txt'):
        """Save account to file"""
        with open(filename, 'a', encoding='utf-8') as f:
            f.write("=== BROWSER CREATED ACCOUNT ===\n")
            f.write(f"Username: {account_data['username']}\n")
            f.write(f"Email: {account_data['email']}\n")
            f.write(f"Password: {account_data['password']}\n")
            f.write(f"Status: {account_data['status']}\n")
            f.write(f"Created: {account_data['created_at']}\n")
            f.write(f"Method: {account_data['signup_method']}\n")
            if account_data.get('proxy'):
                f.write(f"Proxy: {account_data['proxy']}\n")
            f.write("-" * 50 + "\n\n")

def main():
    print("Browser-based X Account Creator")
    print("Creates real accounts using browser automation")
    print()
    
    creator = BrowserAccountCreator()
    
    while True:
        print("Options:")
        print("1. Create 1 test account")
        print("2. Create 5 accounts")
        print("3. Create 10 accounts")
        print("4. Exit")
        
        try:
            choice = input("Select option: ").strip()
            
            if choice == '1':
                result = creator.create_account()
                if result.get('success'):
                    creator.save_account(result)
                    print(f"SUCCESS! Account created: {result['username']}")
                else:
                    print(f"FAILED: {result.get('error')}")
                    
            elif choice == '2':
                accounts = creator.create_multiple_accounts(5)
                print(f"Created {len(accounts)} accounts successfully")
                
            elif choice == '3':
                accounts = creator.create_multiple_accounts(10)
                print(f"Created {len(accounts)} accounts successfully")
                
            elif choice == '4':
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
