# Token Refresh System - Complete Explanation

## 🎯 Why Token Refresh is Needed

### The Problem

When scraping large datasets from inaproc:
- **Total pages**: ~1,514 pages (151,362 items ÷ 100 per page)
- **Time required**: ~25+ minutes (1 second delay between pages)
- **Token lifetime**: `gtp.accessToken` expires after ~15 minutes ⏱️

**Without token refresh**: Your scraper will fail after ~15 minutes with authentication errors!

### The Solution

Automatic token refresh every N pages (default: 10 pages):
- ✅ Keeps session alive for the entire scraping duration
- ✅ Prevents authentication failures mid-scrape
- ✅ Automatically updates expired tokens
- ✅ Saves refreshed tokens for session recovery

## 🔄 How Token Refresh Works

### Token Flow Diagram

```
1. Start Scraping
   ↓
2. Load initial cookies from cookies.txt
   ↓
3. Scrape pages 1-10
   ↓
4. [Token Refresh Triggered]
   ├─ Hit auth endpoint with current tokens
   ├─ Get new tokens from Set-Cookie header
   ├─ Save to updated_tokens.json
   └─ Update session cookies
   ↓
5. Scrape pages 11-20
   ↓
6. [Token Refresh Triggered]
   ... repeat until complete
```

### Key Components

#### 1. `cookies.txt` - Initial Cookie Storage
```
_ga=GA1.1.204856545...; gtp.accessToken=eyJhbGc...; __Secure.ss-tkn-internal=eyJhbGc...
```
- **Purpose**: Store initial full cookie string from browser
- **Created by**: You (manually paste from browser)
- **Used for**: Initial authentication and first token refresh

#### 2. `updated_tokens.json` - Refreshed Token Storage
```json
{
  "gtp.accessToken": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCIsImtpZCI6IkVIc0s0SkZzSUtjNzVvMWRyUGxCSCJ9...",
  "gtp.userInfo": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "__Secure.ss-tkn-internal": "eyJhbGciOiJkaXIiLCJlbmMiOiJBMjU2R0NNIn0..."
}
```
- **Purpose**: Store refreshed authentication tokens
- **Created by**: Token refresh system (automatic)
- **Updated**: Every time tokens are refreshed
- **Used for**: Resume scraping if script restarts

#### 3. `token_refresh.py` - Token Refresh Utility

**Main Functions:**

```python
class TokenRefresher:
    # Load tokens from updated_tokens.json
    def load_tokens_from_json() -> (success, access_token, user_info, secure_ss)
    
    # Extract new tokens from Set-Cookie header
    def extract_cookies_from_header(set_cookie_header) -> (success, token_dict)
    
    # Save tokens to updated_tokens.json
    def save_tokens_to_json(token_dict) -> success
    
    # Refresh using saved tokens
    def refresh_tokens_from_file() -> (success, token_dict, output_data)
    
    # Refresh using cookies.txt
    def refresh_tokens_from_cookies() -> (success, token_dict, output_data)
    
    # Get valid tokens (smart refresh)
    def get_valid_tokens() -> (success, token_dict)
```

## 📋 Token Refresh in Action

### During Scraping

```
Page 1/1514: Fetched 100 items
Page 2/1514: Fetched 100 items
...
Page 10/1514: Fetched 100 items

🔄 Refreshing tokens (page 11/1514)...
============================================================
🔄 Refreshing Tokens from Saved Tokens
============================================================
✓ Loaded tokens from ./updated_tokens.json
📤 Sending request to https://kendali.inaproc.id/api/auth/session...
✓ Auth request successful (HTTP 200)
✓ Extracted cookies from Set-Cookie header
✓ Saved tokens to ./updated_tokens.json
============================================================
✅ Token refresh successful!
============================================================
✓ Tokens refreshed and session updated

Page 11/1514: Fetched 100 items
...
```

### Configuration

In `.env` or `config.env.example`:

```bash
# Enable automatic token refresh
REFRESH_TOKENS=true

# Refresh tokens every 10 pages
REFRESH_INTERVAL=10
```

Or via environment variables:

```bash
REFRESH_TOKENS=true REFRESH_INTERVAL=10 python fetch_master_alkes.py
```

## 🚀 Usage Examples

### Example 1: Fresh Start (No Saved Tokens)

```bash
# 1. Create cookies.txt with your cookies
cp cookies.txt.example cookies.txt
# Edit and paste your cookie string

# 2. Run scraper - tokens will auto-refresh
python fetch_master_alkes.py

# What happens:
# - Loads cookies from cookies.txt
# - Scrapes first 10 pages
# - Refreshes tokens → creates updated_tokens.json
# - Continues scraping with fresh tokens
```

### Example 2: Resume Scraping (Has Saved Tokens)

```bash
# updated_tokens.json already exists from previous run
python fetch_master_alkes.py

# What happens:
# - Tries to load tokens from updated_tokens.json
# - If valid, uses those tokens
# - Refreshes as needed during scraping
# - Continues seamlessly
```

### Example 3: Manual Token Refresh

```bash
# Test token refresh independently
python token_refresh.py

# Output:
# ============================================================
# Token Refresh Utility
# ============================================================
#
# ✓ Loading cookies from ./cookies.txt
# 🔄 Refreshing Tokens from Cookies
# ...
# ✅ Success! Tokens refreshed and saved.
```

### Example 4: Disable Token Refresh

```bash
# For testing or short runs
REFRESH_TOKENS=false python fetch_master_alkes.py
```

## 📊 Token Refresh Comparison

### Without Token Refresh ❌

```
Start: 00:00 ✓
15:00 - Token expires ❌
15:01 - HTTP 401 Unauthorized
Script fails!
```

**Result**: Only scraped ~900 pages before failure

### With Token Refresh ✅

```
Start: 00:00 ✓
00:10 - Refresh at page 10 ✓
00:20 - Refresh at page 20 ✓
00:30 - Refresh at page 30 ✓
...
25:14 - Complete! All 1,514 pages ✓
```

**Result**: Successfully scraped all 151,362 items!

## 🔐 Security Notes

### Files to Keep Secret

Add to `.gitignore`:

```gitignore
# Sensitive authentication files
cookies.txt
updated_tokens.json
.env
```

### What Each File Contains

| File | Sensitivity | Contains |
|------|-------------|----------|
| `cookies.txt` | 🔴 HIGH | Full browser cookies including all tokens |
| `updated_tokens.json` | 🔴 HIGH | Three critical auth tokens |
| `.env` | 🟡 MEDIUM | Configuration (may contain cookies) |
| `cookies.txt.example` | 🟢 SAFE | Template only, no real data |
| `updated_tokens.json.example` | 🟢 SAFE | Template only, no real data |

## 🎓 Advanced: Token Lifecycle

### Token Types

1. **`gtp.accessToken`** (JWT)
   - Expires: ~15 minutes
   - Contains: User ID, institution, role, permissions
   - Used for: API authorization

2. **`gtp.userInfo`** (JWT)
   - Expires: ~24 hours
   - Contains: User profile, persona info
   - Used for: User context

3. **`__Secure.ss-tkn-internal`** (Encrypted)
   - Expires: Session-based
   - Contains: Encrypted session data
   - Used for: Session management

### Refresh Strategy

```python
# Smart refresh logic
def get_valid_tokens():
    # Try saved tokens first (faster)
    if updated_tokens.json exists:
        tokens = load_from_json()
        refresh_result = refresh_with_tokens(tokens)
        if success:
            return tokens
    
    # Fallback to full cookies (slower but more reliable)
    cookies = load_from_cookies_txt()
    refresh_result = refresh_with_cookies(cookies)
    return new_tokens
```

## 🎯 Best Practices

1. **Always enable token refresh** for scrapes > 15 minutes
2. **Set refresh interval** to 10 pages (good balance)
3. **Keep cookies.txt up to date** - refresh from browser weekly
4. **Don't commit sensitive files** - use .gitignore
5. **Monitor token refresh logs** - watch for failures
6. **Test token refresh** before large scrapes: `python token_refresh.py`

## 🐛 Troubleshooting

### Token Refresh Fails

```
❌ Failed to extract tokens from response
```

**Solution**: Your cookies may be expired. Get fresh cookies:
1. Log in to https://kendali.inaproc.id
2. Copy new cookies from browser
3. Update `cookies.txt`
4. Run `python token_refresh.py` to test

### No updated_tokens.json Created

```
⚠️  Token file not found: ./updated_tokens.json
```

**This is normal on first run!** The file is created automatically after the first successful token refresh.

### Script Continues After Token Refresh Fails

```
⚠️  Token refresh failed, continuing with existing tokens...
```

**Behavior**: Script continues with current tokens but may fail soon.

**Solution**: 
- If scrape completes: OK, tokens were still valid
- If scrape fails: Update cookies.txt and restart

## 📚 Summary

The token refresh system is modeled after the working Python code's approach:
- ✅ Stores initial cookies in a simple text file
- ✅ Refreshes tokens periodically during scraping
- ✅ Saves refreshed tokens to JSON for reuse
- ✅ Prevents authentication expiration
- ✅ Enables long-running scrapes (25+ minutes)
- ✅ Provides session recovery if script restarts

**Key Innovation**: Automatic refresh every N pages keeps your session alive throughout the entire scraping process, just like the working code!

