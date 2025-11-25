#!/bin/bash

# PostgreSQL Local Server Setup Script
# This script sets up a local PostgreSQL server with custom port

set -e

# Configuration
DB_NAME="${DB_NAME:-inaproc_db}"
DB_USER="${DB_USER:-postgres}"
DB_PASSWORD="${DB_PASSWORD:-postgres}"
DB_PORT="${DB_PORT:-5433}"
DATA_DIR="${DATA_DIR:-./pgdata}"
LOG_FILE="${LOG_FILE:-./postgres.log}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Helper functions
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

# Check if PostgreSQL is installed
check_postgres_installed() {
    if ! command -v pg_ctl &> /dev/null; then
        print_error "PostgreSQL is not installed!"
        echo "Please install PostgreSQL first:"
        echo "  macOS: brew install postgresql@15"
        echo "  Ubuntu: sudo apt-get install postgresql postgresql-contrib"
        exit 1
    fi
    print_success "PostgreSQL is installed"
}

# Initialize database cluster
init_db() {
    if [ -d "$DATA_DIR" ]; then
        print_info "Data directory already exists at $DATA_DIR"
    else
        print_info "Initializing database cluster at $DATA_DIR..."
        initdb -D "$DATA_DIR" -U "$DB_USER" --encoding=UTF8 --locale=en_US.UTF-8
        print_success "Database cluster initialized"
    fi
}

# Start PostgreSQL server
start_server() {
    if pg_ctl -D "$DATA_DIR" status &> /dev/null; then
        print_info "PostgreSQL server is already running"
    else
        print_info "Starting PostgreSQL server on port $DB_PORT..."
        pg_ctl -D "$DATA_DIR" -l "$LOG_FILE" -o "-p $DB_PORT" start
        sleep 2
        print_success "PostgreSQL server started on port $DB_PORT"
    fi
}

# Stop PostgreSQL server
stop_server() {
    if pg_ctl -D "$DATA_DIR" status &> /dev/null; then
        print_info "Stopping PostgreSQL server..."
        pg_ctl -D "$DATA_DIR" stop
        print_success "PostgreSQL server stopped"
    else
        print_info "PostgreSQL server is not running"
    fi
}

# Create database
create_database() {
    print_info "Creating database '$DB_NAME'..."
    if psql -p "$DB_PORT" -U "$DB_USER" -lqt | cut -d \| -f 1 | grep -qw "$DB_NAME"; then
        print_info "Database '$DB_NAME' already exists"
    else
        createdb -p "$DB_PORT" -U "$DB_USER" "$DB_NAME"
        print_success "Database '$DB_NAME' created"
    fi
}

# Run migrations
run_migrations() {
    if [ -f "./migrations.sql" ]; then
        print_info "Running migrations..."
        psql -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -f ./migrations.sql
        print_success "Migrations completed"
    else
        print_error "migrations.sql file not found!"
        echo "Please create migrations.sql file in the current directory"
    fi
}

# Show connection info
show_connection_info() {
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    print_success "PostgreSQL server is ready!"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "Connection Details:"
    echo "  Host:     localhost"
    echo "  Port:     $DB_PORT"
    echo "  Database: $DB_NAME"
    echo "  User:     $DB_USER"
    echo "  Password: $DB_PASSWORD"
    echo ""
    echo "Connection String:"
    echo "  postgresql://$DB_USER:$DB_PASSWORD@localhost:$DB_PORT/$DB_NAME"
    echo ""
    echo "Connect via psql:"
    echo "  psql -h localhost -p $DB_PORT -U $DB_USER -d $DB_NAME"
    echo ""
    echo "Useful Commands:"
    echo "  Stop server:    ./setup-postgres.sh stop"
    echo "  Restart server: ./setup-postgres.sh restart"
    echo "  Server status:  ./setup-postgres.sh status"
    echo "  View logs:      tail -f $LOG_FILE"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
}

# Show status
show_status() {
    if pg_ctl -D "$DATA_DIR" status &> /dev/null; then
        print_success "PostgreSQL server is running on port $DB_PORT"
        pg_ctl -D "$DATA_DIR" status
    else
        print_info "PostgreSQL server is not running"
    fi
}

# Main script
case "${1:-start}" in
    start)
        echo "Setting up PostgreSQL server..."
        check_postgres_installed
        init_db
        start_server
        create_database
        run_migrations
        show_connection_info
        ;;
    stop)
        stop_server
        ;;
    restart)
        stop_server
        sleep 1
        start_server
        show_connection_info
        ;;
    status)
        show_status
        ;;
    migrate)
        run_migrations
        ;;
    clean)
        print_info "Cleaning up..."
        stop_server
        read -p "Are you sure you want to delete all data? (yes/no): " confirm
        if [ "$confirm" = "yes" ]; then
            rm -rf "$DATA_DIR" "$LOG_FILE"
            print_success "Data directory and logs removed"
        else
            print_info "Cleanup cancelled"
        fi
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|status|migrate|clean}"
        echo ""
        echo "Commands:"
        echo "  start    - Initialize and start PostgreSQL server (default)"
        echo "  stop     - Stop PostgreSQL server"
        echo "  restart  - Restart PostgreSQL server"
        echo "  status   - Check server status"
        echo "  migrate  - Run migrations only"
        echo "  clean    - Stop server and remove all data"
        echo ""
        echo "Environment Variables:"
        echo "  DB_NAME     - Database name (default: inaproc_db)"
        echo "  DB_USER     - Database user (default: postgres)"
        echo "  DB_PASSWORD - Database password (default: postgres)"
        echo "  DB_PORT     - Server port (default: 5433)"
        echo "  DATA_DIR    - Data directory (default: ./pgdata)"
        echo "  LOG_FILE    - Log file path (default: ./postgres.log)"
        echo ""
        echo "Example with custom port:"
        echo "  DB_PORT=5555 $0 start"
        exit 1
        ;;
esac

