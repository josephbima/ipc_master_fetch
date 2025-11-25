#!/usr/bin/env python3
"""
Master Alkes Data Fetcher
Fetches product principal list from inaproc GraphQL API
"""

import os
import sys
import json
import requests
from typing import Dict, List, Optional, Any
from datetime import datetime
import time
from pathlib import Path
from token_refresh import TokenRefresher
import csv
from tqdm import tqdm

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    # Look for .env file in current directory
    env_path = Path('..') / 'config' / '../config/.env'
    if env_path.exists():
        load_dotenv(env_path)
        print(f"✓ Loaded environment variables from {env_path}")
    else:
        load_dotenv()  # Try to load from default locations
except ImportError:
    print("⚠ python-dotenv not installed. Using environment variables only.")
    print("  Install with: pip install python-dotenv")


def load_cookies_from_file(filepath: str = '../config/cookies.txt') -> Optional[Dict[str, str]]:
    """
    Load cookies from a text file and return as dictionary (like thomas.py)
    
    Args:
        filepath: Path to cookies file
        
    Returns:
        Cookie dictionary with the 3 required keys or None
    """
    cookie_path = Path(filepath)
    if cookie_path.exists():
        print(f"✓ Loading cookies from {filepath}")
        with open(cookie_path, 'r') as f:
            # Read lines, skip comments and empty lines
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    # Parse cookie string into dictionary
                    cookies_dict = {}
                    for cookie in line.split('; '):
                        if '=' in cookie:
                            key, value = cookie.split('=', 1)
                            key = key.strip()
                            # Only keep the 3 auth tokens we need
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


def mask_token(token: str, show_chars: int = 10) -> str:
    """
    Mask a token for secure logging
    
    Args:
        token: The token to mask
        show_chars: Number of characters to show at start and end
    
    Returns:
        Masked token string
    """
    if not token:
        return "<empty>"
    if len(token) <= show_chars * 2:
        return "*" * len(token)
    return f"{token[:show_chars]}...{token[-show_chars:]}"


class MasterAlkesFetcher:
    """Fetches master alkes data from inaproc API"""
    
    def __init__(self, cookies: Dict[str, str], institution_id: str = "", log_tokens: bool = False):
        """
        Initialize the fetcher
        
        Args:
            cookies: Cookie dictionary for authentication (like thomas.py)
            institution_id: Institution ID (default: Kementerian Kesehatan)
            log_tokens: Whether to log full tokens (default: False for security)
        """
        self.base_url = os.environ.get('API_URL', 'https://kendali.inaproc.id/graphql')
        self.cookies = cookies
        self.institution_id = institution_id
        self.log_tokens = log_tokens
        self.session = self._create_session()
        
        # Log configuration
        print("\n" + "=" * 60)
        print("🔧 Configuration")
        print("=" * 60)
        print(f"API URL: {self.base_url}")
        print(f"Institution ID: {self.institution_id if self.institution_id else '<not set>'}")
        
        # Log cookies (masked or full based on setting)
        if self.log_tokens:
            print(f"⚠️  Cookies (FULL - SENSITIVE): {self.cookies}")
        else:
            print(f"Cookies (dict with {len(self.cookies)} keys): {list(self.cookies.keys())}")
        
        print("=" * 60 + "\n")
        
    def _create_session(self) -> requests.Session:
        """Create a requests session with proper headers (like thomas.py)"""
        session = requests.Session()
        
        # Setup headers - NO cookies here, they're passed separately
        headers = {
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            "Accept": "*/*",
        }
        
        session.headers.update(headers)
        return session
    
    def _build_graphql_query(self, page: int = 1, per_page: int = 5) -> Dict[str, Any]:
        """
        Build the GraphQL query payload
        
        Args:
            page: Page number (1-indexed)
            per_page: Number of items per page
            
        Returns:
            Dictionary with query and variables
        """
        query = """query ($_v0_id: String!, $_v1_input: ListProductPrincipalInput!) {
        _v0_getInstitutionByID: getInstitutionByID(id: $_v0_id) {
            ... on Institution {
            __typename
            company {
                bentukUsaha
                bidangIndustri
                id
                name
                status
            }
            institution {
                institutionType
            }
            klpd {
                jenisKlpd
                kodeKlpd
                namaKlpd
                namaKlpdEcatalog
                namaKlpdPadi
                namaKlpdSakti
                namaKlpdSipd
                namaKlpdSirup
            }
            satker {
                kodeKlpd
                namaKlpd
                institutionId
                jenisSatker
                kodeSatker
                namaSatker
                namaSatkerEcatalog
                namaSatkerPadi
                namaSatkerSakti
                namaSatkerSipd
                namaSatkerSirup
                namaSatkerTrx
            }
            }
            ... on GenericError {
            __typename
            code
            message
            reqId
            }
        }
        _v1_productPrincipalList: productPrincipalList(input: $_v1_input) {
            ... on ListProductPrincipalResponse {
            total
            perPage
            currentPage
            lastPage
            items {
                updatedAt
                type
                status
                sellerId
                reason
                id
                createdAt
                brandStatus
                brandOwner
                brandName
                approvalByUserID
                approvalByPersonaID
                approvalAt
                applicationNumber
                documents {
                id
                createdAt
                principalId
                token
                updatedAt
                }
            }
            }
            ... on GenericError {
            __typename
            code
            message
            reqId
            }
        }
        }"""
        
        variables = {
            "_v0_id": self.institution_id,
            "_v1_input": {
                "filter": {
                    "sources": ["ISBN", "KFA_ALKES", "KFA_FARMASI", "SIPASTI"]
                },
                "pagination": {
                    "page": page,
                    "perPage": per_page
                }
            }
        }
        
        return {
            "query": query,
            "variables": variables
        }
    
    def _map_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Map API response item to database schema
        
        Args:
            item: Raw item from API response
            
        Returns:
            Mapped item with correct field names
        """
        # Handle type field - convert array to string or keep as array
        tipe_penyedia = item.get('type', [])
        if isinstance(tipe_penyedia, list) and len(tipe_penyedia) > 0:
            tipe_penyedia_str = tipe_penyedia[0]  # Take first value for single field
        else:
            tipe_penyedia_str = None
        
        mapped = {
            # Mapped fields
            'nomor_kfa': item.get('applicationNumber'),
            'status': item.get('status'),
            'updated_at': item.get('updatedAt'),
            'reason': item.get('reason'),
            'external_id': item.get('id'),
            'tipe_penyedia': tipe_penyedia_str,
            
            # Same field names
            'nama_produk': item.get('brandName'),
            'nama_perusahaan': item.get('brandOwner'),
            'brand_status': item.get('brandStatus'),
            'approval_by_user_id': item.get('approvalByUserID'),
            'approval_by_persona_id': item.get('approvalByPersonaID'),
            'approval_at': item.get('approvalAt'),
            'seller_id': item.get('sellerId'),
            'created_at': item.get('createdAt'),
            
            # Store full response for reference
            'response_api': item
        }
        
        return mapped
    
    def fetch_page(self, page: int = 1, per_page: int = 5, max_retries: int = 5, pbar=None) -> Optional[Dict[str, Any]]:
        """
        Fetch a single page of data with retry logic
        
        Args:
            page: Page number (1-indexed)
            per_page: Number of items per page
            max_retries: Maximum number of retry attempts
            pbar: Progress bar object (optional)
            
        Returns:
            Response data or None if all retries fail
        """
        payload = self._build_graphql_query(page, per_page)
        _print = pbar.write if pbar else print
        
        for attempt in range(max_retries):
            try:
                if attempt == 0:
                    _print(f"Fetching page {page} (per_page: {per_page})...")
                else:
                    _print(f"⚠️  Retry attempt {attempt}/{max_retries-1} for page {page}...")
                
                _print(f"Request URL: {self.base_url}")
                
                # Log cookies separately (like thomas.py does)
                if self.log_tokens:
                    _print(f"Request Cookies (FULL - SENSITIVE): {self.cookies}")
                else:
                    _print(f"Request Cookies: {list(self.cookies.keys()) if self.cookies else 'None'}")
                
                _print("-" * 60)
                
                # Pass cookies separately like thomas.py does
                response = self.session.post(self.base_url, json=payload, cookies=self.cookies, timeout=30)
                
                _print(f"Response Status: {response.status_code}")
                
                # Handle transient errors that should be retried
                if response.status_code in [502, 503, 504, 429]:  # Bad Gateway, Service Unavailable, Gateway Timeout, Too Many Requests
                    error_name = {
                        502: "Bad Gateway",
                        503: "Service Unavailable", 
                        504: "Gateway Timeout",
                        429: "Too Many Requests"
                    }.get(response.status_code, "Server Error")
                    
                    if attempt < max_retries - 1:
                        wait_time = min(2 ** attempt, 60)  # Exponential backoff, max 60s
                        _print(f"⚠️  {error_name} ({response.status_code}), retrying in {wait_time}s...")
                        _print("-" * 60)
                        time.sleep(wait_time)
                        continue
                    else:
                        _print(f"❌ {error_name} ({response.status_code}), max retries reached")
                        _print("-" * 60)
                        return None
                
                # Check if response is successful
                if response.status_code not in [200, 201]:
                    # Try to get response body for error debugging
                    try:
                        response_text = response.text
                        _print(f"Error Response Body (first 500 chars): {response_text[:500]}...")
                    except Exception as e:
                        _print(f"Could not read response body: {e}")
                    _print("-" * 60)
                    response.raise_for_status()
                
                _print("-" * 60)
                
                data = response.json()
                
                # Check for GraphQL errors
                if 'errors' in data:
                    _print(f"GraphQL errors: {json.dumps(data['errors'], indent=2)}")
                    return None
                
                return data
                
            except requests.exceptions.Timeout as e:
                if attempt < max_retries - 1:
                    wait_time = min(2 ** attempt, 60)
                    _print(f"⚠️  Timeout error, retrying in {wait_time}s...")
                    _print("-" * 60)
                    time.sleep(wait_time)
                    continue
                else:
                    _print(f"❌ Timeout error, max retries reached: {e}")
                    _print("-" * 60)
                    return None
                    
            except requests.exceptions.ConnectionError as e:
                if attempt < max_retries - 1:
                    wait_time = min(2 ** attempt, 60)
                    _print(f"⚠️  Connection error, retrying in {wait_time}s...")
                    _print("-" * 60)
                    time.sleep(wait_time)
                    continue
                else:
                    _print(f"❌ Connection error, max retries reached: {e}")
                    _print("-" * 60)
                    return None
                    
            except requests.exceptions.RequestException as e:
                _print(f"❌ Request error: {e}")
                _print("-" * 60)
                return None
                
            except json.JSONDecodeError as e:
                if attempt < max_retries - 1:
                    wait_time = min(2 ** attempt, 60)
                    _print(f"⚠️  JSON decode error, retrying in {wait_time}s...")
                    _print("-" * 60)
                    time.sleep(wait_time)
                    continue
                else:
                    _print(f"❌ JSON decode error, max retries reached: {e}")
                    _print("-" * 60)
                    return None
        
        return None
    
    def extract_items(self, response_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract and map items from response
        
        Args:
            response_data: Full API response
            
        Returns:
            List of mapped items
        """
        try:
            items = response_data['data']['_v1_productPrincipalList']['items']
            return [self._map_item(item) for item in items]
        except (KeyError, TypeError) as e:
            print(f"Error extracting items: {e}")
            return []
    
    def _save_items_to_csv(self, items: List[Dict[str, Any]], csv_file: str, write_header: bool = False, existing_ids: set = None):
        """
        Save items to CSV file (append mode for incremental saves) with duplicate detection
        
        Args:
            items: List of items to save
            csv_file: CSV filename
            write_header: Whether to write CSV header (True for first page)
            existing_ids: Set of existing IDs to check for duplicates
        
        Returns:
            Tuple of (new_items_count, duplicate_count)
        """
        if not items:
            return 0, 0
        
        if existing_ids is None:
            existing_ids = set()
        
        fieldnames = ["nomor_kfa", "status", "updated_at", "reason", "external_id", "tipe_penyedia", 
                     "nama_produk", "nama_perusahaan", "brand_status", "approval_by_user_id", 
                     "approval_by_persona_id", "approval_at", "seller_id", "created_at", "response_api"]
        
        mode = 'w' if write_header else 'a'
        new_items_count = 0
        duplicate_count = 0
        
        with open(csv_file, mode, newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if write_header:
                writer.writeheader()
            
            for item in items:
                # Check if item already exists
                item_id = item.get('external_id')
                if item_id and item_id in existing_ids:
                    duplicate_count += 1
                    continue  # Skip duplicate
                
                # Convert response_api dict to proper JSON string for PostgreSQL
                row = item.copy()
                if 'response_api' in row and row['response_api']:
                    row['response_api'] = json.dumps(row['response_api'], default=str)
                writer.writerow(row)
                new_items_count += 1
                
                # Add to existing_ids to prevent duplicates within same batch
                if item_id:
                    existing_ids.add(item_id)
        
        return new_items_count, duplicate_count
    
    def get_pagination_info(self, response_data: Dict[str, Any]) -> Optional[Dict[str, int]]:
        """
        Get pagination information from response
        
        Args:
            response_data: Full API response
            
        Returns:
            Dictionary with pagination info or None
        """
        try:
            product_list = response_data['data']['_v1_productPrincipalList']
            return {
                'total': product_list['total'],
                'per_page': product_list['perPage'],
                'current_page': product_list['currentPage'],
                'last_page': product_list['lastPage']
            }
        except (KeyError, TypeError) as e:
            print(f"Error extracting pagination info: {e}")
            return None
    
    def fetch_all(self, per_page: int = 100, max_pages: Optional[int] = None, 
                  delay: float = 1.0, refresh_tokens: bool = True, 
                  refresh_interval: int = 1, refresh_interval_seconds: Optional[int] = None,
                  csv_file: Optional[str] = '../data/csv/master_alkes_data.csv', max_retries: int = 5,
                  start_page: int = 1) -> List[Dict[str, Any]]:
        """
        Fetch all pages of data
        
        Args:
            per_page: Number of items per page
            max_pages: Maximum number of pages to fetch (None = all)
            delay: Delay between requests in seconds
            refresh_tokens: Whether to refresh tokens periodically
            refresh_interval: Refresh tokens every N pages (default 1 = every page)
            refresh_interval_seconds: If set, refresh tokens every N seconds instead of by page count
            csv_file: CSV filename to save data incrementally (None = no CSV output)
            max_retries: Maximum number of retry attempts for failed requests (default 5)
            start_page: Page number to start from (default 1, for resuming)
            
        Returns:
            List of all mapped items
        """
        all_items = []
        page = start_page
        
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
        
        # Load existing IDs from CSV if it exists (for duplicate detection)
        existing_ids = set()
        if csv_file and Path(csv_file).exists():
            print(f"\n📂 Loading existing data from {csv_file} for duplicate detection...")
            try:
                with open(csv_file, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        if 'external_id' in row and row['external_id']:
                            existing_ids.add(row['external_id'])
                print(f"✓ Loaded {len(existing_ids)} existing IDs from CSV")
            except Exception as e:
                print(f"⚠️  Could not load existing CSV: {e}")
                existing_ids = set()
        
        # Refresh tokens before first request
        if refresh_tokens and token_refresher:
            print(f"\n🔄 Refreshing tokens before first request...")
            status, new_tokens = token_refresher.get_valid_tokens()
            if status:
                # Build cookie DICT from ONLY the 3 auth tokens (like thomas.py)
                required_keys = ["gtp.accessToken", "gtp.userInfo", "__Secure.ss-tkn-internal"]
                self.cookies = {}
                for key in required_keys:
                    if key in new_tokens:
                        self.cookies[key] = new_tokens[key]
                        if self.log_tokens:
                            print(f"  {key}: {new_tokens[key][:50]}...")
                    else:
                        print(f"⚠️  Missing required token: {key}")
                        
                self.session = self._create_session()
                last_refresh_time = time.time()  # Update refresh time
                print(f"✓ Tokens refreshed - using {len(self.cookies)} cookies")
                print(f"  Cookie keys: {', '.join(self.cookies.keys())}")
            else:
                print("⚠️  Initial token refresh failed, using existing cookies...")
        
        # Fetch first page to get pagination info
        response = self.fetch_page(page, per_page, max_retries=max_retries, pbar=None)
        if not response:
            print("Failed to fetch first page after all retries")
            return []
        
        pagination = self.get_pagination_info(response)
        if not pagination:
            print("Failed to get pagination info")
            return []
        
        print(f"\nTotal items: {pagination['total']}")
        print(f"Total pages: {pagination['last_page']}")
        print(f"Items per page: {per_page}")
        if start_page > 1:
            print(f"⏩ Starting from page: {start_page} (resuming)")
        if refresh_tokens:
            if refresh_interval_seconds:
                print(f"Token refresh: Every {refresh_interval_seconds} seconds (time-based)")
            else:
                print(f"Token refresh: Every {refresh_interval} page(s)")
        print()
        
        # Extract items from first page
        items = self.extract_items(response)
        all_items.extend(items)
        
        # Save first page to CSV
        if csv_file and items:
            # Only write header if file doesn't exist
            # This way we never overwrite existing data, just append
            csv_exists = Path(csv_file).exists()
            write_header = not csv_exists
            
            if csv_exists:
                print(f"📝 Appending to existing CSV file: {csv_file}")
            else:
                print(f"📝 Creating new CSV file: {csv_file}")
            
            new_count, dup_count = self._save_items_to_csv(items, csv_file, write_header=write_header, existing_ids=existing_ids)
            if dup_count > 0:
                print(f"✓ Saved {new_count} new items to {csv_file} (page {page}, skipped {dup_count} duplicates)")
            else:
                print(f"✓ Saved {new_count} items to {csv_file} (page {page})")
        
        # Determine how many pages to fetch
        last_page = pagination['last_page']
        if max_pages:
            last_page = min(last_page, max_pages)
        
        # Create progress bar
        pbar = tqdm(
            total=last_page,
            initial=start_page,
            desc="Fetching pages",
            unit="page",
            bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}] Items: {postfix}"
        )
        pbar.set_postfix_str(f"{len(all_items)} items")
        
        # Fetch remaining pages
        page += 1
        while page <= last_page:
            # Determine if we need to refresh tokens
            should_refresh = False
            if refresh_tokens and token_refresher:
                if refresh_interval_seconds:
                    # Time-based refresh: check if N seconds have elapsed
                    current_time = time.time()
                    time_elapsed = current_time - last_refresh_time
                    if time_elapsed >= refresh_interval_seconds:
                        should_refresh = True
                        refresh_reason = f"{int(time_elapsed)}s elapsed"
                else:
                    # Page-based refresh: check if we're at the right page interval
                    if (page - 1) % refresh_interval == 0:
                        should_refresh = True
                        refresh_reason = f"page {page}"
            
            if should_refresh:
                pbar.write(f"🔄 Refreshing tokens ({refresh_reason})...")
                status, new_tokens = token_refresher.get_valid_tokens()
                if status:
                    # Build cookie DICT from ONLY the 3 auth tokens (like thomas.py)
                    required_keys = ["gtp.accessToken", "gtp.userInfo", "__Secure.ss-tkn-internal"]
                    self.cookies = {}
                    for key in required_keys:
                        if key in new_tokens:
                            self.cookies[key] = new_tokens[key]
                    self.session = self._create_session()
                    last_refresh_time = time.time()  # Update refresh time
                    pbar.write(f"✓ Tokens refreshed")
                else:
                    pbar.write("⚠️  Token refresh failed")
            
            time.sleep(delay)  # Rate limiting
            
            response = self.fetch_page(page, per_page, max_retries=max_retries, pbar=pbar)
            if not response:
                pbar.write(f"❌ Failed to fetch page {page} after {max_retries} retries, stopping...")
                break
            
            items = self.extract_items(response)
            all_items.extend(items)
            
            # Save page to CSV (append mode) with duplicate detection
            if csv_file and items:
                new_count, dup_count = self._save_items_to_csv(items, csv_file, write_header=False, existing_ids=existing_ids)
                if dup_count > 0:
                    pbar.write(f"✓ Page {page}: Saved {new_count} new items (skipped {dup_count} duplicates)")
            
            # Update progress bar
            pbar.update(1)
            pbar.set_postfix_str(f"{len(all_items)} items")
            
            page += 1
        
        # Close progress bar
        pbar.close()
        
        print(f"\n✅ Completed! Total items fetched: {len(all_items)}")
        
        if csv_file:
            # Count unique items in CSV
            unique_count = len(existing_ids)
            print(f"✓ CSV file '{csv_file}' contains {unique_count} unique items")
            print(f"✓ Ready for PostgreSQL import with proper JSON formatting")
        
        return all_items


def save_to_json(items: List[Dict[str, Any]], filename: str = "master_alkes_data.json"):
    """Save items to JSON file"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(items, f, indent=2, ensure_ascii=False, default=str)
    print(f"Data saved to {filename}")


def main():
    """Main function"""
    print("=" * 60)
    print("Master Alkes Data Fetcher")
    print("=" * 60)
    print()
    
    # Load configuration from environment variables
    # Try to load cookies from cookies.txt file first, then fall back to environment variable
    cookies = load_cookies_from_file('../config/cookies.txt')
    if not cookies:
        # Try to parse COOKIES env var as a cookie string
        cookies_env = os.environ.get('COOKIES', '')
        if cookies_env:
            print("✓ Parsing COOKIES from environment variable")
            cookies = {}
            for cookie in cookies_env.split('; '):
                if '=' in cookie:
                    key, value = cookie.split('=', 1)
                    key = key.strip()
                    # Only keep the 3 auth tokens we need
                    if key in ["gtp.accessToken", "gtp.userInfo", "__Secure.ss-tkn-internal"]:
                        cookies[key] = value.strip()
            if not cookies:
                cookies = None
        else:
            cookies = None
    
    institution_id = os.environ.get('INSTITUTION_ID', '01JBJWJ3KV07B6TACDWVBG6PMR')
    per_page = int(os.environ.get('PER_PAGE', '100'))
    max_pages = os.environ.get('MAX_PAGES')
    if max_pages:
        max_pages = int(max_pages)
    
    start_page = int(os.environ.get('START_PAGE', '1'))  # Page to start from (for resuming)
    
    output_file = os.environ.get('OUTPUT_FILE', 'master_alkes_data.json')
    csv_output_file = os.environ.get('CSV_OUTPUT_FILE', '../data/csv/master_alkes_data.csv')
    delay = float(os.environ.get('DELAY', '0.1'))
    max_retries = int(os.environ.get('MAX_RETRIES', '5'))  # Max retry attempts for failed requests
    
    # Logging configuration
    debug = os.environ.get('DEBUG', 'false').lower() in ('true', '1', 'yes')
    log_tokens = os.environ.get('LOG_TOKENS', 'false').lower() in ('true', '1', 'yes')
    
    # Token refresh configuration
    refresh_tokens = os.environ.get('REFRESH_TOKENS', 'true').lower() in ('true', '1', 'yes')
    refresh_interval = int(os.environ.get('REFRESH_INTERVAL', '1'))  # Default: refresh every page
    refresh_interval_seconds = os.environ.get('REFRESH_INTERVAL_SECONDS')  # Time-based refresh (e.g., 90 for 90 seconds)
    if refresh_interval_seconds:
        refresh_interval_seconds = int(refresh_interval_seconds)
    
    if not cookies:
        print("⚠️  Warning: No cookies found")
        print("   Please provide cookies either via:")
        print("   1. cookies.txt file (recommended)")
        print("   2. COOKIES environment variable")
        print("\n   Cookie string must include these 3 auth tokens:")
        print("     - gtp.accessToken")
        print("     - gtp.userInfo")
        print("     - __Secure.ss-tkn-internal")
        print("\n   Proceeding without cookies (will likely fail)...\n")
        cookies = {}  # Empty dict to avoid errors
    
    # Display run configuration
    print("📋 Run Configuration")
    print("-" * 60)
    print(f"Per page: {per_page}")
    print(f"Start page: {start_page}" + (" (resuming)" if start_page > 1 else ""))
    print(f"Max pages: {max_pages if max_pages else 'All'}")
    print(f"JSON output file: {output_file}")
    print(f"CSV output file: {csv_output_file} (incremental saves + duplicate detection)")
    print(f"Delay between requests: {delay}s")
    print(f"Max retries: {max_retries} (for 502, 503, 504, timeouts, etc.)")
    print(f"Token refresh: {'Enabled' if refresh_tokens else 'Disabled'}")
    if refresh_tokens:
        if refresh_interval_seconds:
            print(f"Refresh interval: Every {refresh_interval_seconds} seconds (time-based)")
        else:
            print(f"Refresh interval: Every {refresh_interval} page(s) (1 = every page, like thomas.py)")
    print(f"Debug mode: {debug}")
    print(f"Log tokens: {'⚠️  YES (SENSITIVE)' if log_tokens else 'No (masked)'}")
    print("-" * 60)
    print()
    
    # Create fetcher
    fetcher = MasterAlkesFetcher(cookies, institution_id, log_tokens)
    
    # Fetch data
    items = fetcher.fetch_all(
        per_page=per_page, 
        max_pages=max_pages, 
        delay=delay,
        refresh_tokens=refresh_tokens,
        refresh_interval=refresh_interval,
        refresh_interval_seconds=refresh_interval_seconds,
        csv_file=csv_output_file,
        max_retries=max_retries,
        start_page=start_page
    )
    
    if items:
        # Save to JSON
        save_to_json(items, output_file)
        
        # Print sample
        print("\nSample item:")
        print(json.dumps(items[0], indent=2, default=str))
    else:
        print("No items fetched")
        sys.exit(1)


if __name__ == '__main__':
    main()

