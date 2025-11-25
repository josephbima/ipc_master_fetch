# 📂 Project Reorganization Guide

## Struktur Baru

```
inaproc-kemenkes-scraper/
├── 📁 scripts/              # Python scripts
│   ├── fetch_master_alkes.py
│   ├── fetch_seller_data.py
│   ├── token_refresh.py
│   ├── thomas.py
│   ├── test_connection.py
│   └── deduplicate.py
│
├── 📁 data/
│   ├── 📁 csv/             # CSV data files
│   │   ├── master_alkes_data.csv
│   │   ├── master_alkes_data2.csv
│   │   ├── master_alkes_data2_unique.csv
│   │   └── seller_data.csv
│   │
│   └── 📁 json/            # JSON data files
│       ├── master_alkes_data.json
│       ├── updated_tokens.json
│       └── updated_tokens.json.example
│
├── 📁 config/              # Configuration files
│   ├── .env                # Environment variables (gitignored)
│   ├── config.env.example  # Example config
│   ├── cookies.txt         # Auth cookies (gitignored)
│   └── cookies.txt.example # Example cookies
│
├── 📁 logs/                # Log files (gitignored)
│   ├── auth-session.log
│   ├── auth-session.pid
│   └── postgres.log
│
├── 📁 docs/                # Documentation
│   ├── README.md
│   ├── TOKEN_REFRESH_EXPLAINED.md
│   └── COOKIE_STORAGE_SOLUTION.md
│
├── 📁 sql/                 # SQL files
│   └── migrations.sql
│
├── 📁 pgdata/              # PostgreSQL data directory
│
├── 🔧 auth-session.sh      # Shell scripts (root level)
├── 🔧 setup-postgres.sh
├── 🔧 reorganize.sh
├── 🐍 update_paths.py
├── .gitignore
└── requirements.txt
```

## Langkah Reorganisasi

### 1. Backup Data Penting

```bash
# Backup file konfigurasi
cp .env .env.backup
cp cookies.txt cookies.txt.backup

# Backup data CSV
cp master_alkes_data2.csv master_alkes_data2_backup.csv
cp seller_data.csv seller_data_backup.csv
```

### 2. Jalankan Script Reorganisasi

```bash
# Berikan permission ke script
chmod +x reorganize.sh

# Jalankan reorganisasi
./reorganize.sh
```

### 3. Update Path References

```bash
# Update path di Python scripts
python3 update_paths.py
```

### 4. Update .gitignore

```bash
# Backup gitignore lama
cp .gitignore .gitignore.old

# Gunakan gitignore baru
mv .gitignore.new .gitignore
```

### 5. Test Setup

```bash
# Test connection
cd scripts
python3 test_connection.py

# Test token refresh
python3 token_refresh.py

# Test fetching (hanya 1 page untuk test)
PER_PAGE=5 MAX_PAGES=1 python3 fetch_master_alkes.py
```

## Perubahan Path di Environment Variables

Update file `config/.env` dengan path baru:

```bash
# Old paths
OUTPUT_CSV=master_alkes_data.csv
INPUT_CSV=master_alkes_data2.csv

# New paths
OUTPUT_CSV=../data/csv/master_alkes_data.csv
INPUT_CSV=../data/csv/master_alkes_data2.csv
```

## Running Scripts dari Root Directory

Jika ingin menjalankan dari root directory:

```bash
# Fetch master alkes
python3 scripts/fetch_master_alkes.py

# Fetch seller data
python3 scripts/fetch_seller_data.py

# Test connection
python3 scripts/test_connection.py
```

## Running Scripts dari Scripts Directory

```bash
cd scripts

# Fetch master alkes
python3 fetch_master_alkes.py

# Fetch seller data
python3 fetch_seller_data.py

# Test connection
python3 test_connection.py
```

## Keuntungan Struktur Baru

✅ **Lebih Terorganisir**: File dikelompokkan berdasarkan fungsi  
✅ **Mudah Dicari**: Tahu persis di mana mencari file tertentu  
✅ **Git-Friendly**: Lebih mudah untuk gitignore data sensitif  
✅ **Scalable**: Mudah menambahkan file baru di kategori yang tepat  
✅ **Professional**: Standar struktur project yang umum digunakan  

## Rollback (Jika Diperlukan)

Jika ada masalah, restore dari backup:

```bash
# Restore config
cp .env.backup .env
cp cookies.txt.backup cookies.txt

# Restore data
cp master_alkes_data2_backup.csv master_alkes_data2.csv
cp seller_data_backup.csv seller_data.csv
```

## Notes

- File `pgdata/` tetap di root karena digunakan langsung oleh PostgreSQL
- Shell scripts (`*.sh`) tetap di root untuk kemudahan akses
- File `requirements.txt` dan `.gitignore` tetap di root (standar Python project)

