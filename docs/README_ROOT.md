# Inaproc Kemenkes Scraper

> Web scraper untuk mengambil data master alkes dan seller dari API Inaproc Kemenkes

## 🚀 Quick Start

### 1. Reorganisasi Struktur Project (Recommended)

```bash
# Jalankan reorganisasi otomatis
chmod +x quick_reorganize.sh
./quick_reorganize.sh

# Verifikasi setup
chmod +x verify_setup.sh
./verify_setup.sh
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Setup Configuration

```bash
# Copy template konfigurasi
cp config/config.env.example config/.env
cp config/cookies.txt.example config/cookies.txt

# Edit file konfigurasi
nano config/.env
nano config/cookies.txt
```

### 4. Setup Database

```bash
./setup-postgres.sh start
```

### 5. Test Connection

```bash
cd scripts
python3 test_connection.py
```

### 6. Start Scraping

```bash
# Fetch master alkes data
python3 fetch_master_alkes.py

# Fetch seller data
python3 fetch_seller_data.py
```

## 📁 Struktur Project

```
inaproc-kemenkes-scraper/
├── scripts/              # Python scripts
├── data/
│   ├── csv/             # CSV data files
│   └── json/            # JSON data files
├── config/              # Configuration files
├── logs/                # Log files
├── docs/                # Documentation
├── sql/                 # SQL migration files
└── pgdata/              # PostgreSQL data
```

## 📚 Documentation

- [Full Documentation](docs/README.md)
- [Reorganization Guide](REORGANIZATION_GUIDE.md)
- [Token Refresh Explained](docs/TOKEN_REFRESH_EXPLAINED.md)
- [Cookie Storage Solution](docs/COOKIE_STORAGE_SOLUTION.md)

## 🛠️ Scripts

### Main Scripts
- `scripts/fetch_master_alkes.py` - Fetch master alkes data
- `scripts/fetch_seller_data.py` - Fetch seller data
- `scripts/token_refresh.py` - Refresh authentication tokens
- `scripts/test_connection.py` - Test API connection

### Utility Scripts
- `quick_reorganize.sh` - Auto reorganize project structure
- `verify_setup.sh` - Verify project setup
- `auth-session.sh` - Manage auth session
- `setup-postgres.sh` - Manage PostgreSQL database

## 🔧 Common Commands

```bash
# Start database
./setup-postgres.sh start

# Start auth session
./auth-session.sh start

# Check auth session status
./auth-session.sh status

# Fetch data (from scripts directory)
cd scripts
python3 fetch_master_alkes.py
python3 fetch_seller_data.py

# Or from root directory
python3 scripts/fetch_master_alkes.py
python3 scripts/fetch_seller_data.py
```

## 🆘 Troubleshooting

### Project not reorganized yet?
```bash
./quick_reorganize.sh
```

### Missing dependencies?
```bash
pip install -r requirements.txt
```

### Database not running?
```bash
./setup-postgres.sh start
```

### Auth session expired?
```bash
./auth-session.sh restart
```

### Configuration issues?
```bash
./verify_setup.sh
```

## 📝 Environment Variables

Key environment variables (in `config/.env`):

```bash
# API Configuration
API_URL=https://kendali.inaproc.id/graphql
INSTITUTION_ID=01JBJWJ3KV07B6TACDWVBG6PMR

# Scraping Configuration
PER_PAGE=100
MAX_PAGES=all
DELAY=1.0

# Output Configuration
OUTPUT_CSV=../data/csv/master_alkes_data.csv
INPUT_CSV=../data/csv/master_alkes_data2.csv

# Token Refresh
REFRESH_TOKENS=true
REFRESH_INTERVAL_SECONDS=90
```

## 🔐 Security Notes

File yang **tidak boleh** di-commit ke Git:
- `config/.env` - Contains sensitive configuration
- `config/cookies.txt` - Contains auth cookies
- `data/json/updated_tokens.json` - Contains auth tokens
- `logs/*.log` - Contains log data

File ini sudah di-list di `.gitignore`.

## 📊 Data Flow

```
1. Auth Session (auth-session.sh)
   ↓
2. Token Refresh (token_refresh.py)
   ↓
3. Fetch Master Alkes (fetch_master_alkes.py)
   ↓
4. Save to CSV (data/csv/master_alkes_data.csv)
   ↓
5. Extract Seller IDs
   ↓
6. Fetch Seller Data (fetch_seller_data.py)
   ↓
7. Save to CSV (data/csv/seller_data.csv)
   ↓
8. Import to PostgreSQL
```

## 🤝 Contributing

Untuk berkontribusi:
1. Fork repository
2. Buat branch baru
3. Commit changes
4. Push ke branch
5. Buat Pull Request

## 📄 License

[Your License Here]

## 📧 Contact

[Your Contact Info Here]

---

**Note**: Jika project belum direorganisasi, jalankan `./quick_reorganize.sh` terlebih dahulu untuk struktur yang lebih rapi.

