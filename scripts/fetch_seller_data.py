#!/usr/bin/env python3
"""
Seller Data Fetcher
Fetches seller/penyedia details from inaproc API based on seller_ids from master CSV
"""

import os
import sys
import json
import requests
import csv
import xml.etree.ElementTree as ET
from typing import Dict, List, Optional, Any, Set
from datetime import datetime
import time
from pathlib import Path
from token_refresh import TokenRefresher
from tqdm import tqdm

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    env_path = Path('..') / 'config' / '../config/.env'
    if env_path.exists():
        load_dotenv(env_path)
        print(f"✓ Loaded environment variables from {env_path}")
    else:
        load_dotenv()
except ImportError:
    print("⚠ python-dotenv not installed. Using environment variables only.")


def load_cookies_from_file(filepath: str = '../config/cookies.txt') -> Optional[Dict[str, str]]:
    """Load cookies from a text file and return as dictionary"""
    cookie_path = Path(filepath)
    if cookie_path.exists():
        print(f"✓ Loading cookies from {filepath}")
        with open(cookie_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    cookies_dict = {}
                    for cookie in line.split('; '):
                        if '=' in cookie:
                            key, value = cookie.split('=', 1)
                            key = key.strip()
                            if key in ["gtp.accessToken", "gtp.userInfo", "__Secure.ss-tkn-internal"]:
                                cookies_dict[key] = value.strip()
                    
                    if len(cookies_dict) == 3:
                        print(f"✓ Extracted 3 auth tokens: {list(cookies_dict.keys())}")
                        return cookies_dict
                    else:
                        print(f"⚠ Found {len(cookies_dict)}/3 required tokens")
                        return cookies_dict if cookies_dict else None
        print("⚠ No valid cookie found in file")
        return None
    else:
        print(f"⚠ Cookie file not found: {filepath}")
        return None


def load_seller_ids_from_csv(csv_file: str) -> Set[str]:
    """Load unique seller_ids from master CSV file"""
    seller_ids = set()
    
    if not Path(csv_file).exists():
        print(f"❌ CSV file not found: {csv_file}")
        return seller_ids
    
    print(f"\n📂 Loading seller IDs from {csv_file}...")
    
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if 'seller_id' in row and row['seller_id']:
                    seller_id = row['seller_id'].strip()
                    if seller_id:
                        seller_ids.add(seller_id)
        
        print(f"✓ Found {len(seller_ids)} unique seller IDs")
        return seller_ids
    
    except Exception as e:
        print(f"❌ Error reading CSV: {e}")
        return seller_ids


class SellerDataFetcher:
    """Fetches seller/penyedia data from inaproc API"""
    
    def __init__(self, cookies: Dict[str, str], log_tokens: bool = False):
        self.base_url = "https://isb.lkpp.go.id/isb-2/api/e747d5be-e7ee-4ba8-913e-d92dc2fdcc9a/xml/35175/Ecat-PenyediaDetail-V6/tipe/12/parameter"
        self.cookies = cookies
        self.log_tokens = log_tokens
        self.session = self._create_session()
        
        print("\n" + "=" * 60)
        print("🔧 Configuration")
        print("=" * 60)
        print(f"API URL: {self.base_url}")
        print(f"Cookies (dict with {len(self.cookies)} keys): {list(self.cookies.keys())}")
        print("=" * 60 + "\n")
    
    def _create_session(self) -> requests.Session:
        """Create a requests session with proper headers"""
        session = requests.Session()
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            "Accept": "*/*",
        }
        session.headers.update(headers)
        return session
    
    def fetch_seller(self, seller_id: str, max_retries: int = 5, pbar=None) -> Optional[Dict[str, Any]]:
        """Fetch seller data with retry logic"""
        url = f"{self.base_url}/{seller_id}"
        _print = pbar.write if pbar else print
        
        for attempt in range(max_retries):
            try:
                if attempt > 0:
                    _print(f"⚠️  Retry attempt {attempt}/{max_retries-1} for seller {seller_id}...")
                
                response = self.session.get(url, cookies=self.cookies, timeout=30)
                
                # Handle transient errors that should be retried
                if response.status_code in [502, 503, 504, 429]:
                    error_name = {
                        502: "Bad Gateway",
                        503: "Service Unavailable",
                        504: "Gateway Timeout",
                        429: "Too Many Requests"
                    }.get(response.status_code, "Server Error")
                    
                    if attempt < max_retries - 1:
                        wait_time = min(2 ** attempt, 60)
                        _print(f"⚠️  {error_name} ({response.status_code}), retrying in {wait_time}s...")
                        time.sleep(wait_time)
                        continue
                    else:
                        _print(f"❌ {error_name} ({response.status_code}), max retries reached")
                        return None
                
                if response.status_code not in [200, 201]:
                    _print(f"❌ HTTP {response.status_code} for seller {seller_id}")
                    return None
                
                # Parse XML response
                try:
                    root = ET.fromstring(response.content)
                    return self._parse_xml_to_dict(root, seller_id)
                except ET.ParseError as e:
                    _print(f"❌ XML parse error for seller {seller_id}: {e}")
                    return None
            
            except requests.exceptions.Timeout:
                if attempt < max_retries - 1:
                    wait_time = min(2 ** attempt, 60)
                    _print(f"⚠️  Timeout error, retrying in {wait_time}s...")
                    time.sleep(wait_time)
                    continue
                else:
                    _print(f"❌ Timeout error, max retries reached")
                    return None
            
            except requests.exceptions.ConnectionError:
                if attempt < max_retries - 1:
                    wait_time = min(2 ** attempt, 60)
                    _print(f"⚠️  Connection error, retrying in {wait_time}s...")
                    time.sleep(wait_time)
                    continue
                else:
                    _print(f"❌ Connection error, max retries reached")
                    return None
            
            except Exception as e:
                _print(f"❌ Unexpected error for seller {seller_id}: {e}")
                return None
        
        return None
    
    def _parse_xml_to_dict(self, root: ET.Element, seller_id: str) -> Dict[str, Any]:
        """Parse XML response to dictionary matching database schema"""
        
        # Store full XML as string for response_api field
        response_api = ET.tostring(root, encoding='unicode')
        
        # Initialize data with default values
        data = {
            'seller_id': None,
            'kd_penyedia_sikap': None,
            'nama_penyedia': None,
            'alamat_penyedia': None,
            'email': None,
            'telepon': None,
            'npwp_penyedia': None,
            'kbli_id': None,
            'kbli_name': None,
            'bentuk_usaha': None,
            'jenis_perusahaan': None,
            'status_aktif': None,
            'nib': None,
            'status_umkk': None,
            'response_api': response_api,
        }
        
        # Parse XML structure: <valid_response><Ecat-PenyediaDetail-V6>...</Ecat-PenyediaDetail-V6></valid_response>
        try:
            # Find the Ecat-PenyediaDetail-V6 element
            seller_element = root.find('.//Ecat-PenyediaDetail-V6')
            
            if seller_element is not None:
                # Extract all fields directly from XML
                for field in seller_element:
                    field_name = field.tag
                    field_value = field.text
                    
                    # Map kd_penyedia_v6 to seller_id
                    if field_name == 'kd_penyedia_v6':
                        data['seller_id'] = field_value
                    # Map all other fields directly
                    elif field_name in data:
                        # Convert empty strings to None
                        if field_value == '' or field_value == 'null':
                            data[field_name] = None
                        # Convert status_umkk to int
                        elif field_name == 'status_umkk':
                            try:
                                data[field_name] = int(field_value) if field_value else None
                            except (ValueError, TypeError):
                                data[field_name] = None
                        else:
                            data[field_name] = field_value
        
        except Exception as e:
            print(f"⚠️  Error parsing XML for seller {seller_id}: {e}")
        
        return data
    
    def fetch_all_sellers(self, seller_ids: Set[str], csv_file: str, delay: float = 0.1, 
                         max_retries: int = 5, refresh_tokens: bool = True,
                         refresh_interval_seconds: Optional[int] = None) -> List[Dict[str, Any]]:
        """Fetch data for all seller IDs"""
        all_data = []
        seller_list = sorted(list(seller_ids))
        total = len(seller_list)
        
        # Load existing seller IDs from CSV (for duplicate detection)
        existing_ids = set()
        if Path(csv_file).exists():
            print(f"\n📂 Loading existing data from {csv_file} for duplicate detection...")
            try:
                with open(csv_file, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        if 'seller_id' in row and row['seller_id']:
                            existing_ids.add(row['seller_id'])
                print(f"✓ Loaded {len(existing_ids)} existing seller IDs from CSV")
            except Exception as e:
                print(f"⚠️  Could not load existing CSV: {e}")
        
        # Initialize token refresher with absolute paths
        if refresh_tokens:
            cookies_file_path = Path(__file__).parent.parent / "config" / "cookies.txt"
            tokens_file_path = Path(__file__).parent.parent / "data" / "json" / "updated_tokens.json"
            token_refresher = TokenRefresher(
                cookies_file=str(cookies_file_path),
                token_file=str(tokens_file_path)
            )
        else:
            token_refresher = None
        
        last_refresh_time = time.time() if refresh_interval_seconds else None
        
        # Refresh tokens before starting
        if refresh_tokens and token_refresher:
            print(f"\n🔄 Refreshing tokens before first request...")
            status, new_tokens = token_refresher.get_valid_tokens()
            if status:
                required_keys = ["gtp.accessToken", "gtp.userInfo", "__Secure.ss-tkn-internal"]
                self.cookies = {}
                for key in required_keys:
                    if key in new_tokens:
                        self.cookies[key] = new_tokens[key]
                self.session = self._create_session()
                last_refresh_time = time.time()
                print(f"✓ Tokens refreshed - using {len(self.cookies)} cookies")
            else:
                print("⚠️  Initial token refresh failed, using existing cookies...")
        
        print(f"\n🔄 Fetching data for {total} sellers...")
        print("=" * 60)
        
        # Create CSV file with header if it doesn't exist
        csv_exists = Path(csv_file).exists()
        if not csv_exists:
            self._write_csv_header(csv_file)
            print(f"📝 Created new CSV file: {csv_file}")
        else:
            print(f"📝 Appending to existing CSV file: {csv_file}")
        
        # Create progress bar
        pbar = tqdm(
            total=total,
            desc="Fetching sellers",
            unit="seller",
            bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}]"
        )
        
        new_count = 0
        skip_count = 0
        error_count = 0
        
        for i, seller_id in enumerate(seller_list, 1):
            # Check if already exists
            if seller_id in existing_ids:
                skip_count += 1
                pbar.update(1)
                continue
            
            # Refresh tokens periodically
            if refresh_interval_seconds and token_refresher and last_refresh_time:
                time_elapsed = time.time() - last_refresh_time
                if time_elapsed >= refresh_interval_seconds:
                    pbar.write(f"🔄 Refreshing tokens ({int(time_elapsed)}s elapsed)...")
                    status, new_tokens = token_refresher.get_valid_tokens()
                    if status:
                        required_keys = ["gtp.accessToken", "gtp.userInfo", "__Secure.ss-tkn-internal"]
                        self.cookies = {}
                        for key in required_keys:
                            if key in new_tokens:
                                self.cookies[key] = new_tokens[key]
                        self.session = self._create_session()
                        last_refresh_time = time.time()
                        pbar.write(f"✓ Tokens refreshed")
                    else:
                        pbar.write("⚠️  Token refresh failed")
            
            time.sleep(delay)
            
            # Fetch seller data
            seller_data = self.fetch_seller(seller_id, max_retries=max_retries, pbar=pbar)
            
            if seller_data:
                all_data.append(seller_data)
                # Save to CSV immediately
                self._append_to_csv(csv_file, seller_data)
                existing_ids.add(seller_id)
                new_count += 1
            else:
                error_count += 1
            
            pbar.update(1)
        
        pbar.close()
        
        print(f"\n✅ Completed!")
        print(f"✓ New sellers fetched: {new_count}")
        print(f"✓ Skipped (already exists): {skip_count}")
        print(f"✓ Errors: {error_count}")
        print(f"✓ Total unique sellers in CSV: {len(existing_ids)}")
        
        return all_data
    
    def _write_csv_header(self, csv_file: str):
        """Write CSV header matching database schema"""
        fieldnames = [
            'seller_id',
            'kd_penyedia_sikap',
            'nama_penyedia',
            'alamat_penyedia',
            'email',
            'telepon',
            'npwp_penyedia',
            'kbli_id',
            'kbli_name',
            'bentuk_usaha',
            'jenis_perusahaan',
            'status_aktif',
            'nib',
            'status_umkk',
            'response_api'
        ]
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
    
    def _append_to_csv(self, csv_file: str, data: Dict[str, Any]):
        """Append seller data to CSV"""
        fieldnames = [
            'seller_id',
            'kd_penyedia_sikap',
            'nama_penyedia',
            'alamat_penyedia',
            'email',
            'telepon',
            'npwp_penyedia',
            'kbli_id',
            'kbli_name',
            'bentuk_usaha',
            'jenis_perusahaan',
            'status_aktif',
            'nib',
            'status_umkk',
            'response_api'
        ]
        
        # Normal append - response_api is already a string (XML)
        with open(csv_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writerow(data)


def main():
    """Main function"""
    print("=" * 60)
    print("Seller Data Fetcher")
    print("=" * 60)
    print()
    
    # Load configuration from environment variables
    cookies = load_cookies_from_file('../config/cookies.txt')
    if not cookies:
        cookies_env = os.environ.get('COOKIES', '')
        if cookies_env:
            print("✓ Parsing COOKIES from environment variable")
            cookies = {}
            for cookie in cookies_env.split('; '):
                if '=' in cookie:
                    key, value = cookie.split('=', 1)
                    key = key.strip()
                    if key in ["gtp.accessToken", "gtp.userInfo", "__Secure.ss-tkn-internal"]:
                        cookies[key] = value.strip()
        else:
            cookies = None
    
    if not cookies:
        print("⚠️  Warning: No cookies found")
        print("   Please provide cookies via cookies.txt or COOKIES environment variable")
        cookies = {}
    
    # Configuration
    input_csv = os.environ.get('INPUT_CSV', '/Users/bimajenie/Documents/04-Github/inaproc-kemenkes-scraper/unique_seller_ids.csv')
    output_csv = os.environ.get('OUTPUT_CSV', 'seller_data2.csv')
    delay = float(os.environ.get('DELAY', '0.1'))
    max_retries = int(os.environ.get('MAX_RETRIES', '5'))
    log_tokens = os.environ.get('LOG_TOKENS', 'false').lower() in ('true', '1', 'yes')
    
    # Token refresh configuration
    refresh_tokens = os.environ.get('REFRESH_TOKENS', 'true').lower() in ('true', '1', 'yes')
    refresh_interval_seconds = os.environ.get('REFRESH_INTERVAL_SECONDS', '90')
    if refresh_interval_seconds:
        refresh_interval_seconds = int(refresh_interval_seconds)
    
    # Display configuration
    print("📋 Run Configuration")
    print("-" * 60)
    print(f"Input CSV: {input_csv}")
    print(f"Output CSV: {output_csv}")
    print(f"Delay between requests: {delay}s")
    print(f"Max retries: {max_retries}")
    print(f"Token refresh: {'Enabled' if refresh_tokens else 'Disabled'}")
    if refresh_tokens:
        print(f"Refresh interval: Every {refresh_interval_seconds} seconds")
    print("-" * 60)
    print()
    
    # Load seller IDs from master CSV
    seller_ids = load_seller_ids_from_csv(input_csv)
    
    if not seller_ids:
        print("❌ No seller IDs found. Exiting.")
        sys.exit(1)
    
    # Create fetcher
    fetcher = SellerDataFetcher(cookies, log_tokens)
    
    # Fetch data
    items = fetcher.fetch_all_sellers(
        seller_ids=seller_ids,
        csv_file=output_csv,
        delay=delay,
        max_retries=max_retries,
        refresh_tokens=refresh_tokens,
        refresh_interval_seconds=refresh_interval_seconds
    )
    
    print(f"\n✅ Done! Check {output_csv} for results")


if __name__ == '__main__':
    main()

