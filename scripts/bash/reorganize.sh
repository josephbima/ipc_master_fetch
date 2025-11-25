#!/bin/bash
# Script to reorganize project structure

echo "🗂️  Reorganizing project structure..."

# Create directory structure
mkdir -p scripts
mkdir -p data/csv
mkdir -p data/json
mkdir -p config
mkdir -p logs
mkdir -p docs
mkdir -p sql

# Move Python scripts
echo "📜 Moving Python scripts..."
mv fetch_master_alkes.py scripts/ 2>/dev/null
mv fetch_seller_data.py scripts/ 2>/dev/null
mv token_refresh.py scripts/ 2>/dev/null
mv thomas.py scripts/ 2>/dev/null
mv test_connection.py scripts/ 2>/dev/null
mv deduplicate.py scripts/ 2>/dev/null

# Move CSV data files
echo "📊 Moving CSV files..."
mv *.csv data/csv/ 2>/dev/null

# Move JSON data files
echo "📋 Moving JSON files..."
mv master_alkes_data.json data/json/ 2>/dev/null
mv updated_tokens.json data/json/ 2>/dev/null
mv updated_tokens.json.example data/json/ 2>/dev/null

# Move config files
echo "⚙️  Moving config files..."
mv .env config/ 2>/dev/null
mv config.env.example config/ 2>/dev/null
mv cookies.txt config/ 2>/dev/null
mv cookies.txt.example config/ 2>/dev/null

# Move log files
echo "📝 Moving log files..."
mv *.log logs/ 2>/dev/null
mv *.pid logs/ 2>/dev/null

# Move documentation
echo "📚 Moving documentation..."
mv README.md docs/ 2>/dev/null
mv TOKEN_REFRESH_EXPLAINED.md docs/ 2>/dev/null
mv COOKIE_STORAGE_SOLUTION.md docs/ 2>/dev/null

# Move SQL files
echo "🗄️  Moving SQL files..."
mv migrations.sql sql/ 2>/dev/null

# Keep shell scripts and pgdata in root
echo "✅ Reorganization complete!"
echo ""
echo "New structure:"
echo "├── scripts/          # Python scripts"
echo "├── data/"
echo "│   ├── csv/         # CSV data files"
echo "│   └── json/        # JSON data files"
echo "├── config/          # Configuration files"
echo "├── logs/            # Log files"
echo "├── docs/            # Documentation"
echo "├── sql/             # SQL migration files"
echo "├── pgdata/          # PostgreSQL data (unchanged)"
echo "├── auth-session.sh  # Shell scripts (root)"
echo "└── setup-postgres.sh"

