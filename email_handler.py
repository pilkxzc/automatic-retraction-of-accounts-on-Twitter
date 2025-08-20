#!/usr/bin/env python3
"""
Email handling for X account creation
Supports temporary email services for verification
"""

import requests
import json
import time
import random
import string
from typing import Optional, Dict, List
import logging

class EmailHandler:
    """Handle temporary email creation and verification"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.session = requests.Session()
        
    def generate_temp_email(self, service: str = "guerrillamail") -> Optional[Dict]:
        """Generate temporary email address"""
        if service == "guerrillamail":
            return self._guerrillamail_create()
        elif service == "tempmail":
            return self._tempmail_create()
        else:
            return self._random_email()
    
    def _guerrillamail_create(self) -> Optional[Dict]:
        """Create email using GuerrillaMail service"""
        try:
            # Get session ID
            response = self.session.get(
                "https://www.guerrillamail.com/ajax.php?f=get_email_address",
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "email": data.get("email_addr"),
                    "service": "guerrillamail",
                    "session_id": data.get("sid_token"),
                    "created_at": time.time()
                }
        except Exception as e:
            self.logger.error(f"GuerrillaMail error: {e}")
        
        return None
    
    def _tempmail_create(self) -> Optional[Dict]:
        """Create email using TempMail service"""
        try:
            # Generate random email
            username = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
            domains = ["@tempmail.org", "@guerrillamail.com", "@10minutemail.com"]
            email = username + random.choice(domains)
            
            return {
                "email": email,
                "service": "tempmail",
                "username": username,
                "created_at": time.time()
            }
        except Exception as e:
            self.logger.error(f"TempMail error: {e}")
        
        return None
    
    def _random_email(self) -> Dict:
        """Generate random email address"""
        username = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
        domains = ["gmail.com", "yahoo.com", "hotmail.com", "outlook.com"]
        email = f"{username}@{random.choice(domains)}"
        
        return {
            "email": email,
            "service": "random",
            "username": username,
            "created_at": time.time()
        }
    
    def check_verification_email(self, email_data: Dict, timeout: int = 300) -> Optional[str]:
        """Check for verification email and extract verification link"""
        service = email_data.get("service")
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                if service == "guerrillamail":
                    link = self._check_guerrillamail(email_data)
                elif service == "tempmail":
                    link = self._check_tempmail(email_data)
                else:
                    self.logger.warning(f"Cannot check emails for service: {service}")
                    return None
                
                if link:
                    return link
                
                time.sleep(5)  # Check every 5 seconds
                
            except Exception as e:
                self.logger.error(f"Error checking email: {e}")
                time.sleep(5)
        
        return None
    
    def _check_guerrillamail(self, email_data: Dict) -> Optional[str]:
        """Check GuerrillaMail inbox for verification email"""
        try:
            response = self.session.get(
                f"https://www.guerrillamail.com/ajax.php?f=get_email_list&offset=0&sid_token={email_data['session_id']}",
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                emails = data.get("list", [])
                
                for email in emails:
                    sender = email.get("mail_from", "").lower()
                    subject = email.get("mail_subject", "").lower()
                    
                    # Check for X/Twitter emails
                    if any(keyword in sender for keyword in ["twitter", "x.com", "noreply"]) or \
                       any(keyword in subject for keyword in ["verify", "confirm", "code", "twitter", "x"]):
                        
                        # Get email content
                        email_id = email.get("mail_id")
                        content_response = self.session.get(
                            f"https://www.guerrillamail.com/ajax.php?f=fetch_email&email_id={email_id}&sid_token={email_data['session_id']}",
                            timeout=10
                        )
                        
                        if content_response.status_code == 200:
                            content_data = content_response.json()
                            body = content_data.get("mail_body", "")
                            
                            self.logger.info(f"Found email from: {sender}")
                            self.logger.info(f"Subject: {subject}")
                            
                            # Extract verification codes and links
                            verification_info = self._extract_verification_info(body)
                            
                            if verification_info:
                                return verification_info
        
        except Exception as e:
            self.logger.error(f"GuerrillaMail check error: {e}")
        
        return None
    
    def _extract_verification_info(self, email_body: str) -> Optional[str]:
        """Extract verification code or link from email body"""
        import re
        
        # Patterns for verification codes (6-8 digits/characters)
        code_patterns = [
            r'verification code[:\s]*([A-Z0-9]{6,8})',
            r'confirm.*code[:\s]*([A-Z0-9]{6,8})',
            r'your code[:\s]*([A-Z0-9]{6,8})',
            r'code[:\s]*([A-Z0-9]{6,8})',
            r'([A-Z0-9]{6,8})',  # Generic 6-8 character codes
        ]
        
        # Patterns for verification links
        link_patterns = [
            r'https://[^\s<>"]+verify[^\s<>"]*',
            r'https://[^\s<>"]+confirm[^\s<>"]*',
            r'https://[^\s<>"]+activation[^\s<>"]*',
            r'https://twitter\.com[^\s<>"]*',
            r'https://x\.com[^\s<>"]*',
        ]
        
        # First try to find verification codes
        for pattern in code_patterns:
            matches = re.findall(pattern, email_body, re.IGNORECASE)
            if matches:
                code = matches[0]
                if len(code) >= 6:  # Valid verification code length
                    self.logger.info(f"Found verification code: {code}")
                    return code
        
        # Then try to find verification links
        for pattern in link_patterns:
            matches = re.findall(pattern, email_body, re.IGNORECASE)
            if matches:
                link = matches[0]
                self.logger.info(f"Found verification link: {link}")
                return link
        
        # Log email content for debugging if nothing found
        self.logger.warning("No verification code/link found in email")
        self.logger.debug(f"Email content: {email_body[:500]}...")
        
        return None
    
    def _check_tempmail(self, email_data: Dict) -> Optional[str]:
        """Check TempMail inbox (placeholder implementation)"""
        # This would require specific TempMail API implementation
        self.logger.info("TempMail inbox checking not implemented")
        return None
