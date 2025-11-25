#!/bin/bash
# Quick reorganization with safety checks and automatic path updates

set -e  # Exit on error

echo "╔════════════════════════════════════════════════════════════╗"
echo "║     Project Structure Reorganization Script               ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Check if already reorganized
if [ -d "scripts" ] && [ -d "data" ] && [ -d "config" ]; then
    echo "⚠️  Project already appears to be reorganized!"
    echo ""
    read -p "Do you want to continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "❌ Aborted."
        exit 1
    fi
fi

echo "📦 Step 1: Creating backup..."
BACKUP_DIR="backup_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"

# Backup important files
[ -f ".env" ] && cp .env "$BACKUP_DIR/"
[ -f "cookies.txt" ] && cp cookies.txt "$BACKUP_DIR/"
[ -f "master_alkes_data2.csv" ] && cp master_alkes_data2.csv "$BACKUP_DIR/"
[ -f "seller_data.csv" ] && cp seller_data.csv "$BACKUP_DIR/"

echo "✓ Backup created at: $BACKUP_DIR"
echo ""

echo "🗂️  Step 2: Creating directory structure..."
mkdir -p scripts
mkdir -p data/csv
mkdir -p data/json
mkdir -p config
mkdir -p logs
mkdir -p docs
mkdir -p sql

echo "✓ Directories created"
echo ""

echo "📜 Step 3: Moving files..."

# Move Python scripts
for file in fetch_master_alkes.py fetch_seller_data.py token_refresh.py thomas.py test_connection.py deduplicate.py; do
    [ -f "$file" ] && mv "$file" scripts/ && echo "  ✓ $file → scripts/"
done

# Move CSV files
for file in *.csv; do
    [ -f "$file" ] && mv "$file" data/csv/ && echo "  ✓ $file → data/csv/"
done

# Move JSON files
for file in *.json; do
    [ -f "$file" ] && mv "$file" data/json/ && echo "  ✓ $file → data/json/"
done

# Move config files
[ -f ".env" ] && mv .env config/ && echo "  ✓ .env → config/"
[ -f "config.env.example" ] && mv config.env.example config/ && echo "  ✓ config.env.example → config/"
[ -f "cookies.txt" ] && mv cookies.txt config/ && echo "  ✓ cookies.txt → config/"
[ -f "cookies.txt.example" ] && mv cookies.txt.example config/ && echo "  ✓ cookies.txt.example → config/"

# Move logs
for file in *.log *.pid; do
    [ -f "$file" ] && mv "$file" logs/ && echo "  ✓ $file → logs/"
done

# Move documentation
for file in README.md TOKEN_REFRESH_EXPLAINED.md COOKIE_STORAGE_SOLUTION.md; do
    [ -f "$file" ] && mv "$file" docs/ && echo "  ✓ $file → docs/"
done

# Move SQL files
[ -f "migrations.sql" ] && mv migrations.sql sql/ && echo "  ✓ migrations.sql → sql/"

echo ""
echo "🔧 Step 4: Updating file paths in scripts..."

# Create a simple path updater inline
cat > /tmp/update_paths_quick.py << 'EOF'
import sys
import re
from pathlib import Path

def update_paths(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original = content
    
    # Update relative paths
    content = re.sub(r"['\"]\.\/cookies\.txt['\"]", "'../config/cookies.txt'", content)
    content = re.sub(r"Path\(['\"]\.?\/?\.['\"]?\)\s*\/\s*['\"]\.env['\"]", "Path('..') / 'config' / '.env'", content)
    content = re.sub(r"['\"]cookies\.txt['\"]", "'../config/cookies.txt'", content)
    content = re.sub(r"['\"]\.env['\"]", "'../config/.env'", content)
    content = re.sub(r"['\"]updated_tokens\.json['\"]", "'../data/json/updated_tokens.json'", content)
    content = re.sub(r"['\"]master_alkes_data.*?\.csv['\"]", lambda m: f"'../data/csv/{m.group(0)[1:-1]}'", content)
    content = re.sub(r"['\"]seller_data\.csv['\"]", "'../data/csv/seller_data.csv'", content)
    
    if content != original:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    return False

for py_file in Path('scripts').glob('*.py'):
    if update_paths(py_file):
        print(f"  ✓ Updated {py_file.name}")
EOF

python3 /tmp/update_paths_quick.py
rm /tmp/update_paths_quick.py

echo ""
echo "📝 Step 5: Updating .gitignore..."

if [ -f ".gitignore.new" ]; then
    [ -f ".gitignore" ] && cp .gitignore .gitignore.old
    mv .gitignore.new .gitignore
    echo "✓ .gitignore updated"
else
    echo "⚠️  .gitignore.new not found, skipping"
fi

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                    ✅ REORGANIZATION COMPLETE!              ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "📁 New Structure:"
echo "   scripts/      → Python scripts"
echo "   data/csv/     → CSV data files"
echo "   data/json/    → JSON data files"
echo "   config/       → Configuration files"
echo "   logs/         → Log files"
echo "   docs/         → Documentation"
echo "   sql/          → SQL files"
echo ""
echo "💾 Backup saved at: $BACKUP_DIR"
echo ""
echo "🧪 Next steps:"
echo "   1. Test connection:"
echo "      cd scripts && python3 test_connection.py"
echo ""
echo "   2. Run scripts from scripts directory:"
echo "      cd scripts"
echo "      python3 fetch_master_alkes.py"
echo "      python3 fetch_seller_data.py"
echo ""
echo "   3. Or run from root:"
echo "      python3 scripts/fetch_master_alkes.py"
echo ""
echo "📖 See REORGANIZATION_GUIDE.md for detailed information"
echo ""

