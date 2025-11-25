# Fetch Detail Alkes Guide

## Overview

`fetch_detail_alkes.py` is a two-step GraphQL scraper that fetches detailed product information from the Inaproc API.

## How It Works

### Step 1: Search Products (Backward Pagination)
- Starts from page **10000** and works backward to page **1**
- Uses GraphQL query to search products with specific category filters
- Extracts all product IDs from each page
- Skips pages with no products

### Step 2: Fetch Product Details
- For each product ID found in Step 1:
  - Fetches detailed product information via GraphQL
  - Extracts KFA code from `kfa.packageKfaCode`
  - Extracts other product metadata
  - Saves to CSV incrementally (one row per product)

## CSV Output Columns

| Column | Description | Source |
|--------|-------------|--------|
| `id` | Product ID | `_v1_getProduct.id` |
| `kategori_level_1` | Category name | `_v1_getProduct.category.name` |
| `type` | Product type | `_v1_getProduct.type` |
| `product_type` | Category type | `_v1_getProduct.categoryType` |
| `has_vat` | Has VAT (always null) | - |
| `curation_enabled` | Curation enabled (always null) | - |
| `ppn_percentage` | PPN percentage (always null) | - |
| `is_active` | Is active | `_v1_getProduct.isActive` |
| `kbli` | KBLI code | `_v1_getProduct.kbki` |
| `allowed_ppn_percentage` | Allowed PPN (always null) | - |
| `kfa_number` | KFA package code | `_v1_getProduct.kfa.packageKfaCode` |
| `response_api` | Full JSON response | Full response |
| `created_at` | Created timestamp | `_v1_getProduct.createdAt` |
| `updated_at` | Updated timestamp | `_v1_getProduct.updatedAt` |

## Features

### ✅ Backward Pagination
- Starts from page 10000 → down to page 1
- Handles API's misleading `lastPage: 10000` response
- Automatically skips pages with no data

### ✅ Token Refresh
- Automatically refreshes authentication tokens every 90 seconds (configurable)
- Uses the same token management as `fetch_master_alkes.py`

### ✅ Retry Logic with Exponential Backoff
- Retries on transient errors: 502, 503, 504, 429
- Exponential backoff: waits 2^attempt + 1 seconds
- Maximum 5 retries per request (configurable)

### ✅ Duplicate Detection
- Loads existing product IDs from CSV at startup
- Skips products that are already in the CSV
- Safe to resume if interrupted

### ✅ Progress Tracking
- Progress bar for each page showing products processed
- Real-time statistics: processed, duplicates, failures
- Final summary with total counts

### ✅ Incremental CSV Saving
- Saves each product immediately after fetching
- Append mode: never overwrites existing data
- Proper JSON formatting for `response_api` field

### ✅ Error Handling
- Handles missing `kfa` field gracefully (sets to null)
- Continues processing if one product fails
- Network error recovery with retries

## Usage

### Basic Usage

```bash
cd /Users/bimajenie/Documents/04-Github/inaproc-kemenkes-scraper/scripts
python3 fetch_detail_alkes.py
```

### With Environment Variables

```bash
# Start from page 5000 instead of 10000
START_PAGE=5000 python3 fetch_detail_alkes.py

# Custom output file
OUTPUT_CSV=my_detail_data.csv python3 fetch_detail_alkes.py

# Change refresh interval to 60 seconds
REFRESH_INTERVAL_SECONDS=60 python3 fetch_detail_alkes.py

# Combine multiple settings
START_PAGE=3000 \
PER_PAGE=100 \
OUTPUT_CSV=detail_alkes_custom.csv \
REFRESH_INTERVAL_SECONDS=120 \
DELAY=1.0 \
python3 fetch_detail_alkes.py
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `START_PAGE` | `10000` | Starting page (backward pagination) |
| `PER_PAGE` | `50` | Products per page in search query |
| `OUTPUT_CSV` | `detail_alkes_data.csv` | Output CSV filename |
| `REFRESH_INTERVAL_SECONDS` | `90` | Seconds between token refreshes |
| `DELAY` | `0.5` | Delay between requests (seconds) |
| `MAX_RETRIES` | `5` | Maximum retry attempts |
| `LOG_TOKENS` | `false` | Log token values (for debugging) |

## Output Location

- Default: `/Users/bimajenie/Documents/04-Github/inaproc-kemenkes-scraper/data/csv/detail_alkes_data.csv`
- Can be customized with `OUTPUT_CSV` environment variable

## Resuming After Interruption

The script automatically detects existing data in the CSV file and skips duplicates:

1. If you interrupt the script (Ctrl+C), all processed data is already saved
2. Simply run the script again with the same `OUTPUT_CSV`
3. It will load existing product IDs and skip them
4. Processing continues from where it left off

Example:
```bash
# First run (interrupted at page 9500)
python3 fetch_detail_alkes.py

# Resume from same position
python3 fetch_detail_alkes.py
# Will skip already-processed products automatically
```

## Example Output

```
============================================================
Detail Alkes Fetcher - Two-Step GraphQL Process
============================================================
Configuration:
  Start Page: 10000
  Per Page: 50
  Output CSV: /path/to/detail_alkes_data.csv
  Refresh Interval: 90s
  Delay: 0.5s
  Max Retries: 5
============================================================

📂 Loading cookies...
✓ Loaded 3 cookies from /path/to/cookies.txt

🔧 Initializing token refresher...

🚀 Initializing fetcher...

📥 Starting backward pagination...

🔄 Refreshing tokens before starting...
✓ Tokens refreshed - using 3 cookies

🔍 Starting backward pagination from page 10000 to page 1...
   Per page: 50
   CSV output: detail_alkes_data.csv
   Token refresh: every 90s

📄 Page 10000: Searching for products...
📭 Page 10000: No products found

📄 Page 9999: Searching for products...
✓ Page 9999: Found 45 products

Page 9999 details: 100%|██████████| 45/45 [00:30<00:00,  1.5product/s, Processed: 45, Dup: 0, Fail: 0]
✓ Page 9999 complete: 45 processed, 0 duplicates, 0 failed

🔄 Refreshing tokens (91s elapsed)...
✓ Tokens refreshed

📄 Page 9998: Searching for products...
✓ Page 9998: Found 50 products

Page 9998 details: 100%|██████████| 50/50 [00:35<00:00,  1.4product/s, Processed: 48, Dup: 2, Fail: 0]
✓ Page 9998 complete: 48 processed, 2 duplicates, 0 failed

...

============================================================
✅ Backward pagination complete!
============================================================
📊 Statistics:
   Pages with data: 2456
   Pages without data: 7544
   Total products found: 125,340
   Total products processed: 124,890
   Total duplicates skipped: 380
   Total failed: 70

✓ CSV file 'detail_alkes_data.csv' contains 124,890 unique products
```

## PostgreSQL Import

The CSV is properly formatted for PostgreSQL import:

```sql
-- Create table matching CSV structure
CREATE TABLE detail_alkes (
    id VARCHAR PRIMARY KEY,
    kategori_level_1 VARCHAR,
    type VARCHAR,
    product_type VARCHAR,
    has_vat VARCHAR,
    curation_enabled VARCHAR,
    ppn_percentage VARCHAR,
    is_active BOOLEAN,
    kbli VARCHAR,
    allowed_ppn_percentage VARCHAR,
    kfa_number VARCHAR,
    response_api JSONB,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- Import from CSV
COPY detail_alkes FROM '/path/to/detail_alkes_data.csv'
WITH (FORMAT csv, HEADER true, DELIMITER ',', QUOTE '"', ESCAPE '"');
```

## Troubleshooting

### Issue: "Could not find or parse cookies.txt"
**Solution**: Ensure `cookies.txt` exists in `/path/to/config/cookies.txt` with valid auth cookies

### Issue: "Expired token" errors
**Solution**: 
- Decrease `REFRESH_INTERVAL_SECONDS` (e.g., to 60)
- Ensure `auth-session.sh` is running to keep tokens fresh

### Issue: Script is too slow
**Solution**: 
- Decrease `DELAY` (e.g., to 0.2) - but watch for rate limiting
- Increase `PER_PAGE` (e.g., to 100) for fewer search queries

### Issue: Many failed products
**Solution**: 
- Increase `MAX_RETRIES` (e.g., to 10)
- Check network connectivity
- Check if API is experiencing issues

### Issue: Want to start from a specific page
**Solution**: 
```bash
# Start from page 5000 instead of 10000
START_PAGE=5000 python3 fetch_detail_alkes.py
```

## Comparison with fetch_master_alkes.py

| Feature | fetch_master_alkes.py | fetch_detail_alkes.py |
|---------|----------------------|----------------------|
| Pagination | Forward (1 → last) | Backward (10000 → 1) |
| Process | Single-step | Two-step |
| Output | Master alkes list | Detailed product info with KFA |
| Primary Field | `external_id` | `kfa_number` (packageKfaCode) |
| Use Case | Get all alkes applications | Get KFA codes for products |

## Notes

- The API reports `lastPage: 10000` but actual data may be less
- Backward pagination ensures we start from the highest available page
- The script will naturally stop when it reaches page 1
- KFA codes may be `null` for some products (handled gracefully)
- Full API response is stored in `response_api` for future reference



