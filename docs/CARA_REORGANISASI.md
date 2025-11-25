# 🗂️ Cara Reorganisasi Project

## ⚡ Cara Cepat (Recommended)

Jalankan satu command ini:

```bash
./quick_reorganize.sh
```

Script ini akan otomatis:
- ✅ Membuat backup file penting
- ✅ Membuat struktur folder baru
- ✅ Memindahkan semua file ke tempat yang sesuai
- ✅ Update path di Python scripts
- ✅ Update .gitignore

**Selesai!** 🎉

## 🔍 Verifikasi

Setelah reorganisasi, cek apakah semuanya OK:

```bash
./verify_setup.sh
```

## 📁 Struktur Sebelum vs Sesudah

### ❌ Sebelum (Berantakan)
```
root/
├── fetch_master_alkes.py
├── fetch_seller_data.py
├── token_refresh.py
├── thomas.py
├── test_connection.py
├── deduplicate.py
├── master_alkes_data.csv
├── master_alkes_data2.csv
├── seller_data.csv
├── .env
├── cookies.txt
├── auth-session.log
├── postgres.log
├── README.md
├── migrations.sql
└── ... (40+ files campur aduk!)
```

### ✅ Sesudah (Rapi)
```
root/
├── 📁 scripts/              # Semua Python scripts
├── 📁 data/
│   ├── csv/                # CSV files
│   └── json/               # JSON files
├── 📁 config/              # Config & auth files
├── 📁 logs/                # Log files
├── 📁 docs/                # Dokumentasi
├── 📁 sql/                 # SQL migrations
├── 📁 pgdata/              # PostgreSQL data
├── 🔧 auth-session.sh
├── 🔧 setup-postgres.sh
└── 📄 requirements.txt
```

## 🎯 Kenapa Harus Reorganisasi?

1. **Mudah dicari** - Tahu persis dimana file berada
2. **Lebih professional** - Standar industry
3. **Git-friendly** - Mudah manage gitignore per kategori
4. **Scalable** - Mudah tambah file baru
5. **Clean** - Tidak ada campur aduk 40+ files di root

## 🚦 Step-by-Step Manual (Opsional)

Jika ingin manual:

### 1. Backup
```bash
mkdir backup
cp .env backup/
cp cookies.txt backup/
cp *.csv backup/
```

### 2. Run Reorganize
```bash
./reorganize.sh
```

### 3. Update Paths
```bash
python3 update_paths.py
```

### 4. Update Gitignore
```bash
mv .gitignore.new .gitignore
```

### 5. Test
```bash
cd scripts
python3 test_connection.py
```

## ⚙️ Setelah Reorganisasi

### Running Scripts

**Dari scripts directory:**
```bash
cd scripts
python3 fetch_master_alkes.py
python3 fetch_seller_data.py
```

**Dari root directory:**
```bash
python3 scripts/fetch_master_alkes.py
python3 scripts/fetch_seller_data.py
```

### Path Configuration

Update di `config/.env`:
```bash
# Data files
OUTPUT_CSV=../data/csv/master_alkes_data.csv
INPUT_CSV=../data/csv/master_alkes_data2.csv

# Config files
COOKIES_FILE=../config/cookies.txt
```

## 🔙 Rollback (Kalau Ada Masalah)

Jika ada masalah, restore dari backup:

```bash
# Find backup directory (backup_YYYYMMDD_HHMMSS)
ls -d backup_*

# Restore files
cp backup_YYYYMMDD_HHMMSS/.env .
cp backup_YYYYMMDD_HHMMSS/cookies.txt .
cp backup_YYYYMMDD_HHMMSS/*.csv .
```

## 📝 Checklist

- [ ] Jalankan `./quick_reorganize.sh`
- [ ] Backup dibuat otomatis
- [ ] Semua file dipindahkan
- [ ] Path di-update otomatis
- [ ] Jalankan `./verify_setup.sh`
- [ ] Test connection berhasil
- [ ] Fetching script berjalan normal

## ❓ FAQ

**Q: Apakah data saya aman?**  
A: Ya! Script otomatis membuat backup sebelum memindahkan file.

**Q: Apakah script saya masih jalan?**  
A: Ya! Path di-update otomatis agar script tetap jalan.

**Q: Bagaimana kalau ada error?**  
A: Restore dari folder backup yang otomatis dibuat.

**Q: Apakah perlu update code?**  
A: Tidak! Script update_paths.py sudah otomatis update semua path.

**Q: Files mana yang pindah kemana?**  
A: Lihat output dari `./quick_reorganize.sh`, akan dijelaskan detail.

## 🎉 Selesai!

Setelah reorganisasi, project Anda akan jauh lebih rapi dan professional!

**Next Steps:**
1. ✅ Reorganisasi selesai
2. 🧪 Test scripts
3. 🚀 Continue development dengan struktur yang rapi!

---

**Pro Tip**: Commit struktur baru ke Git untuk tim Anda juga mendapat manfaat! 🎯

