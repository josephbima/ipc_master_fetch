#!/bin/bash
# Verify project setup after reorganization

echo "╔════════════════════════════════════════════════════════════╗"
echo "║           Project Setup Verification                      ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

ERRORS=0

# Check directory structure
echo "📁 Checking directory structure..."
REQUIRED_DIRS=("scripts" "data/csv" "data/json" "config" "logs" "docs" "sql")

for dir in "${REQUIRED_DIRS[@]}"; do
    if [ -d "$dir" ]; then
        echo "  ✓ $dir/"
    else
        echo "  ❌ $dir/ (missing)"
        ((ERRORS++))
    fi
done
echo ""

# Check essential files
echo "📄 Checking essential files..."
ESSENTIAL_FILES=(
    "scripts/fetch_master_alkes.py"
    "scripts/fetch_seller_data.py"
    "scripts/token_refresh.py"
    "scripts/test_connection.py"
    "config/config.env.example"
    "config/cookies.txt.example"
    "docs/README.md"
    "requirements.txt"
    "auth-session.sh"
    "setup-postgres.sh"
)

for file in "${ESSENTIAL_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo "  ✓ $file"
    else
        echo "  ❌ $file (missing)"
        ((ERRORS++))
    fi
done
echo ""

# Check Python dependencies
echo "🐍 Checking Python dependencies..."
if python3 -c "import requests, psycopg2, dotenv, tqdm" 2>/dev/null; then
    echo "  ✓ All Python dependencies installed"
else
    echo "  ⚠️  Some dependencies missing. Run: pip install -r requirements.txt"
    ((ERRORS++))
fi
echo ""

# Check configuration
echo "⚙️  Checking configuration..."
if [ -f "config/.env" ]; then
    echo "  ✓ config/.env exists"
else
    echo "  ⚠️  config/.env not found (copy from config.env.example)"
fi

if [ -f "config/cookies.txt" ]; then
    echo "  ✓ config/cookies.txt exists"
else
    echo "  ⚠️  config/cookies.txt not found (required for API access)"
fi
echo ""

# Check database
echo "🗄️  Checking database..."
if [ -d "pgdata" ]; then
    echo "  ✓ pgdata/ directory exists"
    if [ -f "pgdata/postmaster.pid" ]; then
        echo "  ✓ PostgreSQL is running"
    else
        echo "  ⚠️  PostgreSQL not running (run: ./setup-postgres.sh start)"
    fi
else
    echo "  ⚠️  pgdata/ not found (run: ./setup-postgres.sh start)"
fi
echo ""

# Check auth session
echo "🔐 Checking auth session..."
if [ -f "logs/auth-session.pid" ]; then
    PID=$(cat logs/auth-session.pid 2>/dev/null)
    if ps -p "$PID" > /dev/null 2>&1; then
        echo "  ✓ Auth session is running (PID: $PID)"
    else
        echo "  ⚠️  Auth session not running (run: ./auth-session.sh start)"
    fi
else
    echo "  ⚠️  Auth session not running"
fi
echo ""

# Summary
echo "╔════════════════════════════════════════════════════════════╗"
if [ $ERRORS -eq 0 ]; then
    echo "║               ✅ ALL CHECKS PASSED!                        ║"
else
    echo "║            ⚠️  $ERRORS ISSUE(S) FOUND                        ║"
fi
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

if [ $ERRORS -eq 0 ]; then
    echo "🎉 Your project is ready!"
    echo ""
    echo "Quick start:"
    echo "  cd scripts"
    echo "  python3 test_connection.py"
    echo "  python3 fetch_master_alkes.py"
else
    echo "⚠️  Please fix the issues above before proceeding."
    exit 1
fi

