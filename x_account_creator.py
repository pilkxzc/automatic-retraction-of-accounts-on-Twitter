#!/usr/bin/env python3
"""
X (Twitter) Account Creator with Proxy Support
Automated account creation and management system
"""

import requests
import json
import random
import string
import time
from datetime import datetime
import pytz
import logging
from typing import Dict, List, Optional, Tuple
import threading
from dataclasses import dataclass
import os

@dataclass
class ProxyConfig:
    """Proxy configuration structure"""
    host: str
    port: int
    username: str
    password: str
    
    def to_dict(self) -> Dict[str, str]:
        return {
            'http': f'http://{self.username}:{self.password}@{self.host}:{self.port}',
            'https': f'http://{self.username}:{self.password}@{self.host}:{self.port}'
        }

@dataclass
class AccountData:
    """Account information structure"""
    username: str
    email: str
    password: str
    phone: Optional[str] = None
    proxy: Optional[ProxyConfig] = None
    created_at: Optional[datetime] = None
    status: str = "pending"
    csrf_token: Optional[str] = None
    auth_token: Optional[str] = None

class XAccountCreator:
    """Main class for X account creation and management"""
    
    def __init__(self, config_file: str = "config.json"):
        self.config_file = config_file
        self.proxies: List[ProxyConfig] = []
        self.accounts: List[AccountData] = []
        self.session_pool: Dict[str, requests.Session] = {}
        self.setup_logging()
        self.load_config()
        
    def setup_logging(self):
        """Configure logging system"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('x_accounts.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def load_config(self):
        """Load configuration from file"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.load_proxies(config.get('proxies', []))
            else:
                self.create_default_config()
        except Exception as e:
            self.logger.error(f"Error loading config: {e}")
            self.create_default_config()
    
    def create_default_config(self):
        """Create default configuration file"""
        default_config = {
            "proxies": [
                "45.158.61.63:46130:RQQ6C0VF:MZH4VXZU"
            ],
            "settings": {
                "delay_between_requests": 2,
                "max_retries": 3,
                "timeout": 30
            }
        }
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(default_config, f, indent=2, ensure_ascii=False)
        self.logger.info(f"Created default config file: {self.config_file}")
    
    def load_proxies(self, proxy_strings: List[str]):
        """Load proxy configurations from strings"""
        for proxy_str in proxy_strings:
            try:
                parts = proxy_str.split(':')
                if len(parts) == 4:
                    proxy = ProxyConfig(
                        host=parts[0],
                        port=int(parts[1]),
                        username=parts[2],
                        password=parts[3]
                    )
                    self.proxies.append(proxy)
                    self.logger.info(f"Loaded proxy: {proxy.host}:{proxy.port}")
            except Exception as e:
                self.logger.error(f"Error parsing proxy {proxy_str}: {e}")
    
    def get_random_proxy(self) -> Optional[ProxyConfig]:
        """Get random proxy from available list"""
        if not self.proxies:
            return None
        return random.choice(self.proxies)
    
    def create_session(self, proxy: Optional[ProxyConfig] = None) -> requests.Session:
        """Create HTTP session with proxy support"""
        session = requests.Session()
        
        # Set headers to mimic real browser
        session.headers.update({
            'User-Agent': self.get_random_user_agent(),
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin',
        })
        
        if proxy:
            session.proxies.update(proxy.to_dict())
            self.logger.info(f"Session created with proxy: {proxy.host}:{proxy.port}")
        
        return session
    
    def get_random_user_agent(self) -> str:
        """Get random user agent string"""
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0'
        ]
        return random.choice(user_agents)
    
    def generate_random_credentials(self) -> Tuple[str, str, str]:
        """Generate random username, email, and password"""
        # Generate username
        username = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
        username = f"user_{username}"
        
        # Generate email
        domains = ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com']
        email = f"{username}@{random.choice(domains)}"
        
        # Generate password
        password = ''.join(random.choices(
            string.ascii_letters + string.digits + "!@#$%^&*", k=12
        ))
        
        return username, email, password
    
    def save_account_data(self, account: AccountData):
        """Save account data to file"""
        filename = "created_accounts.txt"
        with open(filename, 'a', encoding='utf-8') as f:
            f.write(f"Username: {account.username}\n")
            f.write(f"Email: {account.email}\n")
            f.write(f"Password: {account.password}\n")
            f.write(f"Status: {account.status}\n")
            f.write(f"Created: {account.created_at}\n")
            if account.csrf_token:
                f.write(f"CSRF Token: {account.csrf_token}\n")
            if account.auth_token:
                f.write(f"Auth Token: {account.auth_token}\n")
            f.write("-" * 50 + "\n")
        
        self.logger.info(f"Account data saved: {account.username}")
    
    def create_account(self, username: str = None, email: str = None, password: str = None, proxy: Optional[ProxyConfig] = None) -> dict:
        """Create new X account using real API calls"""
        from x_signup_api import XSignupAPI
        from email_handler import EmailHandler
        
        # Use provided credentials or generate new ones
        if not username or not email or not password:
            username, email, password = self.generate_random_credentials()
        
        session = self.create_session(proxy)
        
        try:
            self.logger.info(f"Creating account: {username}")
            
            # Initialize X signup API
            signup_api = XSignupAPI(session, proxy)
            
            # Step 1: Get guest token
            guest_token = signup_api.get_guest_token()
            if not guest_token:
                return {'success': False, 'error': 'Failed to get guest token'}
            
            # Step 2: Start signup flow
            flow_token = signup_api.start_signup_flow()
            if not flow_token:
                return {'success': False, 'error': 'Failed to start signup flow'}
            
            # Step 3: Submit email
            email_flow_token = signup_api.submit_signup_data(flow_token, email, username)
            if not email_flow_token:
                return {'success': False, 'error': 'Failed to submit email'}
            
            # Step 4: Wait for verification email
            email_handler = EmailHandler()
            verification_code = None
            max_attempts = 30
            
            for attempt in range(max_attempts):
                emails = email_handler.check_emails(email)
                if emails and emails.get('success') and emails.get('emails'):
                    for email_msg in emails['emails']:
                        code = email_handler.extract_verification_code(email_msg.get('content', ''))
                        if code:
                            verification_code = code
                            break
                    if verification_code:
                        break
                time.sleep(10)
            
            if not verification_code:
                return {'success': False, 'error': 'No verification code received'}
            
            # Step 5: Submit verification code
            verified_flow_token = signup_api.submit_verification_code(email_flow_token, verification_code)
            if not verified_flow_token:
                return {'success': False, 'error': 'Failed to verify code'}
            
            # Step 6: Set password
            password_flow_token = signup_api.set_password(verified_flow_token, password)
            if not password_flow_token:
                return {'success': False, 'error': 'Failed to set password'}
            
            # Step 7: Complete signup
            final_result = signup_api.complete_signup(password_flow_token, username)
            if not final_result:
                return {'success': False, 'error': 'Failed to complete signup'}
            
            # Return success with account data
            return {
                'success': True,
                'username': username,
                'email': email,
                'password': password,
                'auth_token': final_result.get('auth_token'),
                'user_id': final_result.get('user_id')
            }
            
        except Exception as e:
            self.logger.error(f"Error creating account {username}: {e}")
            return {'success': False, 'error': str(e)}
    
    def create_multiple_accounts(self, count: int):
        """Create multiple accounts with different proxies"""
        self.logger.info(f"Starting creation of {count} accounts")
        
        for i in range(count):
            proxy = self.get_random_proxy()
            account = self.create_account(proxy)
            
            # Add delay between account creations
            if i < count - 1:
                delay = random.randint(5, 15)
                self.logger.info(f"Waiting {delay} seconds before next account...")
                time.sleep(delay)
        
        self.logger.info(f"Completed account creation process")
    
    def post_tweet(self, account: AccountData, text: str) -> bool:
        """Post tweet using account credentials"""
        if not account.csrf_token or not account.auth_token:
            self.logger.error(f"Missing tokens for account: {account.username}")
            return False
        
        session = self.create_session(account.proxy)
        session.cookies.update({
            'ct0': account.csrf_token,
            'auth_token': account.auth_token
        })
        
        headers = {
            'Authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
            'Content-Type': 'application/json',
            'X-Csrf-Token': account.csrf_token,
        }
        
        payload = {
            "variables": {
                "tweet_text": text,
                "dark_request": False,
                "media": {
                    "media_entities": [],
                    "possibly_sensitive": False
                },
                "semantic_annotation_ids": []
            },
            "features": {
                "tweetypie_unmention_optimization_enabled": True,
                "responsive_web_edit_tweet_api_enabled": True,
                "graphql_is_translatable_rweb_tweet_is_translatable_enabled": True,
                "view_counts_everywhere_api_enabled": True,
                "longform_notetweets_consumption_enabled": True,
                "responsive_web_twitter_article_tweet_consumption_enabled": False,
                "tweet_awards_web_tipping_enabled": False,
                "freedom_of_speech_not_reach_fetch_enabled": True,
                "standardized_nudges_misinfo": True,
                "tweet_with_visibility_results_prefer_gql_limited_actions_policy_enabled": True,
                "longform_notetweets_rich_text_read_enabled": True,
                "longform_notetweets_inline_media_enabled": True,
                "responsive_web_graphql_exclude_directive_enabled": True,
                "verified_phone_label_enabled": False,
                "responsive_web_media_download_video_enabled": False,
                "responsive_web_graphql_skip_user_profile_image_extensions_enabled": False,
                "responsive_web_graphql_timeline_navigation_enabled": True,
                "responsive_web_enhance_cards_enabled": False
            }
        }
        
        try:
            response = session.post(
                'https://x.com/i/api/graphql/mGOM24dT4fPg08ByvrpP2A/CreateTweet',
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                self.logger.info(f"Tweet posted successfully for {account.username}")
                return True
            else:
                self.logger.error(f"Failed to post tweet for {account.username}: {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error posting tweet for {account.username}: {e}")
            return False

def main():
    """Main function"""
    creator = XAccountCreator()
    
    print("X Account Creator")
    print("1. Create single account")
    print("2. Create multiple accounts")
    print("3. Post tweet from existing account")
    print("4. Exit")
    
    choice = input("Select option: ")
    
    if choice == "1":
        account = creator.create_account()
        print(f"Account created: {account.username}")
    
    elif choice == "2":
        count = int(input("How many accounts to create: "))
        creator.create_multiple_accounts(count)
    
    elif choice == "3":
        username = input("Enter username: ")
        text = input("Enter tweet text: ")
        # Find account and post tweet (implementation needed)
        print("Tweet posting feature needs account tokens")
    
    elif choice == "4":
        print("Goodbye!")
    
    else:
        print("Invalid choice")

if __name__ == "__main__":
    main()
