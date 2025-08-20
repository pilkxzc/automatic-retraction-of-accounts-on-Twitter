#!/usr/bin/env python3
"""
X Account Manager - Simplified working version
Focuses on proxy management, session handling, and tweet posting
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
    csrf_token: Optional[str] = None
    auth_token: Optional[str] = None
    proxy: Optional[ProxyConfig] = None
    created_at: Optional[datetime] = None
    status: str = "manual"

class XAccountManager:
    """Simplified X account manager focusing on working functionality"""
    
    def __init__(self, config_file: str = "config.json"):
        self.config_file = config_file
        self.proxies: List[ProxyConfig] = []
        self.accounts: List[AccountData] = []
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
    
    def test_api_connectivity(self) -> bool:
        """Test basic API connectivity"""
        try:
            proxy = self.get_random_proxy()
            session = self.create_session(proxy)
            
            # Test guest token
            headers = {
                'authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
                'content-type': 'application/json',
            }
            
            response = session.post(
                'https://api.x.com/1.1/guest/activate.json',
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                self.logger.info("API connectivity test passed")
                return True
            else:
                self.logger.error(f"API connectivity test failed: {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"API connectivity test error: {e}")
            return False
    
    def add_manual_account(self, username: str, email: str, password: str, 
                          csrf_token: str = "", auth_token: str = "") -> AccountData:
        """Add manually created account to the system"""
        account = AccountData(
            username=username,
            email=email,
            password=password,
            csrf_token=csrf_token,
            auth_token=auth_token,
            proxy=self.get_random_proxy(),
            created_at=datetime.now(pytz.UTC),
            status="manual"
        )
        
        self.accounts.append(account)
        self.save_account_data(account)
        self.logger.info(f"Manual account added: {username}")
        return account
    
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
    
    def load_existing_accounts(self) -> List[AccountData]:
        """Load accounts from file"""
        accounts = []
        filename = "created_accounts.txt"
        
        if not os.path.exists(filename):
            return accounts
        
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                content = f.read()
                account_blocks = content.split('-' * 50)
                
                for block in account_blocks:
                    if 'Username:' in block:
                        lines = block.strip().split('\n')
                        account_data = {}
                        
                        for line in lines:
                            if ':' in line:
                                key, value = line.split(':', 1)
                                account_data[key.strip()] = value.strip()
                        
                        if 'Username' in account_data:
                            account = AccountData(
                                username=account_data.get('Username', ''),
                                email=account_data.get('Email', ''),
                                password=account_data.get('Password', ''),
                                csrf_token=account_data.get('CSRF Token', ''),
                                auth_token=account_data.get('Auth Token', ''),
                                status=account_data.get('Status', 'loaded')
                            )
                            accounts.append(account)
            
            self.logger.info(f"Loaded {len(accounts)} existing accounts")
            return accounts
            
        except Exception as e:
            self.logger.error(f"Error loading accounts: {e}")
            return []

def main():
    """Main function"""
    manager = XAccountManager()
    
    print("X Account Manager")
    print("1. Test API connectivity")
    print("2. Add manual account")
    print("3. Post tweet from account")
    print("4. Load existing accounts")
    print("5. Exit")
    
    choice = input("Select option: ")
    
    if choice == "1":
        if manager.test_api_connectivity():
            print("✅ API connectivity test passed")
        else:
            print("❌ API connectivity test failed")
    
    elif choice == "2":
        username = input("Enter username: ")
        email = input("Enter email: ")
        password = input("Enter password: ")
        csrf_token = input("Enter CSRF token (optional): ")
        auth_token = input("Enter auth token (optional): ")
        
        account = manager.add_manual_account(username, email, password, csrf_token, auth_token)
        print(f"Account added: {account.username}")
    
    elif choice == "3":
        accounts = manager.load_existing_accounts()
        if not accounts:
            print("No accounts found")
            return
        
        print("Available accounts:")
        for i, acc in enumerate(accounts):
            print(f"{i+1}. {acc.username}")
        
        try:
            acc_choice = int(input("Select account: ")) - 1
            if 0 <= acc_choice < len(accounts):
                text = input("Enter tweet text: ")
                if manager.post_tweet(accounts[acc_choice], text):
                    print("✅ Tweet posted successfully")
                else:
                    print("❌ Failed to post tweet")
            else:
                print("Invalid account selection")
        except ValueError:
            print("Invalid input")
    
    elif choice == "4":
        accounts = manager.load_existing_accounts()
        print(f"Loaded {len(accounts)} accounts")
        for acc in accounts:
            print(f"- {acc.username} ({acc.status})")
    
    elif choice == "5":
        print("Goodbye!")
    
    else:
        print("Invalid choice")

if __name__ == "__main__":
    main()
