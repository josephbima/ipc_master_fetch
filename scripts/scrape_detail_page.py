#Scrape Detail Alkes Page
import requests
import json
import csv
import os
import sys
import time
from pathlib import Path
from tqdm import tqdm

# Add parent directory to path to import token_refresh
sys.path.insert(0, str(Path(__file__).parent))
from token_refresh import TokenRefresher

def build_detail_query(product_id):
    """Build GraphQL query for getting product details"""
    query = """query ($_v0_id: String!, $_v1_id: ID!) {
  _v0_getInstitutionByID: getInstitutionByID(id: $_v0_id) {
    ... on Institution {
      __typename
      institution {
        institutionType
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
      id
      type
      isActive
      kbki
      categoryType
      createdAt
      updatedAt
      sellerId
      category {
        id
        name
      }
      kfa {
        packageKfaCode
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
    
    return {
        "query": query,
        "variables": {
            "_v0_id": "01JBJWJ3KV07B6TACDWVBG6PMR",
            "_v1_id": product_id,
            "_v2_input": {
            "productId": product_id
        }
        }
    }

def extract_detail_data(response, product_id):
    """Extract detailed product data from API response"""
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
            "has_vat": None,  # Not available in response
            "curation_enabled": None,  # Not available in response
            "ppn_percentage": None,  # Not available in response
            "is_active": product.get("isActive"),
            "kbli": product.get("kbki"),
            "allowed_ppn_percentage": None,  # Not available in response
            "kfa_number": kfa_number,
            "response_api": json.dumps(response),  # Store as JSON string
            "created_at": product.get("createdAt"),
            "seller_id": product.get("sellerId")
        }
        
    except Exception as e:
        print(f"❌ Error extracting detail data for product {product_id}: {e}")
        return None

#setup csv
csv_file = "data_detail.csv"
fieldnames = [
    "id",
    "kategori_level_1",
    "type",
    "product_type",
    "has_vat",
    "curation_enabled",
    "ppn_percentage",
    "is_active",
    "kbli",
    "allowed_ppn_percentage",
    "kfa_number",
    "response_api",
    "created_at",
    "seller_id"
]
#csv function
def append_to_csv(filename, data, fieldnames):
    """Appends a list of dictionaries to an existing CSV file."""
    
    # Check if the file already exists (to decide if we need to write the header)
    file_exists = os.path.exists(filename)
    
    try:
        # Open the file in append mode ('a'). 
        # newline='' prevents extra blank rows on Windows.
        with open(filename, 'a', newline='', encoding='utf-8') as csvfile:
            
            # Create a DictWriter object
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            # Write the header ONLY if the file is new (i.e., didn't exist before)
            if not file_exists:
                writer.writeheader()
                tqdm.write(f"Created new file and wrote header to {filename}.")

            # Write the new data rows
            writer.writerows(data)

    except Exception as e:
        tqdm.write(f"❌ An error occurred while writing the CSV file: {e}")


# Hardcoded categoryId to lastPage mapping (from previous run)
categoryId_lastPage_map = {
    "2e96d2d4-544b-4bc9-9a65-3f611fba39ee": 5,
    "11785665-688f-4c92-a140-8a5f89178c63": 10,
    "5d38aaae-78e0-48b5-9b38-0d243075889b": 2,
    "ef84ba66-e31d-43ef-9943-c509a895f9e7": 34,
    "19da1775-0450-40d1-8857-0bf65036ea2a": 100,
    "83f8f27e-12d9-4466-b52f-377cce8d65f0": 1,
    "d8e10237-703f-46f8-b687-2ca9561af029": 2,
    "1eaa55bd-ebfc-4c46-83b4-e55e5da9ad84": 2,
    "c3c1bbbd-42f6-4ef3-8cd9-957547a16777": 9,
    "7733d110-7ddf-43da-a4f4-2008cb358898": 16,
    "17144cf7-7a5f-4997-9f0d-17ea0e202f18": 1,
    "fbea2b49-97d0-4715-a71f-dd5e7e20f6a2": 11,
    "33e42238-a6b5-4ab2-a395-990a694aaac6": 13,
    "104de79b-d577-4220-b173-5f15aad8cccf": 1,
    "f3e2eaa6-13fd-4c79-96a0-5e0648c43f31": 3,
    "f3f9e9e2-d29d-4c8f-8502-8117fe713b0a": 2,
    "1b88bf52-0525-4a29-8fdc-90d9ed224d70": 1,
    "39020da7-49fb-4ca0-9723-e2f1678c4931": 3,
    "b7fae594-c491-4f0f-bbbb-44bada63f946": 3,
    "86895789-2307-4999-b3e7-8c4ed3c1d420": 1,
    "a399a2e0-8e12-4974-968f-37e2cac76f62": 4,
    "e0c8497d-5285-4aea-97e3-6440a4824655": 4,
    "90fdbb14-2c8b-479a-8073-0b15a88ded1c": 2,
    "0547bd4f-42a1-43c7-9fb4-ead045050654": 2,
    "dc943646-0451-4840-96a0-edb9bcc2ad6e": 1,
    "f5fa9d05-d819-4996-a513-be49dd57f4f9": 4,
    "a7905c9b-94cd-49ad-9a3b-1d1c782415f6": 1,
    "d984c47b-856c-479d-b2b4-e33c906d7fc0": 4,
    "37af2ab9-129f-4c89-866d-a85aa7ac7b1c": 7,
    "19731c46-ebf5-4a5e-a978-547c1102d42f": 4,
    "17650f68-4972-41c6-a44f-0e9384e73741": 5,
    "59aefb5f-e014-4354-9374-6cf45dd290c1": 2,
    "e3d9f96f-32f6-4847-93f1-a5e801744cbc": 6,
    "21576b2a-3133-4c58-80d5-80b1782f9896": 20,
    "c20151d6-d1e6-4fe5-a6a3-12ae8eb0fc02": 17,
    "1042afbc-344f-402f-b114-7cc00901bbdc": 7,
    "1dc76791-5b29-4d4b-8abb-53019a34d74a": 7,
    "62f03486-bffb-4a90-b5b3-68baaffa4bb3": 22,
    "c226969c-885e-4588-8eee-1b9092813f6d": 3,
    "a710e8a6-ad87-4623-87e9-f3adeb7da194": 4,
    "f815d3ec-0087-4b13-b479-2ff61c3d3ec6": 17,
    "33cdafbd-31a8-4ef3-a47d-5c491f3e7fb9": 22,
    "8d825c0a-3896-470f-819e-3e31fa7820fd": 3,
    "28e44301-09c6-4242-9b0e-7252d24c1a53": 5,
    "1b33030d-0eb5-4e0b-8b15-366ee8e7b5c6": 3,
    "f3e3a547-2637-42e1-a60d-00ac69c80960": 2,
    "7d5747d0-4db5-4ec8-a130-911b8602d26d": 1
}

# Initialize token refresher
print("🔧 Initializing TokenRefresher...")
cookies_file_path = Path(__file__).parent.parent / "config" / "cookies.txt"
tokens_file_path = Path(__file__).parent.parent / "data" / "json" / "updated_tokens.json"
token_refresher = TokenRefresher(
    cookies_file=str(cookies_file_path),
    token_file=str(tokens_file_path)
)

def fetch_product_detail_with_retry(product_id, url, headers, cookies, max_retries=5, log_detail=False):
    """Fetch product detail with exponential backoff retry logic"""
    for attempt in range(max_retries):
        try:
            detail_payload = build_detail_query(product_id)
            detail_response = requests.post(url, headers=headers, json=detail_payload, cookies=cookies)
            
            if detail_response.status_code == 200:
                detail_data_json = detail_response.json()
                
                # LOG STEP 2 RESPONSE (only for first product or if explicitly requested)
                if log_detail:
                    tqdm.write("\n" + "="*70)
                    tqdm.write("📝 STEP 2 RESPONSE - GET PRODUCT DETAIL")
                    tqdm.write("="*70)
                    tqdm.write(f"Product ID: {product_id}")
                    tqdm.write(f"HTTP Status: {detail_response.status_code}")
                    tqdm.write("\nFull API Response:")
                    tqdm.write(json.dumps(detail_data_json, indent=2))
                    tqdm.write("="*70 + "\n")
                
                # Check for GraphQL errors
                if detail_data_json.get("errors"):
                    tqdm.write(f"  ⚠️  GraphQL error for product {product_id}:")
                    tqdm.write(f"     {json.dumps(detail_data_json.get('errors'), indent=6)}")
                    return None
                
                # Extract detail data
                product_detail = extract_detail_data(detail_data_json, product_id)
                
                # Log extracted data (only for first product or if explicitly requested)
                if log_detail and product_detail:
                    tqdm.write("\n📊 Extracted Product Detail:")
                    tqdm.write(json.dumps(product_detail, indent=2, default=str))
                    tqdm.write("")
                
                return product_detail
            else:
                raise Exception(f"HTTP {detail_response.status_code}")
                
        except Exception as e:
            wait_time = (2 ** attempt) * 0.5  # Exponential backoff: 0.5s, 1s, 2s, 4s, 8s
            if attempt < max_retries - 1:
                tqdm.write(f"  ⚠️  Attempt {attempt + 1}/{max_retries} failed for product {product_id}: {e}")
                tqdm.write(f"  ⏳ Retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                tqdm.write(f"  ❌ Failed to fetch product {product_id} after {max_retries} attempts: {e}")
                return None
    
    return None

# Main processing loop
print(f"\n📦 Starting to process {len(categoryId_lastPage_map)} categories...")
print(f"=" * 70)

# API endpoint
url = "https://kendali.inaproc.id/graphql"

# Progress bar for categories
category_pbar = tqdm(
    categoryId_lastPage_map.items(), 
    desc="📦 Categories", 
    total=len(categoryId_lastPage_map),
    position=0,
    leave=True
)

for categoryId, lastPage in category_pbar:
    # Update category progress bar description
    category_pbar.set_description(f"📦 Category {categoryId[:8]}...")
    
    tqdm.write(f"\n{'='*70}")
    tqdm.write(f"🔍 Processing categoryId: {categoryId}")
    tqdm.write(f"📄 Pages to fetch: {lastPage}")
    tqdm.write(f"{'='*70}")
    
    startPage = 1
    
    # Skip if lastPage is invalid
    if lastPage is None or lastPage < 1:
        tqdm.write(f"⚠️ Skipping categoryId {categoryId}: invalid lastPage")
        continue

    # Progress bar for pages
    page_pbar = tqdm(
        range(lastPage, startPage-1, -1),
        desc=f"  📄 Pages",
        position=1,
        leave=False
    )
    
    for currentPage in page_pbar:
        # Update page progress bar
        page_pbar.set_description(f"  📄 Page {currentPage}/{lastPage}")
        
        # Get fresh tokens for each page
        status, new_tokens = token_refresher.get_valid_tokens()
        if not status:
            tqdm.write(f"❌ Failed to get valid tokens for page {currentPage}")
            continue

        # Setup cookies from tokens
        cookies = {
            "gtp.accessToken": new_tokens["gtp.accessToken"],
            "gtp.userInfo": new_tokens["gtp.userInfo"],
            "__Secure.ss-tkn-internal": new_tokens["__Secure.ss-tkn-internal"]
        }

        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; MyApp/1.0)",
            "Content-Type": "application/json",
        }
        
        tqdm.write(f"📄 Working on page {currentPage}/{lastPage} for categoryId {categoryId[:8]}...")
        payload = {
            "query": "query ($_v0_id: String!, $_v1_input: ListCategoryInput, $_v2_input: AllMinifiedProductCategoryInput!, $_v3_input: SearchProductInput!) {\n  _v0_getInstitutionByID: getInstitutionByID(id: $_v0_id) {\n    ... on Institution {\n      __typename\n      company {\n        bentukUsaha\n        bidangIndustri\n        id\n        name\n        status\n      }\n      institution {\n        institutionType\n      }\n      klpd {\n        jenisKlpd\n        kodeKlpd\n        namaKlpd\n        namaKlpdEcatalog\n        namaKlpdPadi\n        namaKlpdSakti\n        namaKlpdSipd\n        namaKlpdSirup\n      }\n      satker {\n        kodeKlpd\n        namaKlpd\n        institutionId\n        jenisSatker\n        kodeSatker\n        namaSatker\n        namaSatkerEcatalog\n        namaSatkerPadi\n        namaSatkerSakti\n        namaSatkerSipd\n        namaSatkerSirup\n        namaSatkerTrx\n      }\n    }\n    ... on GenericError {\n      __typename\n      code\n      message\n      reqId\n    }\n  }\n  _v1_getAllProductCategory: getAllProductCategory(input: $_v1_input) {\n    ... on ProductCategories {\n      __typename\n      currentPage\n      items {\n        id\n        name\n        type\n        productType\n        hasVat\n        curationEnabled\n        ppnPercentage\n        isActive\n        kbli\n        allowedPpnPercentage\n      }\n      total\n      perPage\n      lastPage\n    }\n    ... on GenericError {\n      __typename\n      code\n      message\n      reqId\n    }\n  }\n  _v2_allMinifiedProductCategory: allMinifiedProductCategory(input: $_v2_input) {\n    ... on AllMinifiedProductCategories {\n      __typename\n      items {\n        id\n        level\n        name\n        parentId\n        children {\n          id\n          level\n          name\n          parentId\n          children {\n            id\n            level\n            name\n            parentId\n          }\n        }\n      }\n    }\n    ... on GenericError {\n      __typename\n      code\n      message\n      reqId\n    }\n  }\n  _v3_searchProducts: searchProducts(input: $_v3_input) {\n    ... on ListSearchProductResponse {\n      total\n      perPage\n      currentPage\n      lastPage\n      aggregations {\n        ... on CategoryAllLevelAggregations {\n          __typename\n          categories {\n            count\n            id\n            name\n            children {\n              count\n              id\n              name\n              children {\n                count\n                id\n                name\n              }\n            }\n          }\n        }\n      }\n      items {\n        id\n        type\n        isActive\n        images\n        isPreOrder\n        isRegionPrice\n        isSellerUMKK\n        labels\n        isWholesale\n        defaultPrice\n        defaultPriceWithTax\n        createdAt\n        maxPrice\n        maxPriceWithTax\n        minPrice\n        minPriceWithTax\n        tkdn {\n          value\n          bmpValue\n          tkdnBmp\n        }\n        location {\n          name\n          regionCode\n        }\n        category {\n          name\n        }\n        minPrice\n        maxPrice\n        name\n        stockAvailability\n        stockAccumulation\n        sellerName\n        sellerId\n        score\n        status\n        scoreDetail {\n          keywordScore\n          locationScore\n          priceScore\n          ratingScore\n          tkdnScore\n          umkkScore\n          unitSoldScore\n        }\n        isSellerUMKK\n        unitSold\n        username\n        slug\n      }\n    }\n    ... on GenericError {\n      __typename\n      reqId\n      message\n      code\n    }\n  }\n}",
            "variables": {
                "_v0_id": "01JBJWJ3KV07B6TACDWVBG6PMR",
                "_v1_input": {
                    "filter": {
                        "level": 1
                    },
                    "pagination": {
                        "perPage": 10,
                        "page": 1
                    },
                    "sort": [
                        {
                            "field": "NAME",
                            "order": "ASC"
                        }
                    ]
                },
                "_v2_input": {
                    "level": 1
                },
                "_v3_input": {
                    "filter": {
                        "strategy": "INTERNAL",
                        "keyword": None,
                        "productTypes": [],
                        "categoryIds": [
                            categoryId
                        ],
                        "sellerTypes": [],
                        "status": [
                            "IN_REVIEW",
                            "PENDING",
                            "REJECTED",
                            "FREEZE",
                            "INACTIVE",
                            "ACTIVE"
                        ],
                        "curationTypes": []
                    },
                    "pagination": {
                        "page": currentPage,
                        "perPage": 100
                    },
                    "sort": []
                }
            }
        }
        try:
            # Send the POST request (STEP 1: Search for products)
            response = requests.post(url, headers=headers, json=payload, cookies=cookies)

            # Check for a successful response (status code 200)
            if response.status_code == 200:
                tqdm.write("✅ STEP 1: Search Request Successful!")
                tqdm.write(f"Status Code: {response.status_code}")

                # Try to print the JSON response content if applicable
                try:
                    data = response.json()
                    
                    # LOG STEP 1 RESPONSE
                    tqdm.write("\n" + "="*70)
                    tqdm.write("📝 STEP 1 RESPONSE - SEARCH PRODUCTS")
                    tqdm.write("="*70)
                    
                    # Check for GraphQL errors
                    if data.get("errors"):
                        tqdm.write(f"❌ GraphQL error: {json.dumps(data.get('errors'), indent=2)}")
                        continue
                    
                    # Log search results metadata
                    search_results = data.get("data",{}).get("_v3_searchProducts",{})
                    tqdm.write(f"Total products in category: {search_results.get('total', 'N/A')}")
                    tqdm.write(f"Current page: {search_results.get('currentPage', 'N/A')}")
                    tqdm.write(f"Last page: {search_results.get('lastPage', 'N/A')}")
                    tqdm.write(f"Per page: {search_results.get('perPage', 'N/A')}")
                    
                    itemPages = search_results.get("items",[])
                    tqdm.write(f"\n📦 Found {len(itemPages)} products on this page")
                    
                    # Log first product as sample
                    if itemPages:
                        tqdm.write(f"\n📋 Sample product from search results:")
                        sample = itemPages[0]
                        tqdm.write(json.dumps({
                            "id": sample.get("id"),
                            "name": sample.get("name"),
                            "sellerName": sample.get("sellerName"),
                            "sellerId": sample.get("sellerId"),
                            "status": sample.get("status"),
                            "isActive": sample.get("isActive"),
                            "category": sample.get("category", {}).get("name")
                        }, indent=2))
                    tqdm.write("="*70 + "\n")
                    
                    # Fetch detail for each product and save immediately
                    products_saved = 0
                    
                    # Progress bar for products
                    product_pbar = tqdm(
                        enumerate(itemPages, 1),
                        total=len(itemPages),
                        desc=f"    🔍 Products",
                        position=2,
                        leave=False
                    )
                    
                    for idx, item in product_pbar:
                        product_id = item.get("id")
                        if not product_id:
                            continue
                        
                        # Update product progress bar
                        product_pbar.set_description(f"    🔍 Product {idx}/{len(itemPages)}")
                        
                        # Fetch product detail with retry (log detail for first product only)
                        log_this_product = (idx == 1)  # Only log first product of each page
                        product_detail = fetch_product_detail_with_retry(
                            product_id, url, headers, cookies, max_retries=5, log_detail=log_this_product
                        )
                        
                        if product_detail:
                            # Append to CSV immediately
                            append_to_csv(csv_file, [product_detail], fieldnames)
                            products_saved += 1
                            product_pbar.set_postfix(saved=products_saved, id=product_id[:8])
                        else:
                            tqdm.write(f"  ⚠️  Skipping product {product_id}")
                    
                    product_pbar.close()
                    tqdm.write(f"\n  📊 Page {currentPage} summary: {products_saved}/{len(itemPages)} products saved")

                except requests.exceptions.JSONDecodeError:
                    tqdm.write("\nResponse Content (not JSON):")
                    tqdm.write(response.text)

            else:
                tqdm.write(f"❌ Request Failed with Status Code: {response.status_code}")
                tqdm.write(f"Response Content: {response.text}")

        except requests.exceptions.RequestException as e:
            # Handle network or request-related errors
            tqdm.write(f"❌ An error occurred: {e}")
    
    page_pbar.close()

category_pbar.close()
tqdm.write("\n" + "="*70)
tqdm.write("🎉 All categories processed!")
tqdm.write("="*70)
