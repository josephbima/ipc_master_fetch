#!/usr/bin/env python3
"""
Fetch Detail Alkes Data from Inaproc API
Two-step process:
1. Search for products using GraphQL query (with backward pagination from page 10000)
2. For each product ID, fetch detailed product information including KFA code
"""

import os
import sys
import json
import csv
import time
import requests
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
from datetime import datetime
from tqdm import tqdm

# Add parent directory to path to import token_refresh
sys.path.insert(0, str(Path(__file__).parent))
from token_refresh import TokenRefresher


class DetailAlkesFetcher:
    """Fetches detailed alkes data using two-step GraphQL queries"""
    
    def __init__(
        self,
        cookies: Dict[str, str],
        log_tokens: bool = False,
        timeout: int = 30
    ):
        """
        Initialize the fetcher
        
        Args:
            cookies: Dictionary of authentication cookies
            log_tokens: Whether to log token values (for debugging)
            timeout: Request timeout in seconds
        """
        self.cookies = cookies
        self.log_tokens = log_tokens
        self.timeout = timeout
        self.session = self._create_session()
        self.api_url = "https://kendali.inaproc.id/graphql"
        
        # Hardcoded values
        self.institution_id = "01JBJWJ3KV07B6TACDWVBG6PMR"
        self.category_ids = [
            "2e96d2d4-544b-4bc9-9a65-3f611fba39ee", "5d38aaae-78e0-48b5-9b38-0d243075889b",
            "ef84ba66-e31d-43ef-9943-c509a895f9e7", "11785665-688f-4c92-a140-8a5f89178c63",
            "83f8f27e-12d9-4466-b52f-377cce8d65f0", "d8e10237-703f-46f8-b687-2ca9561af029",
            "19da1775-0450-40d1-8857-0bf65036ea2a", "1eaa55bd-ebfc-4c46-83b4-e55e5da9ad84",
            "104de79b-d577-4220-b173-5f15aad8cccf", "f3f9e9e2-d29d-4c8f-8502-8117fe713b0a",
            "33e42238-a6b5-4ab2-a395-990a694aaac6", "1b88bf52-0525-4a29-8fdc-90d9ed224d70",
            "f3e2eaa6-13fd-4c79-96a0-5e0648c43f31", "0547bd4f-42a1-43c7-9fb4-ead045050654",
            "dc943646-0451-4840-96a0-edb9bcc2ad6e", "b7fae594-c491-4f0f-bbbb-44bada63f946",
            "90fdbb14-2c8b-479a-8073-0b15a88ded1c", "a399a2e0-8e12-4974-968f-37e2cac76f62",
            "86895789-2307-4999-b3e7-8c4ed3c1d420", "39020da7-49fb-4ca0-9723-e2f1678c4931",
            "e0c8497d-5285-4aea-97e3-6440a4824655", "f5fa9d05-d819-4996-a513-be49dd57f4f9",
            "a7905c9b-94cd-49ad-9a3b-1d1c782415f6", "d984c47b-856c-479d-b2b4-e33c906d7fc0",
            "37af2ab9-129f-4c89-866d-a85aa7ac7b1c", "19731c46-ebf5-4a5e-a978-547c1102d42f",
            "17650f68-4972-41c6-a44f-0e9384e73741", "59aefb5f-e014-4354-9374-6cf45dd290c1",
            "21576b2a-3133-4c58-80d5-80b1782f9896", "c20151d6-d1e6-4fe5-a6a3-12ae8eb0fc02",
            "1042afbc-344f-402f-b114-7cc00901bbdc", "e3d9f96f-32f6-4847-93f1-a5e801744cbc",
            "1dc76791-5b29-4d4b-8abb-53019a34d74a", "62f03486-bffb-4a90-b5b3-68baaffa4bb3",
            "c226969c-885e-4588-8eee-1b9092813f6d", "a710e8a6-ad87-4623-87e9-f3adeb7da194",
            "33cdafbd-31a8-4ef3-a47d-5c491f3e7fb9", "f815d3ec-0087-4b13-b479-2ff61c3d3ec6",
            "8d825c0a-3896-470f-819e-3e31fa7820fd", "1b33030d-0eb5-4e0b-8b15-366ee8e7b5c6",
            "f3e3a547-2637-42e1-a60d-00ac69c80960", "28e44301-09c6-4242-9b0e-7252d24c1a53",
            "7d5747d0-4db5-4ec8-a130-911b8602d26d", "d8d6c6ec-417e-48e2-83f5-900110ae7349",
            "e8cc61d7-9675-4a17-913b-9a717b660381", "225ab86f-fddb-4414-a7fd-9905147aeede",
            "74d84364-efc6-4dab-b088-09e0e997c697", "1372430d-a8dd-4beb-b196-406f35d9f016",
            "b58855c4-2da1-4759-85d1-f6e9dd1bd8fc", "65e461dd-186d-427e-aaa2-e9d33ac179ba",
            "de4626c3-1682-4997-b7dc-4f26e48e3179", "551766db-237a-45d5-a673-b8399856780b",
            "35567a7f-3acf-41b7-9b3e-e7e537e3673e", "15540c9f-8cdb-42b8-b4d0-71cd7c6c7724",
            "6f367a11-a7f2-44ba-b5f7-09ba54c621ec", "08fd72b5-3759-414e-ac68-7f1cb386f763",
            "4e046983-5f80-4abf-b748-31df903db8d9", "e24f998f-6317-4f90-ac7c-ef2fe2116cc3",
            "7509ecaf-0e23-4d7e-86d8-6a86d35d0338", "97c68788-c199-47b2-81ef-908c03849813",
            "f1d81486-a127-4455-a0bf-47ebd8883b2a", "a86396a2-a680-4ca9-8728-9370388f5f6c",
            "1a85356d-9c9a-4f2e-97ef-7393516117ff", "1957b157-cbd6-4283-9896-19cec9d5eab7",
            "54741444-045a-46f1-b1a9-7b9e88f79447"
        ]
        
    def _create_session(self) -> requests.Session:
        """Create a requests session with headers"""
        session = requests.Session()
        session.headers.update({
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Accept": "*/*",  # Changed to match Postman
            "Accept-Encoding": "gzip, deflate, br",
            "Accept-Language": "en-US,en;q=0.9",
            "Content-Type": "application/json",
            "Origin": "https://kendali.inaproc.id",
            "Referer": "https://kendali.inaproc.id/",
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "same-origin",
            "Connection": "keep-alive"
        })
        return session
    
    def _build_search_query(self, page: int, per_page: int) -> Dict:
        """Build GraphQL query for searching products (Step 1)"""
        query = """query ($_v0_id: String!, $_v1_input: ListCategoryInput, $_v2_input: AllMinifiedProductCategoryInput!, $_v3_input: SearchProductInput!) {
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
  _v1_getAllProductCategory: getAllProductCategory(input: $_v1_input) {
    ... on ProductCategories {
      __typename
      currentPage
      items {
        id
        name
        type
        productType
        hasVat
        curationEnabled
        ppnPercentage
        isActive
        kbli
        allowedPpnPercentage
      }
      total
      perPage
      lastPage
    }
    ... on GenericError {
      __typename
      code
      message
      reqId
    }
  }
  _v2_allMinifiedProductCategory: allMinifiedProductCategory(input: $_v2_input) {
    ... on AllMinifiedProductCategories {
      __typename
      items {
        id
        level
        name
        parentId
        children {
          id
          level
          name
          parentId
          children {
            id
            level
            name
            parentId
          }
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
  _v3_searchProducts: searchProducts(input: $_v3_input) {
    ... on ListSearchProductResponse {
      total
      perPage
      currentPage
      lastPage
      aggregations {
        ... on CategoryAllLevelAggregations {
          __typename
          categories {
            count
            id
            name
            children {
              count
              id
              name
              children {
                count
                id
                name
              }
            }
          }
        }
      }
      items {
        id
        type
        isActive
        images
        isPreOrder
        isRegionPrice
        isSellerUMKK
        labels
        isWholesale
        defaultPrice
        defaultPriceWithTax
        createdAt
        maxPrice
        maxPriceWithTax
        minPrice
        minPriceWithTax
        tkdn {
          value
          bmpValue
          tkdnBmp
        }
        location {
          name
          regionCode
        }
        category {
          name
        }
        minPrice
        maxPrice
        name
        stockAvailability
        stockAccumulation
        sellerName
        sellerId
        score
        status
        scoreDetail {
          keywordScore
          locationScore
          priceScore
          ratingScore
          tkdnScore
          umkkScore
          unitSoldScore
        }
        isSellerUMKK
        unitSold
        username
        slug
      }
    }
    ... on GenericError {
      __typename
      reqId
      message
      code
    }
  }
}"""
        
        variables = {
            "_v0_id": self.institution_id,
            "_v1_input": {
                "filter": {"level": 1},
                "pagination": {"perPage": 10, "page": 1},
                "sort": [{"field": "NAME", "order": "ASC"}]
            },
            "_v2_input": {"level": 1},
            "_v3_input": {
                "filter": {
                    "strategy": "INTERNAL",
                    "keyword": None,
                    "productTypes": [],
                    "categoryIds": self.category_ids,
                    "sellerTypes": [],
                    "status": ["IN_REVIEW", "PENDING"],
                    "curationTypes": []
                },
                "pagination": {"page": page, "perPage": per_page},
                "sort": []
            }
        }
        
        return {"query": query, "variables": variables}
    
    def _build_detail_query(self, product_id: str) -> Dict:
        """Build GraphQL query for getting product details (Step 2)"""
        query = """query ($_v0_id: String!, $_v1_id: ID!, $_v2_input: MeProductCurationDetailInput!) {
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
  _v1_getProduct: getProduct(id: $_v1_id) {
    ... on Product {
      prices {
        minPurchase
        minPriceWithTax
        maxPrice
        minPrice
        maxPriceWithTax
        minTaxablePrice
        maxTaxablePrice
        productWholesalePrices {
          id
          minQuantity
          price
          priceWithTax
          taxablePrice
        }
        selectedRegionPrice {
          id
          parentRegionCode
          price
          regionCode
          regionLevel
          regionName
          taxablePrice
        }
      }
      brand {
        applicationNumber
        brandName
        expirationDate
        fillingDate
        ownerName
        registrationNumber
        statusName
        url
        status
      }
      category {
        id
        isActive
        name
      }
      categoryType
      description
      id
      images {
        id
        imageUrl
      }
      isActive
      kbki
      masterProductId
      labels
      name
      pdn {
        laborType
        locationType
        materialType
        type
      }
      preOrder {
        sla
      }
      isSellerUMKK
      productAddOns {
        description
        id
        name
        type
        productAddOnVariants {
          description
          id
          name
          price
          priceWithTax
          taxablePrice
        }
        tax {
          ppnPercentage
          ppnTypes
          taxableRate
        }
      }
      productInformations {
        additionalInformations {
          name
          value
          id
          customFormFieldId
        }
        documents {
          customFormFieldId
          id
          name
          value
        }
        mainInformations {
          customFormFieldId
          id
          name
          value
        }
      }
      productOptions {
        id
        option
        valueIds
        optionLevel
        values
      }
      sellerId
      shipping {
        dimensionUnit
        hasSellerShipping
        height
        length
        weight
        weightUnit
        width
      }
      slug
      sni {
        accreditationScheme
        brand
        certificateNumber
        certificationScheme
        companyName
        expirationDate
        productName
        publishedDate
        sniNumber
        url
        spptNumber
        status
      }
      status
      stockUnit {
        primaryUnit
        secondaryUnit
        value
      }
      tkdn {
        bmpDate
        bmpExpirationDate
        bmpValue
        brand
        companyName
        date
        email
        hs
        description
        expirationDate
        number
        producerName
        productType
        specificationId
        standard
        type
        url
        value
        status
        score
        scoringReason
      }
      type
      username
      updatedAt
      createdAt
      variants {
        id
        imageUrl
        isActive
        optionValues
        options
        price
        priceWithTax
        sku
        sortOrder
        stock
        priceWithTax
        taxablePrice
      }
      videoSource
      videoUrl
      unitSold
      tax {
        ppnBmTaxPaymentFileToken
        ppnBmTaxPaymentStatus
        ppnBmType
        ppnBmId
        ppnBmPercentage
        ppnPercentage
        ppnTypes
        taxableRate
      }
      actionReasons {
        description
        reason
        enum
      }
      curationType
      curation {
        id
        productId
        status
        type
        details {
          curatorRoleId
          curatorRoleName
          description
          id
          notes
          productCurationId
          status
          rejectReasons {
            curationType
            description
            enum
            id
            reason
          }
        }
      }
      actionReasonsNotes
      subType
      kfa {
        packageKfaCode
        isConsolidation
        isJkn
        isBlocked
      }
      construction {
        code
        descriptions
        id
        isSmkk
        isUmum
        jobType
        materials {
          code
          coefficient
          formulaCoefficient
          id
          inputCoefficient
          name
          orderNumber
          price
          unit
        }
        name
        referenceType
        unit
        tools {
          code
          coefficient
          formulaCoefficient
          id
          inputCoefficient
          name
          orderNumber
          price
          unit
        }
        workerPackages {
          code
          coefficient
          formulaCoefficient
          id
          inputCoefficient
          name
          orderNumber
          price
          unit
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
  _v2_meProductCurationDetail: meProductCurationDetail(input: $_v2_input) {
    ... on ProductCurationDetail {
      id
      curatorRoleId
      curatorRoleName
      productCurationId
      description
      rejectReasons {
        curationType
        description
        enum
        id
        reason
      }
      status
    }
    ... on GenericError {
      __typename
      code
      reqId
      message
    }
  }
}"""
        
        variables = {
            "_v0_id": self.institution_id,
            "_v1_id": product_id,
            "_v2_input": {"productId": product_id}
        }
        
        return {"query": query, "variables": variables}
    
    def search_products(
        self,
        page: int,
        per_page: int,
        max_retries: int = 5,
        pbar: Optional[tqdm] = None
    ) -> Optional[Dict]:
        """
        Execute Step 1: Search for products
        
        Args:
            page: Page number
            per_page: Items per page
            max_retries: Maximum retry attempts
            pbar: Progress bar for output
            
        Returns:
            Response data or None if failed
        """
        payload = self._build_search_query(page, per_page)
        
        def _print(msg: str):
            if pbar:
                pbar.write(msg)
            else:
                print(msg)
        
        for attempt in range(max_retries):
            try:
                # DEBUG: Log request details on first attempt
                if attempt == 0:
                    _print(f"🔍 DEBUG - Sending request for page {page}:")
                    _print(f"   URL: {self.api_url}")
                    _print(f"   Method: GET (with JSON body)")
                    _print(f"   Cookies: {list(self.cookies.keys())}")
                    _print(f"   Headers: {dict(self.session.headers)}")
                    _print(f"   Page in request: {payload['variables']['_v3_input']['pagination']['page']}")
                
                # Use GET with JSON body (like Postman)
                response = self.session.request(
                    'GET',
                    self.api_url,
                    json=payload,
                    cookies=self.cookies,
                    timeout=self.timeout
                )
                
                # DEBUG: Log response on first attempt
                if attempt == 0:
                    _print(f"📥 DEBUG - Response:")
                    _print(f"   Status: {response.status_code}")
                    _print(f"   Content-Type: {response.headers.get('Content-Type', 'N/A')}")
                    _print(f"   Body length: {len(response.text)} chars")
                    if len(response.text) < 1000:
                        _print(f"   Body: {response.text[:1000]}")
                
                if response.status_code in [200, 201]:
                    try:
                        data = response.json()
                        
                        # Check for GraphQL errors
                        if "errors" in data:
                            _print(f"⚠️  GraphQL errors on page {page}: {data['errors']}")
                            return None
                        
                        return data
                    except json.JSONDecodeError as e:
                        # Response was 200 but not valid JSON
                        _print(f"❌ JSON decode error on page {page} (HTTP {response.status_code})")
                        _print(f"   Response text: {response.text[:500]}")
                        _print(f"   This usually means the page doesn't exist or API is rate limiting")
                        return None
                
                # Handle retry-able errors
                elif response.status_code in [502, 503, 504, 429]:
                    wait_time = (2 ** attempt) + 1
                    _print(f"⚠️  HTTP {response.status_code} on page {page}, retrying in {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                    time.sleep(wait_time)
                    continue
                
                else:
                    _print(f"❌ HTTP {response.status_code} on page {page}: {response.text[:200]}")
                    return None
                    
            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
                wait_time = (2 ** attempt) + 1
                _print(f"⚠️  Network error on page {page}: {str(e)[:100]}, retrying in {wait_time}s...")
                time.sleep(wait_time)
                continue
                
            except Exception as e:
                _print(f"❌ Unexpected error on page {page}: {e}")
                return None
        
        _print(f"❌ Failed to fetch page {page} after {max_retries} retries")
        return None
    
    def get_product_detail(
        self,
        product_id: str,
        max_retries: int = 5,
        pbar: Optional[tqdm] = None
    ) -> Optional[Dict]:
        """
        Execute Step 2: Get product detail by ID
        
        Args:
            product_id: Product ID to fetch
            max_retries: Maximum retry attempts
            pbar: Progress bar for output
            
        Returns:
            Response data or None if failed
        """
        payload = self._build_detail_query(product_id)
        
        def _print(msg: str):
            if pbar:
                pbar.write(msg)
            else:
                print(msg)
        
        for attempt in range(max_retries):
            try:
                # Use GET with JSON body (like Postman)
                response = self.session.request(
                    'GET',
                    self.api_url,
                    json=payload,
                    cookies=self.cookies,
                    timeout=self.timeout
                )
                
                if response.status_code in [200, 201]:
                    try:
                        data = response.json()
                        
                        # Check for GraphQL errors
                        if "errors" in data:
                            _print(f"⚠️  GraphQL errors for product {product_id}: {data['errors']}")
                            return None
                        
                        return data
                    except json.JSONDecodeError as e:
                        # Response was 200 but not valid JSON
                        _print(f"❌ JSON decode error for product {product_id} (HTTP {response.status_code})")
                        _print(f"   Response text: {response.text[:500]}")
                        return None
                
                # Handle retry-able errors
                elif response.status_code in [502, 503, 504, 429]:
                    wait_time = (2 ** attempt) + 1
                    _print(f"⚠️  HTTP {response.status_code} for product {product_id}, retrying in {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                    time.sleep(wait_time)
                    continue
                
                else:
                    _print(f"❌ HTTP {response.status_code} for product {product_id}: {response.text[:200]}")
                    return None
                    
            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
                wait_time = (2 ** attempt) + 1
                _print(f"⚠️  Network error for product {product_id}: {str(e)[:100]}, retrying in {wait_time}s...")
                time.sleep(wait_time)
                continue
                
            except Exception as e:
                _print(f"❌ Unexpected error for product {product_id}: {e}")
                return None
        
        _print(f"❌ Failed to fetch product {product_id} after {max_retries} retries")
        return None
    
    def extract_product_ids(self, response: Dict) -> List[str]:
        """Extract product IDs from Step 1 response"""
        try:
            items = response.get("data", {}).get("_v3_searchProducts", {}).get("items", [])
            return [item["id"] for item in items if "id" in item]
        except Exception as e:
            print(f"Error extracting product IDs: {e}")
            return []
    
    def extract_detail_data(self, response: Dict) -> Optional[Dict]:
        """
        Extract relevant data from Step 2 response
        
        Returns dict with CSV columns:
        - id
        - kategori_level_1
        - type
        - product_type
        - has_vat (null)
        - curation_enabled (null)
        - ppn_percentage (null)
        - is_active
        - kbli
        - allowed_ppn_percentage (null)
        - kfa_number
        - response_api
        - created_at
        - updated_at
        """
        try:
            product = response.get("data", {}).get("_v1_getProduct", {})
            
            if not product or product.get("__typename") == "GenericError":
                return None
            
            # Extract KFA code
            kfa_number = None
            if product.get("kfa") and isinstance(product["kfa"], dict):
                kfa_number = product["kfa"].get("packageKfaCode")
            
            # Extract category name
            kategori_level_1 = None
            if product.get("category") and isinstance(product["category"], dict):
                kategori_level_1 = product["category"].get("name")
            
            return {
                "id": product.get("id"),
                "kategori_level_1": kategori_level_1,
                "type": product.get("type"),
                "product_type": product.get("categoryType"),
                "has_vat": None,  # User requested null
                "curation_enabled": None,  # User requested null
                "ppn_percentage": None,  # User requested null
                "is_active": product.get("isActive"),
                "kbli": product.get("kbki"),  # Note: API returns 'kbki'
                "allowed_ppn_percentage": None,  # User requested null
                "kfa_number": kfa_number,
                "response_api": response,  # Full response
                "created_at": product.get("createdAt"),
                "updated_at": product.get("updatedAt")
            }
            
        except Exception as e:
            print(f"Error extracting detail data: {e}")
            return None
    
    def _save_to_csv(
        self,
        data: Dict,
        csv_file: str,
        write_header: bool,
        existing_ids: Set[str]
    ) -> Tuple[int, int]:
        """
        Save a single product to CSV
        
        Returns:
            Tuple of (new_count, duplicate_count)
        """
        product_id = data.get("id")
        
        # Check for duplicate
        if product_id in existing_ids:
            return 0, 1
        
        # Add to existing IDs
        existing_ids.add(product_id)
        
        # Convert response_api to JSON string
        if data.get("response_api"):
            data["response_api"] = json.dumps(data["response_api"], default=str)
        
        # Write to CSV
        try:
            with open(csv_file, 'a', newline='', encoding='utf-8') as f:
                fieldnames = [
                    "id", "kategori_level_1", "type", "product_type",
                    "has_vat", "curation_enabled", "ppn_percentage",
                    "is_active", "kbli", "allowed_ppn_percentage",
                    "kfa_number", "response_api", "created_at", "updated_at"
                ]
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                
                if write_header:
                    writer.writeheader()
                
                writer.writerow(data)
            
            return 1, 0
            
        except Exception as e:
            print(f"Error writing to CSV: {e}")
            return 0, 0
    
    def fetch_all(
        self,
        start_page: int = 10000,
        per_page: int = 50,
        csv_file: Optional[str] = None,
        refresh_tokens: bool = True,
        refresh_interval_seconds: int = 90,
        token_refresher: Optional[TokenRefresher] = None,
        delay: float = 0.5,
        max_retries: int = 5
    ) -> List[Dict]:
        """
        Fetch all detail alkes data using backward pagination
        
        Args:
            start_page: Starting page number (default 10000, goes backward to 1)
            per_page: Items per page for search query
            csv_file: Path to CSV file for saving data
            refresh_tokens: Whether to refresh tokens periodically
            refresh_interval_seconds: Seconds between token refreshes
            token_refresher: TokenRefresher instance
            delay: Delay between requests (seconds)
            max_retries: Maximum retry attempts
            
        Returns:
            List of all extracted data
        """
        all_data = []
        
        # Load existing IDs from CSV if it exists
        existing_ids = set()
        if csv_file and Path(csv_file).exists():
            print(f"\n📂 Loading existing data from {csv_file} for duplicate detection...")
            try:
                with open(csv_file, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        if 'id' in row and row['id']:
                            existing_ids.add(row['id'])
                print(f"✓ Loaded {len(existing_ids)} existing IDs from CSV")
            except Exception as e:
                print(f"⚠️  Could not load existing CSV: {e}")
                existing_ids = set()
        
        # Determine if we need to write CSV header
        write_header = not (csv_file and Path(csv_file).exists())
        
        # Refresh tokens before starting
        last_refresh_time = time.time()
        if refresh_tokens and token_refresher:
            print(f"\n🔄 Refreshing tokens before starting...")
            status, new_tokens = token_refresher.get_valid_tokens()
            if status:
                # Build cookie DICT from ONLY the 3 auth tokens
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
                last_refresh_time = time.time()
                print(f"✓ Tokens refreshed - using {len(self.cookies)} cookies")
            else:
                print("⚠️  Initial token refresh failed, using existing cookies...")
        
        print(f"\n🔍 Starting backward pagination from page {start_page} to page 1...")
        print(f"   Per page: {per_page}")
        print(f"   CSV output: {csv_file if csv_file else 'None'}")
        print(f"   Token refresh: every {refresh_interval_seconds}s" if refresh_tokens else "   Token refresh: disabled")
        
        # Progress tracking
        pages_with_data = 0
        pages_without_data = 0
        total_products_found = 0
        total_products_processed = 0
        total_products_failed = 0
        total_duplicates = 0
        consecutive_empty_pages = 0
        max_consecutive_empty = 100  # Stop if 100 consecutive pages have no data
        
        # Backward pagination: from start_page down to 1
        for page in range(start_page, 0, -1):
            # Check if we need to refresh tokens (time-based)
            if refresh_tokens and token_refresher and refresh_interval_seconds:
                current_time = time.time()
                time_elapsed = current_time - last_refresh_time
                if time_elapsed >= refresh_interval_seconds:
                    print(f"\n🔄 Refreshing tokens ({int(time_elapsed)}s elapsed)...")
                    status, new_tokens = token_refresher.get_valid_tokens()
                    if status:
                        # Build cookie DICT from ONLY the 3 auth tokens
                        required_keys = ["gtp.accessToken", "gtp.userInfo", "__Secure.ss-tkn-internal"]
                        self.cookies = {}
                        for key in required_keys:
                            if key in new_tokens:
                                self.cookies[key] = new_tokens[key]
                        self.session = self._create_session()
                        last_refresh_time = time.time()
                        print(f"✓ Tokens refreshed")
                    else:
                        print("⚠️  Token refresh failed")
            
            # Step 1: Search products on this page
            print(f"\n📄 Page {page}: Searching for products...")
            response = self.search_products(page, per_page, max_retries=max_retries)
            
            if not response:
                print(f"⚠️  Failed to fetch page {page}, continuing to next page...")
                pages_without_data += 1
                consecutive_empty_pages += 1
                
                # Stop if too many consecutive empty pages
                if consecutive_empty_pages >= max_consecutive_empty:
                    print(f"\n⚠️  Reached {consecutive_empty_pages} consecutive empty pages. Stopping pagination.")
                    break
                
                time.sleep(delay)
                continue
            
            # Extract product IDs
            product_ids = self.extract_product_ids(response)
            
            if not product_ids:
                print(f"📭 Page {page}: No products found")
                pages_without_data += 1
                consecutive_empty_pages += 1
                
                # Stop if too many consecutive empty pages
                if consecutive_empty_pages >= max_consecutive_empty:
                    print(f"\n⚠️  Reached {consecutive_empty_pages} consecutive empty pages. Stopping pagination.")
                    break
                
                time.sleep(delay)
                continue
            
            # Reset consecutive empty counter when we find data
            consecutive_empty_pages = 0
            pages_with_data += 1
            total_products_found += len(product_ids)
            print(f"✓ Page {page}: Found {len(product_ids)} products")
            
            # Step 2: Fetch details for each product
            pbar = tqdm(product_ids, desc=f"Page {page} details", unit="product")
            page_processed = 0
            page_failed = 0
            page_duplicates = 0
            
            for product_id in pbar:
                # Check for duplicate before fetching
                if product_id in existing_ids:
                    page_duplicates += 1
                    total_duplicates += 1
                    pbar.set_postfix_str(f"Processed: {page_processed}, Dup: {page_duplicates}, Fail: {page_failed}")
                    continue
                
                # Small delay between product fetches
                time.sleep(delay / 2)
                
                # Fetch product detail
                detail_response = self.get_product_detail(product_id, max_retries=max_retries, pbar=pbar)
                
                if not detail_response:
                    page_failed += 1
                    total_products_failed += 1
                    pbar.set_postfix_str(f"Processed: {page_processed}, Dup: {page_duplicates}, Fail: {page_failed}")
                    continue
                
                # Extract data
                data = self.extract_detail_data(detail_response)
                
                if not data:
                    page_failed += 1
                    total_products_failed += 1
                    pbar.set_postfix_str(f"Processed: {page_processed}, Dup: {page_duplicates}, Fail: {page_failed}")
                    continue
                
                # Save to CSV if provided
                if csv_file:
                    new_count, dup_count = self._save_to_csv(data, csv_file, write_header, existing_ids)
                    write_header = False  # Only write header once
                    
                    if dup_count > 0:
                        page_duplicates += dup_count
                        total_duplicates += dup_count
                    elif new_count > 0:
                        page_processed += 1
                        total_products_processed += 1
                
                all_data.append(data)
                pbar.set_postfix_str(f"Processed: {page_processed}, Dup: {page_duplicates}, Fail: {page_failed}")
            
            pbar.close()
            
            print(f"✓ Page {page} complete: {page_processed} processed, {page_duplicates} duplicates, {page_failed} failed")
            
            # Rate limiting between pages
            time.sleep(delay)
        
        # Final summary
        print(f"\n{'='*60}")
        print(f"✅ Backward pagination complete!")
        print(f"{'='*60}")
        print(f"📊 Statistics:")
        print(f"   Pages with data: {pages_with_data}")
        print(f"   Pages without data: {pages_without_data}")
        print(f"   Total products found: {total_products_found}")
        print(f"   Total products processed: {total_products_processed}")
        print(f"   Total duplicates skipped: {total_duplicates}")
        print(f"   Total failed: {total_products_failed}")
        
        if csv_file:
            unique_count = len(existing_ids)
            print(f"\n✓ CSV file '{csv_file}' contains {unique_count} unique products")
        
        return all_data


def load_cookies_from_file(cookies_file: str = "cookies.txt") -> Dict[str, str]:
    """
    Load cookies from cookies.txt file
    
    Returns:
        Dictionary with ALL cookies (including CSRF and Cloudflare tokens)
    """
    # Try multiple possible locations
    possible_paths = [
        Path(__file__).parent.parent / "config" / cookies_file,
        Path(__file__).parent / cookies_file,
        Path(cookies_file)
    ]
    
    for cookies_path in possible_paths:
        if cookies_path.exists():
            try:
                with open(cookies_path, 'r') as f:
                    cookies_string = f.read().strip()
                
                if not cookies_string:
                    continue
                
                # Parse cookie string into dictionary - KEEP ALL COOKIES
                cookies_dict = {}
                for cookie in cookies_string.split(';'):
                    cookie = cookie.strip()
                    if '=' in cookie:
                        key, value = cookie.split('=', 1)
                        cookies_dict[key.strip()] = value.strip()
                
                # Check for minimum required auth cookies
                required_keys = ["gtp.accessToken", "gtp.userInfo", "__Secure.ss-tkn-internal"]
                has_all_required = all(key in cookies_dict for key in required_keys)
                
                if has_all_required:
                    print(f"✓ Loaded {len(cookies_dict)} cookies from {cookies_path}")
                    print(f"  Cookie keys: {', '.join(cookies_dict.keys())}")
                    return cookies_dict
                else:
                    missing = [k for k in required_keys if k not in cookies_dict]
                    print(f"⚠️  Missing required cookies in {cookies_path}: {', '.join(missing)}")
                    
            except Exception as e:
                print(f"⚠️  Error reading {cookies_path}: {e}")
                continue
    
    raise FileNotFoundError(f"Could not find or parse {cookies_file}")


def main():
    """Main execution function"""
    # Configuration from environment variables
    START_PAGE = int(os.getenv("START_PAGE", "10"))
    PER_PAGE = int(os.getenv("PER_PAGE", "100"))
    OUTPUT_CSV = os.getenv("OUTPUT_CSV", "detail_alkes_data.csv")
    REFRESH_INTERVAL = int(os.getenv("REFRESH_INTERVAL_SECONDS", "90"))
    DELAY = float(os.getenv("DELAY", "0.5"))
    MAX_RETRIES = int(os.getenv("MAX_RETRIES", "5"))
    LOG_TOKENS = os.getenv("LOG_TOKENS", "false").lower() == "true"
    
    # Resolve CSV path
    if not os.path.isabs(OUTPUT_CSV):
        csv_path = Path(__file__).parent.parent / "data" / "csv" / OUTPUT_CSV
    else:
        csv_path = Path(OUTPUT_CSV)
    
    # Ensure CSV directory exists
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    
    print("="*60)
    print("Detail Alkes Fetcher - Two-Step GraphQL Process")
    print("="*60)
    print(f"Configuration:")
    print(f"  Start Page: {START_PAGE}")
    print(f"  Per Page: {PER_PAGE}")
    print(f"  Output CSV: {csv_path}")
    print(f"  Refresh Interval: {REFRESH_INTERVAL}s")
    print(f"  Delay: {DELAY}s")
    print(f"  Max Retries: {MAX_RETRIES}")
    print("="*60)
    
    try:
        # Load cookies
        print("\n📂 Loading cookies...")
        cookies = load_cookies_from_file()
        
        # Initialize token refresher
        print("\n🔧 Initializing token refresher...")
        # Use absolute paths for cookies and token files
        cookies_file_path = Path(__file__).parent.parent / "config" / "cookies.txt"
        tokens_file_path = Path(__file__).parent.parent / "data" / "json" / "updated_tokens.json"
        token_refresher = TokenRefresher(
            cookies_file=str(cookies_file_path),
            token_file=str(tokens_file_path)
        )
        
        # Initialize fetcher
        print("\n🚀 Initializing fetcher...")
        fetcher = DetailAlkesFetcher(
            cookies=cookies,
            log_tokens=LOG_TOKENS
        )
        
        # Fetch all data with backward pagination
        print("\n📥 Starting backward pagination...")
        data = fetcher.fetch_all(
            start_page=START_PAGE,
            per_page=PER_PAGE,
            csv_file=str(csv_path),
            refresh_tokens=True,
            refresh_interval_seconds=REFRESH_INTERVAL,
            token_refresher=token_refresher,
            delay=DELAY,
            max_retries=MAX_RETRIES
        )
        
        print(f"\n✅ Complete! Processed {len(data)} products")
        print(f"✓ Data saved to: {csv_path}")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        print("✓ Progress has been saved to CSV (if configured)")
        sys.exit(0)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

