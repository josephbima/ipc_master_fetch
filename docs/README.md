# Inaproc Kemenkes Scraper

Scraper for fetching master alkes data from Inaproc (Kendali) API.

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set up your cookies (CHOOSE ONE METHOD):

# Method A: cookies.txt file (RECOMMENDED - handles long cookie strings)
cp cookies.txt.example cookies.txt
# Edit cookies.txt and paste your FULL cookie string (one line, no quotes)

# Method B: Environment variable (for shorter cookies)
cp config.env.example .env
# Edit .env and set COOKIES value

# 3. Test connection first
python test_connection.py

# 4. Start database
./setup-postgres.sh start

# 5. Start auth service (keeps session alive)
./auth-session.sh start

# 6. Fetch data (configuration loaded from .env)
python fetch_master_alkes.py

# Or use environment variables directly
COOKIES='your_cookies' python fetch_master_alkes.py
```

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Setup PostgreSQL Database

```bash
./setup-postgres.sh start
```

This will:
- Initialize a PostgreSQL database
- Start the server on port 5433
- Create the database
- Run migrations

### 3. Get Authentication Cookies

**IMPORTANT:** You need to copy the **entire Cookie header** as a single string.

#### Step-by-Step Instructions:

1. Open https://kendali.inaproc.id in your browser
2. Log in to your account
3. Open Developer Tools (F12)
4. Go to the **Network** tab
5. Reload the page or click on any request
6. Look at the **Request Headers** section
7. Find the **Cookie** header
8. Copy the **entire value** (it will be a very long string)

#### Example Cookie Format:

The cookies should be ONE long string with all cookies separated by `; ` (semicolon + space):

```
_ga=GA1.1.1548974453.1747722192; _ga_JBLCFGT5L0=GS2.1.s1757562012; gtp.accessToken=eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCIsImtpZCI6IkVIc0s0SkZzSUtjNzVvMWRyUGxCSCJ9...; __Secure.ss-tkn-internal=eyJhbGciOiJkaXIiLCJlbmMiOiJBMjU2R0NNIn0...
```

**Note:** The actual cookie string will be much longer (typically 3000-5000+ characters)

### 4. Set Environment Variables

#### Option A: Using .env file (Recommended)

```bash
# Copy the example configuration
cp config.env.example .env

# Edit .env file and set your values
nano .env  # or use your preferred editor
```

The `.env` file supports these variables:
- `COOKIES` - Your authentication cookies
- `INSTITUTION_ID` - Institution ID (default: Kementerian Kesehatan)
- `PER_PAGE` - Items per page
- `MAX_PAGES` - Maximum pages to fetch
- `LOG_TOKENS` - Set to `true` to log full tokens (⚠️ sensitive)
- And more (see `config.env.example`)

#### Option B: Direct Environment Variables

```bash
export COOKIES='your_cookie_string_here'
export INSTITUTION_ID='01JBJWJ3KV07B6TACDWVBG6PMR'
```

**Note:** If `COOKIES` is not provided, the script will proceed assuming the auth-session service is running and managing your session. If authentication fails, set the `COOKIES` variable explicitly.

## Usage

### Test Connection First

Before running the full scraper, test your connection and cookies:

```bash
# Test with .env file
python test_connection.py

# Or test with direct cookies
COOKIES='your_full_cookie_string' python test_connection.py
```

The test script will:
- ✅ Verify your cookies are valid
- ✅ Check connection to the API
- ✅ Show institution information
- ✅ Display total number of products available
- ✅ Show a sample product item

**Example output:**
```
======================================================================
🧪 Testing Connection to inaproc API
======================================================================
URL: https://kendali.inaproc.id/graphql
Cookie length: 4523 characters
Cookie preview: _ga=GA1.1.1548974453.1747722192; _ga_JBLCFGT5L...
Institution ID: 01JBJWJ3KV07B6TACDWVBG6PMR
======================================================================

📤 Sending request...
📥 Response Status: 200

✅ Connection successful!

📋 Institution: KANTOR PUSAT SEKRETARIAT JENDERAL
📋 Kode Satker: 465921

📊 Total products: 151,362
📊 Per page: 1
📊 Current page: 1
📊 Last page: 151,362

📦 Sample item:
  - Application Number: 33193768
  - Brand Name: CT scan 80 slice (CANON, TSX-307B)
  - Brand Owner: MURTI INDAH SENTOSA
  - Status: PENDING
  - Type: ['DISTRIBUTOR']

✅ All checks passed! Your setup is correct.
   You can now run: python fetch_master_alkes.py
```

### Authentication Session Keep-Alive

Keep your session alive by hitting the auth endpoint every minute:

```bash
# Test connection first
COOKIES='your_cookies' ./auth-session.sh test

# Start background service
COOKIES='your_cookies' ./auth-session.sh start

# Check status
./auth-session.sh status

# Monitor logs
./auth-session.sh tail

# Stop service
./auth-session.sh stop
```

### Fetch Master Alkes Data

#### Basic Usage (5 items, default)

```bash
# If auth-session.sh is running (cookies managed automatically)
python fetch_master_alkes.py

# Or with explicit cookies
COOKIES='your_cookies' python fetch_master_alkes.py
```

#### Fetch with Custom Parameters

```bash
# Fetch 100 items per page, max 10 pages (with auth-session running)
PER_PAGE=100 MAX_PAGES=10 python fetch_master_alkes.py

# Fetch 100 items per page, max 10 pages (with explicit cookies)
PER_PAGE=100 MAX_PAGES=10 COOKIES='your_cookies' python fetch_master_alkes.py

# Fetch all data (warning: 151,362+ items)
PER_PAGE=100 python fetch_master_alkes.py

# Custom output file
OUTPUT_FILE=data.json python fetch_master_alkes.py

# Add delay between requests (2 seconds)
DELAY=2.0 python fetch_master_alkes.py
```

### Fetch Seller/Penyedia Data

After fetching master alkes data, you can fetch detailed seller information:

#### Basic Usage

```bash
# Fetch seller data from master CSV (default: master_alkes_data2.csv)
python fetch_seller_data.py

# Or with custom input/output CSV
INPUT_CSV=master_alkes_data.csv OUTPUT_CSV=seller_data.csv python fetch_seller_data.py
```

#### Features

- **Automatic duplicate detection**: Skips sellers already in the output CSV
- **Resume support**: Can safely restart - only fetches new sellers
- **Token refresh**: Automatically refreshes tokens every 90 seconds
- **Retry logic**: Handles transient errors with exponential backoff
- **Progress bar**: Visual progress indicator
- **CSV output**: PostgreSQL-ready format

#### Example Workflow

```bash
# 1. First, fetch master alkes data with CSV output
python fetch_master_alkes.py

# 2. Then fetch seller details for all unique seller_ids
python fetch_seller_data.py

# 3. Import both CSVs to PostgreSQL
# (see Database Operations section)
```

### Environment Variables

#### fetch_master_alkes.py

| Variable | Description | Default |
|----------|-------------|---------|
| `COOKIES` | Authentication cookies (optional if auth-session.sh is running) | Empty |
| `INSTITUTION_ID` | Institution ID | 01JBJWJ3KV07B6TACDWVBG6PMR |
| `API_URL` | GraphQL API endpoint | https://kendali.inaproc.id/graphql |
| `PER_PAGE` | Items per page | 5 |
| `MAX_PAGES` | Maximum pages to fetch | All |
| `OUTPUT_FILE` | Output JSON filename | master_alkes_data.json |
| `DELAY` | Delay between requests (seconds) | 1.0 |
| `DEBUG` | Enable debug mode (true/false) | false |
| `LOG_TOKENS` | Log full tokens - ⚠️ SENSITIVE (true/false) | false |

#### fetch_seller_data.py

| Variable | Description | Default |
|----------|-------------|---------|
| `INPUT_CSV` | Input CSV with seller_ids | master_alkes_data2.csv |
| `OUTPUT_CSV` | Output CSV filename | seller_data.csv |
| `DELAY` | Delay between requests (seconds) | 0.1 |
| `MAX_RETRIES` | Maximum retry attempts | 5 |
| `REFRESH_TOKENS` | Enable token refresh (true/false) | true |
| `REFRESH_INTERVAL_SECONDS` | Token refresh interval | 90 |
| `LOG_TOKENS` | Log full tokens - ⚠️ SENSITIVE (true/false) | false |

#### auth-session.sh

| Variable | Description | Default |
|----------|-------------|---------|
| `COOKIES` | Authentication cookies (required) | - |
| `AUTH_URL` | Auth endpoint URL | https://kendali.inaproc.id/api/auth/session |
| `INTERVAL` | Request interval (seconds) | 60 |
| `LOG_FILE` | Log file path | ./auth-session.log |

## Data Schema

### Master Alkes Application

The fetched data is mapped to the following schema:

| Database Field | API Field | Type | Description |
|---------------|-----------|------|-------------|
| `nomor_kfa` | `applicationNumber` | TEXT | Application number (Primary Key) |
| `status` | `status` | TEXT | Application status |
| `updated_at` | `updatedAt` | TIMESTAMPTZ | Last update timestamp |
| `reason` | `reason` | TEXT | Reason (if any) |
| `external_id` | `id` | UUID | External UUID |
| `tipe_penyedia` | `type[0]` | TEXT | Provider type |
| `nama_produk` | `brandName` | TEXT | Product name |
| `nama_perusahaan` | `brandOwner` | TEXT | Company name |
| `brand_status` | `brandStatus` | TEXT | Brand status |
| `approval_by_user_id` | `approvalByUserID` | UUID | Approver user ID |
| `approval_by_persona_id` | `approvalByPersonaID` | UUID | Approver persona ID |
| `approval_at` | `approvalAt` | TIMESTAMPTZ | Approval timestamp |
| `seller_id` | `sellerId` | TEXT | Seller ID |
| `response_api` | (full response) | JSONB | Raw API response |

## Database Operations

### Connect to Database

```bash
psql -h localhost -p 5433 -U postgres -d inaproc_db
```

### Run Migrations

```bash
./setup-postgres.sh migrate
```

### Stop Database

```bash
./setup-postgres.sh stop
```

### Clean Database (Delete All Data)

```bash
./setup-postgres.sh clean
```

## Example Workflow

### Option 1: With Auth Keep-Alive Service (Recommended)

1. **Start auth keep-alive service:**
   ```bash
   COOKIES='your_cookies' ./auth-session.sh start
   ```

2. **Fetch data (test with 5 items first):**
   ```bash
   PER_PAGE=5 MAX_PAGES=1 python fetch_master_alkes.py
   ```

3. **Check the output:**
   ```bash
   cat master_alkes_data.json | jq '.[0]'
   ```

4. **Fetch more data:**
   ```bash
   PER_PAGE=100 MAX_PAGES=10 python fetch_master_alkes.py
   ```

5. **Monitor auth service:**
   ```bash
   ./auth-session.sh tail
   ```

### Option 2: Direct with Cookies (Quick Test)

1. **Fetch data directly:**
   ```bash
   COOKIES='your_cookies' PER_PAGE=5 MAX_PAGES=1 python fetch_master_alkes.py
   ```

2. **Check the output:**
   ```bash
   cat master_alkes_data.json | jq '.[0]'
   ```

## Debugging

### Enable Token Logging

⚠️ **WARNING:** This will expose sensitive authentication data in logs!

```bash
# Using .env file
echo "LOG_TOKENS=true" >> .env
python fetch_master_alkes.py

# Or using environment variable
LOG_TOKENS=true python fetch_master_alkes.py
```

When `LOG_TOKENS=true`, the script will:
- Display full cookie values in configuration output
- Show complete cookie headers in request logs
- Help debug authentication issues

**Default behavior (LOG_TOKENS=false):**
- Cookies are masked: `session_id=ab...xyz789`
- Only shows first and last 15 characters
- Safer for sharing logs

### View Configuration

The script now displays detailed configuration on startup:

```
============================================================
Master Alkes Data Fetcher
============================================================

📋 Run Configuration
------------------------------------------------------------
Per page: 100
Max pages: 10
Output file: master_alkes_data.json
Delay between requests: 1.0s
Debug mode: False
Log tokens: No (masked)
------------------------------------------------------------

🔧 Configuration
============================================================
API URL: https://kendali.inaproc.id/graphql
Institution ID: 01JBJWJ3KV07B6TACDWVBG6PMR
Cookies (masked): session_id=abc...xyz789
============================================================
```

## Troubleshooting

### Authentication Issues

If you get authentication errors:
1. Enable token logging to see full cookies: `LOG_TOKENS=true python fetch_master_alkes.py`
2. Check if your cookies are still valid
3. Refresh cookies from browser
4. Ensure auth-session.sh is running to keep session alive
5. Verify INSTITUTION_ID is correct

### Rate Limiting

If you experience rate limiting:
1. Increase the `DELAY` parameter
2. Reduce `PER_PAGE` size
3. Use `MAX_PAGES` to fetch in batches

### Database Connection Issues

```bash
# Check database status
./setup-postgres.sh status

# Restart database
./setup-postgres.sh restart

# View database logs
tail -f postgres.log
```

## Token Refresh System

### How It Works

The scraper includes automatic token refresh to prevent authentication expiration during long scraping sessions:

1. **Initial tokens**: Loaded from `cookies.txt` file
2. **Auto-refresh**: Tokens are automatically refreshed every N pages (default: 10)
3. **Token storage**: Refreshed tokens are saved to `updated_tokens.json`
4. **Session continuity**: If script restarts, it can resume using saved tokens

### Manual Token Refresh

Test the token refresh system:

```bash
# Run the token refresh utility
python token_refresh.py
```

This will:
- Load cookies from `cookies.txt`
- Request new tokens from the auth endpoint
- Save refreshed tokens to `updated_tokens.json`
- Display the results

### Token Files

| File | Purpose | Auto-Generated |
|------|---------|----------------|
| `cookies.txt` | Initial full cookie string from browser | No - You create this |
| `updated_tokens.json` | Refreshed tokens (auto-updated) | Yes |
| `updated_tokens.json.example` | Example token file format | No |

**Note**: The `updated_tokens.json` file is automatically created and updated during scraping. You don't need to create it manually.

## Files

- `test_connection.py` - Simple connection test script (run this first!)
- `fetch_master_alkes.py` - Master alkes data fetcher with token refresh
- `fetch_seller_data.py` - Seller/penyedia data fetcher (fetches from seller endpoint)
- `token_refresh.py` - Token refresh utility (can run standalone)
- `auth-session.sh` - Authentication keep-alive service
- `setup-postgres.sh` - Database setup and management
- `migrations.sql` - Database schema
- `requirements.txt` - Python dependencies
- `config.env.example` - Environment variables template
- `cookies.txt.example` - Cookie file template
- `updated_tokens.json.example` - Token file example

## Notes

- Total items in database: ~151,362
- Recommended `PER_PAGE`: 100
- Recommended `DELAY`: 1.0 seconds
- Keep auth-session.sh running during long fetches

