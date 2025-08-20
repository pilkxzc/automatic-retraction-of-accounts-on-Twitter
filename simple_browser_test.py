#!/usr/bin/env python3
"""
Simple browser test for X account creation
"""

import json
import time
import random
import logging
from datetime import datetime
import pytz

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

from email_handler import EmailHandler

def create_test_account():
    """Create one test account using browser"""
    
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    driver = None
    
    try:
        # Create temporary email
        email_handler = EmailHandler()
        email_result = email_handler.generate_temp_email()
        if not email_result or not email_result.get('email'):
            print("Failed to create temporary email")
            return None
            
        temp_email = email_result['email']
        username = f"testuser_{random.randint(10000, 99999)}"
        password = "TestPass123!"
        
        print(f"Creating account with:")
        print(f"Email: {temp_email}")
        print(f"Username: {username}")
        print(f"Password: {password}")
        
        # Setup Chrome driver
        options = Options()
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        driver = webdriver.Chrome(options=options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        # Navigate to X signup
        print("Opening X signup page...")
        driver.get("https://x.com/i/flow/signup")
        time.sleep(8)  # Longer wait for dynamic content
        
        # Wait for page to fully load
        print("Waiting for page to load...")
        wait.until(lambda driver: driver.execute_script("return document.readyState") == "complete")
        time.sleep(3)
        
        # Take screenshot for debugging
        driver.save_screenshot("signup_page.png")
        print("Screenshot saved as signup_page.png")
        
        # Print page source for debugging
        print("Page title:", driver.title)
        print("Current URL:", driver.current_url)
        
        # Check if we're redirected or blocked
        if "signup" not in driver.current_url.lower():
            print(f"Redirected to: {driver.current_url}")
            # Try alternative signup URL
            driver.get("https://x.com/signup")
            time.sleep(5)
            driver.save_screenshot("signup_page_alt.png")
        
        # Look for email input field with more comprehensive selectors
        wait = WebDriverWait(driver, 15)
        
        try:
            # Try different selectors for email input
            email_input = None
            selectors = [
                "input[name='email']",
                "input[type='email']", 
                "input[autocomplete='email']",
                "input[placeholder*='email']",
                "input[placeholder*='Email']",
                "input[data-testid*='email']",
                "input[aria-label*='email']",
                "input[aria-label*='Email']",
                "input[id*='email']",
                "input[class*='email']",
                "input[type='text']",  # Sometimes email fields are text type
                "input"  # Last resort - any input
            ]
            
            print("Searching for email input field...")
            for i, selector in enumerate(selectors):
                try:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        email_input = elements[0]  # Take first match
                        print(f"Found email input with selector #{i+1}: {selector}")
                        print(f"Element attributes: {email_input.get_attribute('outerHTML')[:200]}...")
                        break
                except Exception as e:
                    print(f"Selector {i+1} failed: {e}")
                    continue
            
            if email_input:
                email_input.clear()
                email_input.send_keys(temp_email)
                print("Email entered successfully")
                
                # Look for next button
                time.sleep(2)
                next_buttons = driver.find_elements(By.XPATH, "//span[contains(text(), 'Next')]/..")
                if next_buttons:
                    next_buttons[0].click()
                    print("Clicked Next button")
                    time.sleep(3)
                else:
                    print("Next button not found")
                
                # Take another screenshot
                driver.save_screenshot("after_email.png")
                print("Screenshot saved as after_email.png")
                
                # Save account info even if not fully completed
                account_data = {
                    'username': username,
                    'email': temp_email,
                    'password': password,
                    'created_at': datetime.now(pytz.UTC).isoformat(),
                    'status': 'partial',
                    'method': 'browser_test'
                }
                
                with open('browser_test_account.txt', 'w', encoding='utf-8') as f:
                    f.write("=== BROWSER TEST ACCOUNT ===\n\n")
                    f.write(f"Username: {account_data['username']}\n")
                    f.write(f"Email: {account_data['email']}\n")
                    f.write(f"Password: {account_data['password']}\n")
                    f.write(f"Status: {account_data['status']}\n")
                    f.write(f"Created: {account_data['created_at']}\n")
                    f.write(f"Method: {account_data['method']}\n")
                    f.write("-" * 50 + "\n")
                
                print("Account data saved to browser_test_account.txt")
                return account_data
                
            else:
                print("Could not find email input field")
                driver.save_screenshot("no_email_field.png")
                return None
                
        except Exception as e:
            print(f"Error during signup process: {e}")
            driver.save_screenshot("error_screenshot.png")
            return None
            
    except Exception as e:
        print(f"Error: {e}")
        return None
        
    finally:
        if driver:
            time.sleep(5)  # Keep browser open for 5 seconds to see results
            driver.quit()

if __name__ == "__main__":
    print("Simple Browser Test for X Account Creation")
    print("This will open a browser and attempt to start account creation")
    print()
    
    result = create_test_account()
    
    if result:
        print(f"\nTest completed!")
        print(f"Username: {result['username']}")
        print(f"Email: {result['email']}")
        print(f"Status: {result['status']}")
    else:
        print("\nTest failed - check screenshots for debugging")
