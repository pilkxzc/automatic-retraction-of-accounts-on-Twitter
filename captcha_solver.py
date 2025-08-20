#!/usr/bin/env python3
"""
Captcha solving integration for X account creation
Supports 2captcha and other captcha solving services
"""

import requests
import time
import base64
from typing import Optional, Dict
import logging

class CaptchaSolver:
    """Handle captcha solving using external services"""
    
    def __init__(self, service: str = "2captcha", api_key: str = ""):
        self.service = service
        self.api_key = api_key
        self.logger = logging.getLogger(__name__)
        
        if service == "2captcha":
            self.submit_url = "http://2captcha.com/in.php"
            self.result_url = "http://2captcha.com/res.php"
        elif service == "anticaptcha":
            self.submit_url = "https://api.anti-captcha.com/createTask"
            self.result_url = "https://api.anti-captcha.com/getTaskResult"
    
    def solve_recaptcha_v2(self, site_key: str, page_url: str) -> Optional[str]:
        """Solve reCAPTCHA v2"""
        if self.service == "2captcha":
            return self._solve_2captcha_recaptcha_v2(site_key, page_url)
        elif self.service == "anticaptcha":
            return self._solve_anticaptcha_recaptcha_v2(site_key, page_url)
        return None
    
    def solve_funcaptcha(self, public_key: str, page_url: str) -> Optional[str]:
        """Solve FunCaptcha (Arkose Labs)"""
        if self.service == "2captcha":
            return self._solve_2captcha_funcaptcha(public_key, page_url)
        return None
    
    def solve_image_captcha(self, image_data: bytes) -> Optional[str]:
        """Solve image-based captcha"""
        if self.service == "2captcha":
            return self._solve_2captcha_image(image_data)
        return None
    
    def _solve_2captcha_recaptcha_v2(self, site_key: str, page_url: str) -> Optional[str]:
        """Solve reCAPTCHA v2 using 2captcha"""
        try:
            # Submit captcha
            submit_data = {
                'key': self.api_key,
                'method': 'userrecaptcha',
                'googlekey': site_key,
                'pageurl': page_url,
                'json': 1
            }
            
            response = requests.post(self.submit_url, data=submit_data, timeout=30)
            result = response.json()
            
            if result.get('status') != 1:
                self.logger.error(f"2captcha submit error: {result.get('error_text')}")
                return None
            
            captcha_id = result.get('request')
            self.logger.info(f"Captcha submitted to 2captcha: {captcha_id}")
            
            # Wait for solution
            for attempt in range(30):  # Wait up to 5 minutes
                time.sleep(10)
                
                result_data = {
                    'key': self.api_key,
                    'action': 'get',
                    'id': captcha_id,
                    'json': 1
                }
                
                response = requests.get(self.result_url, params=result_data, timeout=30)
                result = response.json()
                
                if result.get('status') == 1:
                    solution = result.get('request')
                    self.logger.info("Captcha solved successfully")
                    return solution
                elif result.get('error_text') == 'CAPCHA_NOT_READY':
                    continue
                else:
                    self.logger.error(f"2captcha error: {result.get('error_text')}")
                    return None
            
            self.logger.error("Captcha solving timeout")
            return None
            
        except Exception as e:
            self.logger.error(f"Error solving captcha: {e}")
            return None
    
    def _solve_2captcha_funcaptcha(self, public_key: str, page_url: str) -> Optional[str]:
        """Solve FunCaptcha using 2captcha"""
        try:
            submit_data = {
                'key': self.api_key,
                'method': 'funcaptcha',
                'publickey': public_key,
                'pageurl': page_url,
                'json': 1
            }
            
            response = requests.post(self.submit_url, data=submit_data, timeout=30)
            result = response.json()
            
            if result.get('status') != 1:
                self.logger.error(f"2captcha funcaptcha error: {result.get('error_text')}")
                return None
            
            captcha_id = result.get('request')
            self.logger.info(f"FunCaptcha submitted: {captcha_id}")
            
            # Wait for solution
            for attempt in range(30):
                time.sleep(10)
                
                result_data = {
                    'key': self.api_key,
                    'action': 'get',
                    'id': captcha_id,
                    'json': 1
                }
                
                response = requests.get(self.result_url, params=result_data, timeout=30)
                result = response.json()
                
                if result.get('status') == 1:
                    solution = result.get('request')
                    self.logger.info("FunCaptcha solved successfully")
                    return solution
                elif result.get('error_text') == 'CAPCHA_NOT_READY':
                    continue
                else:
                    self.logger.error(f"FunCaptcha error: {result.get('error_text')}")
                    return None
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error solving FunCaptcha: {e}")
            return None
    
    def _solve_2captcha_image(self, image_data: bytes) -> Optional[str]:
        """Solve image captcha using 2captcha"""
        try:
            # Encode image to base64
            image_b64 = base64.b64encode(image_data).decode('utf-8')
            
            submit_data = {
                'key': self.api_key,
                'method': 'base64',
                'body': image_b64,
                'json': 1
            }
            
            response = requests.post(self.submit_url, data=submit_data, timeout=30)
            result = response.json()
            
            if result.get('status') != 1:
                self.logger.error(f"2captcha image error: {result.get('error_text')}")
                return None
            
            captcha_id = result.get('request')
            
            # Wait for solution
            for attempt in range(20):
                time.sleep(5)
                
                result_data = {
                    'key': self.api_key,
                    'action': 'get',
                    'id': captcha_id,
                    'json': 1
                }
                
                response = requests.get(self.result_url, params=result_data, timeout=30)
                result = response.json()
                
                if result.get('status') == 1:
                    solution = result.get('request')
                    self.logger.info("Image captcha solved successfully")
                    return solution
                elif result.get('error_text') == 'CAPCHA_NOT_READY':
                    continue
                else:
                    self.logger.error(f"Image captcha error: {result.get('error_text')}")
                    return None
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error solving image captcha: {e}")
            return None
    
    def _solve_anticaptcha_recaptcha_v2(self, site_key: str, page_url: str) -> Optional[str]:
        """Solve reCAPTCHA v2 using AntiCaptcha"""
        try:
            # Create task
            task_data = {
                "clientKey": self.api_key,
                "task": {
                    "type": "NoCaptchaTaskProxyless",
                    "websiteURL": page_url,
                    "websiteKey": site_key
                }
            }
            
            response = requests.post(self.submit_url, json=task_data, timeout=30)
            result = response.json()
            
            if result.get('errorId') != 0:
                self.logger.error(f"AntiCaptcha error: {result.get('errorDescription')}")
                return None
            
            task_id = result.get('taskId')
            self.logger.info(f"Task created: {task_id}")
            
            # Wait for solution
            for attempt in range(30):
                time.sleep(10)
                
                result_data = {
                    "clientKey": self.api_key,
                    "taskId": task_id
                }
                
                response = requests.post(self.result_url, json=result_data, timeout=30)
                result = response.json()
                
                if result.get('status') == 'ready':
                    solution = result.get('solution', {}).get('gRecaptchaResponse')
                    self.logger.info("AntiCaptcha solved successfully")
                    return solution
                elif result.get('status') == 'processing':
                    continue
                else:
                    self.logger.error(f"AntiCaptcha error: {result.get('errorDescription')}")
                    return None
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error with AntiCaptcha: {e}")
            return None
