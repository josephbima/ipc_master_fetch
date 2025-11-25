#!/usr/bin/env python3
"""
Simple connection test script
Tests the GraphQL API with your cookies
"""

import os
import sys
import json
import requests
from pathlib import Path

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    env_path = Path('..') / 'config' / '../config/.env'
    if env_path.exists():
        load_dotenv(env_path)
        print(f"✓ Loaded environment variables from {env_path}\n")
except ImportError:
    print("⚠ python-dotenv not installed. Using environment variables only.\n")

# Load cookies from cookies.txt file
def load_cookies_from_file(filepath='../config/cookies.txt'):
    """Load cookies from a text file"""
    if os.path.exists(filepath):
        print(f"✓ Loading cookies from {filepath}\n")
        with open(filepath, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    return line
    return None

# Setup URL
url = "https://kendali.inaproc.id/graphql"

# Get cookie from cookies.txt file first, then fall back to environment variable
cookie = load_cookies_from_file('../config/cookies.txt')
if not cookie:
    cookie = os.environ.get('COOKIES', '')

if not cookie:
    print("❌ Error: No cookies found")
    print("\nPlease provide your cookies using ONE of these methods:")
    print("\n1. Create cookies.txt file (RECOMMENDED for long cookies):")
    print("     cp cookies.txt.example cookies.txt")
    print("     # Edit cookies.txt and paste your full cookie string")
    print("\n2. Set environment variable:")
    print("     COOKIES='your_cookie_string' python test_connection.py")
    print("\n3. Add to .env file:")
    print("     echo 'COOKIES=your_cookie_string' >> .env")
    sys.exit(1)

# Setup headers
headers = {
    "Cookie": cookie,
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
    "Content-Type": "application/json",
    "Accept": "*/*",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
}

# Build GraphQL query
query_payload = {
    "query": """query ($_v0_id: String!, $_v1_input: ListProductPrincipalInput!) {
  _v0_getInstitutionByID: getInstitutionByID(id: $_v0_id) {
    ... on Institution {
      __typename
      institution {
        institutionType
      }
      satker {
        kodeSatker
        namaSatker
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
      }
    }
    ... on GenericError {
      __typename
      code
      message
      reqId
    }
  }
}""",
    "variables": {
        "_v0_id": os.environ.get('INSTITUTION_ID', '01JBJWJ3KV07B6TACDWVBG6PMR'),
        "_v1_input": {
            "filter": {
                "sources": ["ISBN", "KFA_ALKES", "KFA_FARMASI", "SIPASTI"]
            },
            "pagination": {
                "page": 1,
                "perPage": 1
            }
        }
    }
}

print("=" * 70)
print("🧪 Testing Connection to inaproc API")
print("=" * 70)
print(f"URL: {url}")
print(f"Cookie length: {len(cookie)} characters")
print(f"Cookie preview: {cookie[:50]}...{cookie[-50:]}")
print(f"Institution ID: {query_payload['variables']['_v0_id']}")
print("=" * 70)
print()

# Make request
try:
    print("📤 Sending request...")
    response = requests.post(url, json=query_payload, headers=headers, timeout=30)
    
    print(f"📥 Response Status: {response.status_code}")
    print()
    
    if response.status_code == 200:
        data = response.json()
        
        # Check for errors
        if 'errors' in data:
            print("❌ GraphQL Errors:")
            print(json.dumps(data['errors'], indent=2))
            sys.exit(1)
        
        # Check for data
        if 'data' in data:
            print("✅ Connection successful!")
            print()
            
            # Show institution info
            institution = data['data'].get('_v0_getInstitutionByID', {})
            if institution.get('__typename') == 'Institution':
                satker = institution.get('satker', {})
                print(f"📋 Institution: {satker.get('namaSatker', 'N/A')}")
                print(f"📋 Kode Satker: {satker.get('kodeSatker', 'N/A')}")
                print()
            
            # Show product list info
            product_list = data['data'].get('_v1_productPrincipalList', {})
            if 'total' in product_list:
                print(f"📊 Total products: {product_list['total']:,}")
                print(f"📊 Per page: {product_list['perPage']}")
                print(f"📊 Current page: {product_list['currentPage']}")
                print(f"📊 Last page: {product_list['lastPage']:,}")
                print()
                
                # Show first item if available
                items = product_list.get('items', [])
                if items:
                    print("📦 Sample item:")
                    item = items[0]
                    print(f"  - Application Number: {item.get('applicationNumber')}")
                    print(f"  - Brand Name: {item.get('brandName')}")
                    print(f"  - Brand Owner: {item.get('brandOwner')}")
                    print(f"  - Status: {item.get('status')}")
                    print(f"  - Type: {item.get('type')}")
                    print()
            
            print("✅ All checks passed! Your setup is correct.")
            print("   You can now run: python fetch_master_alkes.py")
        else:
            print("⚠️  No data in response")
            print(json.dumps(data, indent=2))
    else:
        print(f"❌ Error: HTTP {response.status_code}")
        print(f"Response: {response.text[:500]}")
        sys.exit(1)
        
except requests.exceptions.RequestException as e:
    print(f"❌ Request failed: {e}")
    sys.exit(1)
except json.JSONDecodeError as e:
    print(f"❌ Invalid JSON response: {e}")
    sys.exit(1)

