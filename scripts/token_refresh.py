#!/usr/bin/env python3
"""
Token Refresh Utility
Handles refreshing authentication tokens from the inaproc API
"""

import os
import json
import requests
import re
from pathlib import Path
from typing import Dict, Tuple, Optional


class TokenRefresher:
    """Handles token refresh operations"""
    
    def __init__(self, auth_url: str = "https://kendali.inaproc.id/api/auth/session",
                 token_file: str = "./updated_tokens.json",
                 cookies_file: str = '../config/cookies.txt'):
        self.auth_url = auth_url
        self.token_file = token_file
        self.cookies_file = cookies_file
        
    def load_tokens_from_json(self) -> Tuple[bool, Optional[str], Optional[str], Optional[str]]:
        """
        Load tokens from JSON file
        
        Returns:
            Tuple of (success, access_token, user_info, secure_ss)
        """
        token_path = Path(self.token_file)
        
        if not token_path.exists():
            print(f"⚠️  Token file not found: {self.token_file}")
            return False, None, None, None
        
        try:
            with open(token_path, 'r') as f:
                data_token = json.load(f)
            
            access_token = data_token.get("gtp.accessToken")
            user_info = data_token.get("gtp.userInfo")
            secure_ss = data_token.get("__Secure.ss-tkn-internal")
            
            if access_token and user_info and secure_ss:
                print(f"✓ Loaded tokens from {self.token_file}")
                return True, access_token, user_info, secure_ss
            else:
                print(f"⚠️  Incomplete tokens in {self.token_file}")
                return False, None, None, None
                
        except json.JSONDecodeError as e:
            print(f"❌ Error parsing token file: {e}")
            return False, None, None, None
        except Exception as e:
            print(f"❌ Error loading tokens: {e}")
            return False, None, None, None
    
    def extract_cookies_from_header(self, set_cookie_header: str) -> Tuple[bool, Dict[str, str]]:
        """
        Extract specific cookies from Set-Cookie header
        
        Args:
            set_cookie_header: The Set-Cookie header string from response
            
        Returns:
            Tuple of (success, cookie_dict)
        """
        cookie_dict = {}
        cookie_names = [
            "gtp.accessToken",
            "gtp.userInfo",
            "__Secure.ss-tkn-internal"
        ]
        
        for name in cookie_names:
            # Pattern to extract cookie value
            pattern = re.compile(rf'{re.escape(name)}=([^;,]+)')
            match = pattern.search(set_cookie_header)
            
            if match:
                value = match.group(1).strip()
                cookie_dict[name] = value
            else:
                print(f"⚠️  Cookie '{name}' not found in Set-Cookie header")
                return False, {}
        
        print("✓ Extracted cookies from Set-Cookie header")
        return True, cookie_dict
    
    def save_tokens_to_json(self, token_dict: Dict[str, str]) -> bool:
        """
        Save tokens to JSON file
        
        Args:
            token_dict: Dictionary with token keys and values
            
        Returns:
            Success boolean
        """
        try:
            with open(self.token_file, 'w') as f:
                json.dump(token_dict, f, indent=2)
            print(f"✓ Saved tokens to {self.token_file}")
            return True
        except Exception as e:
            print(f"❌ Error saving tokens: {e}")
            return False
    
    def load_initial_cookies(self) -> Optional[str]:
        """Load cookies from cookies.txt file"""
        cookie_path = Path(self.cookies_file)
        
        if cookie_path.exists():
            with open(cookie_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        return line
        return None
    
    def refresh_tokens_from_cookies(self) -> Tuple[bool, Dict[str, str], Dict]:
        """
        Refresh tokens using cookies from cookies.txt
        
        Returns:
            Tuple of (success, token_dict, output_data)
        """
        print("\n" + "=" * 60)
        print("🔄 Refreshing Tokens from Cookies")
        print("=" * 60)
        
        # Load cookies
        cookies_string = self.load_initial_cookies()
        if not cookies_string:
            print("❌ No cookies found in cookies.txt")
            return False, {}, {}
        
        print(f"✓ Loaded cookies from {self.cookies_file}")
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            "Accept": "*/*",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Cookie": cookies_string
        }
        
        try:
            print(f"📤 Sending request to {self.auth_url}...")
            resp = requests.get(self.auth_url, headers=headers, timeout=30)
            
            if resp.status_code in [200, 201]:
                print(f"✓ Auth request successful (HTTP {resp.status_code})")
                
                # Extract new tokens from Set-Cookie header
                set_cookie_header = resp.headers.get("Set-Cookie", "")
                status, token_dict = self.extract_cookies_from_header(set_cookie_header)
                
                if status:
                    print(f"✓ Extracted {len(token_dict)}/3 required tokens")
                    
                    # Save tokens to file
                    self.save_tokens_to_json(token_dict)
                    
                    # Get response data
                    output_data = {}
                    try:
                        output_data = resp.json()
                    except:
                        pass
                    
                    print("=" * 60)
                    print("✅ Token refresh successful!")
                    print("=" * 60 + "\n")
                    return True, token_dict, output_data
                else:
                    print("❌ Failed to extract tokens from response")
                    print(f"Set-Cookie header (first 200 chars): {set_cookie_header[:200]}...")
                    return False, {}, {}
            else:
                print(f"❌ Auth request failed (HTTP {resp.status_code})")
                print(f"Response: {resp.text[:500]}")
                return False, {}, {}
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Request error: {e}")
            return False, {}, {}
    
    def refresh_tokens_from_file(self) -> Tuple[bool, Dict[str, str], Dict]:
        """
        Refresh tokens using saved tokens from JSON file
        
        Returns:
            Tuple of (success, token_dict, output_data)
        """
        print("\n" + "=" * 60)
        print("🔄 Refreshing Tokens from Saved Tokens")
        print("=" * 60)
        
        # Load existing tokens
        status, access_token, user_info, secure_ss = self.load_tokens_from_json()
        
        if not status:
            print("⚠️  No saved tokens, trying cookies.txt instead...")
            return self.refresh_tokens_from_cookies()
        
        # Build cookie string from ONLY the 3 auth tokens
        cookies_string = f"gtp.accessToken={access_token}; gtp.userInfo={user_info}; __Secure.ss-tkn-internal={secure_ss}"
        print(f"✓ Using 3 saved auth tokens from {self.token_file}")
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            "Accept": "*/*",
            "Cookie": cookies_string
        }
        
        try:
            print(f"📤 Sending request to {self.auth_url}...")
            resp = requests.get(self.auth_url, headers=headers, timeout=30)
            
            if resp.status_code in [200, 201]:
                print(f"✓ Auth request successful (HTTP {resp.status_code})")
                
                # Extract new tokens from Set-Cookie header
                set_cookie_header = resp.headers.get("Set-Cookie", "")
                status, token_dict = self.extract_cookies_from_header(set_cookie_header)
                
                if status:
                    print(f"✓ Extracted {len(token_dict)}/3 required tokens")
                    
                    # Save tokens to file
                    self.save_tokens_to_json(token_dict)
                    
                    # Get response data
                    output_data = {}
                    try:
                        output_data = resp.json()
                    except:
                        pass
                    
                    print("=" * 60)
                    print("✅ Token refresh successful!")
                    print("=" * 60 + "\n")
                    return True, token_dict, output_data
                else:
                    print("❌ Failed to extract tokens from response")
                    print(f"Set-Cookie header (first 200 chars): {set_cookie_header[:200]}...")
                    return False, {}, {}
            else:
                print(f"❌ Auth request failed (HTTP {resp.status_code})")
                print(f"Response: {resp.text[:500]}")
                return False, {}, {}
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Request error: {e}")
            return False, {}, {}
    
    def get_valid_tokens(self) -> Tuple[bool, Dict[str, str]]:
        """
        Get valid tokens - refresh if needed
        
        Returns:
            Tuple of (success, token_dict)
        """
        # Try to use saved tokens first
        status, token_dict, _ = self.refresh_tokens_from_file()
        
        if not status:
            # Fall back to cookies.txt
            status, token_dict, _ = self.refresh_tokens_from_cookies()
        
        return status, token_dict


def main():
    """Main function for testing"""
    print("=" * 60)
    print("Token Refresh Utility")
    print("=" * 60)
    print()
    
    refresher = TokenRefresher()
    
    # Test refresh
    status, tokens, data = refresher.refresh_tokens_from_cookies()
    
    if status:
        print("\n✅ Success! Tokens refreshed and saved.")
        print(f"\nToken file: {refresher.token_file}")
        print(f"Tokens: {list(tokens.keys())}")
    else:
        print("\n❌ Failed to refresh tokens")
        print("\nMake sure cookies.txt exists with valid cookies:")
        print("  cp cookies.txt.example cookies.txt")
        print("  # Edit cookies.txt and paste your cookie string")


if __name__ == '__main__':
    main()

