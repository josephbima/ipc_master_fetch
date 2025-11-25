#!/bin/bash

# Authentication Session Keep-Alive Script
# This script hits the authentication endpoint every minute to maintain session

set -e

# Load .env file if it exists
if [ -f .env ]; then
    echo "✓ Loading configuration from .env file"
    export $(grep -v '^#' .env | grep -v '^[[:space:]]*$' | xargs)
fi

# Configuration
AUTH_URL="${AUTH_URL:-https://kendali.inaproc.id/api/auth/session}"
INTERVAL="${INTERVAL:-60}"  # seconds
LOG_FILE="${AUTH_LOG_FILE:-./auth-session.log}"
PID_FILE="${AUTH_PID_FILE:-./auth-session.pid}"

# Load cookies from cookies.txt file if it exists, otherwise use environment variable
if [ -f "./cookies.txt" ]; then
    echo "✓ Loading cookies from cookies.txt file"
    # Read the file, skip comments and empty lines, take the first non-empty line
    COOKIES=$(grep -v '^#' ./cookies.txt | grep -v '^[[:space:]]*$' | head -n 1)
else
    COOKIES="${COOKIES:-}"
fi

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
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

print_debug() {
    echo -e "${BLUE}➜ $1${NC}"
}

# Log message with timestamp
log_message() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

# Check if cookies are provided
check_cookies() {
    if [ -z "$COOKIES" ]; then
        print_error "No cookies provided!"
        echo ""
        echo "Please set the COOKIES environment variable:"
        echo "  export COOKIES='your_cookie_value'"
        echo "  or"
        echo "  COOKIES='your_cookie_value' $0 start"
        echo ""
        echo "Example:"
        echo "  COOKIES='session_id=abc123; token=xyz789' $0 start"
        exit 1
    fi
}

# Make authentication request
make_auth_request() {
    local response_code
    local response_body
    
    # Make the request and capture response code
    response=$(curl -s -w "\n%{http_code}" \
        -X GET \
        -H "Cookie: _ga=GA1.1.204856545.1762964287; _ga_BQJ5K71QF6=GS2.1.s1763001742$o2$g0$t1763001770$j32$l0$h0; _ga_H0DYFJVWX9=GS2.1.s1763001770$o1$g1$t1763001778$j52$l0$h0; __Host.csrf-tkn-internal=e8c14723f925d1fcb7f39f7b51323ea776c49ec4117a3d445db489c239825b1c%7Ced5d1a0493ecebf047d845a5b30694351e7364bb29d5bec6efcdc151b3bb33a4; __Secure.clbk-url-internal=https%3A%2F%2Fkendali.inaproc.id%2F; gtp.latestLogin=userId=01JKCNVRPDY7S0DETKT63QZM46&iat=1763001779; _cfuvid=TOHHqKGUt8LPOLHjz.vpJ_OJZMCzF5eINyXBuryXnbY-1763104613206-0.0.1.1-604800000; _ga_68L8K23E8Q=GS2.1.s1763118964$o14$g1$t1763118965$j59$l0$h0; gtp.accessToken=eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCIsImtpZCI6IkVIc0s0SkZzSUtjNzVvMWRyUGxCSCJ9.eyJndHBfdXNlcl9pZCI6IjAxSktDTlZSUERZN1MwREVUS1Q2M1FaTTQ2IiwiZ3RwX3BlcnNvbmEiOnsiaW5zdGl0dXRpb25JZCI6IjAxSkJKV0ozS1YwN0I2VEFDRFdWQkc2UE1SIiwiaW5zdGl0dXRpb25UeXBlIjoiS0VNRU5URVJJQU4iLCJpc1Rlc3QiOmZhbHNlLCJsZWdhY3lBcHBzVXNlcklkIjowLCJsZWdhY3lBcHBzVXNlcklkX3N0ciI6IjAiLCJsZWdhY3lBcHBzVXNlcm5hbWUiOiIiLCJwZXJzb25hSWQiOiIwMUpLQ1BOMEsxV1ZRRDIzWFA5VkZCUkVWOCIsInBlcnNvbmFPd25lciI6IjAxSktDTlZSUERZN1MwREVUS1Q2M1FaTTQ2Iiwicm9sZSI6IkFETUlOX1BFTkdFTE9MQSIsInVzZXJJZCI6IjAxSktDTlZSUERZN1MwREVUS1Q2M1FaTTQ2In0sImlzcyI6Imh0dHBzOi8vbG9naW4tYWt1bi5pbmFwcm9jLmlkLyIsInN1YiI6ImF1dGgwfDY3YTQzMDlkOWNjM2JjMDExZTdhNTk3NiIsImF1ZCI6WyJodHRwczovL2Fndy1hZG1pbi5pbmFwcm9jLmlkLyIsImh0dHBzOi8vcHJvZC5ndHAtcHJvZC5hdXRoMGFwcC5jb20vdXNlcmluZm8iXSwiaWF0IjoxNzYzMTE4OTY1LCJleHAiOjE3NjMxMTk4NjUsInNjb3BlIjoib3BlbmlkIHByb2ZpbGUgZW1haWwgb2ZmbGluZV9hY2Nlc3MiLCJhenAiOiJIcVdJQWwwbFdCazJrRjBhemVVUGNKSzh6aXVkUWZJZyIsInBlcm1pc3Npb25zIjpbXX0.J0EbwQxq-hKuw8uEM-8hzr8ET4QsluxihZVNE270MkqpmocYW83JERbY-txY2TOEyX5Y2evp4ytgW7aeuGb5oYTdqq4UUCc3mlt3gQdrhG0g3ofSbA6-s_omgnTiYdh2C9-Bk27FXTq7dSjV3rRo4q7WBftPLlsG929PGza3e5L4tqmKk5SDjVeg5K9xwvknBRLY6cUh3uIBWjZnescXCmD_glK0ZEtAvlx3ZXI-D6RhF0qOch-plLaP3JqYNaRQIVRWSAoevWYHjuuA5BadflFe8uLI6X0ezbvBg75bowr6Ur-40NfLwDtsgFCp5c2eOtyDcjoGztw5ybnpdwkwWA; gtp.expiredToken=1763119865; gtp.userInfo=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.IntcInVzZXJcIjp7XCJpZFwiOlwiMDFKS0NOVlJQRFk3UzBERVRLVDYzUVpNNDZcIixcIm5hbWVcIjpcIkhhbm5pZiBJenphdHVsIElzbGFtXCIsXCJ1c2VybmFtZVwiOlwiaGFubmlmaXp6YXR1bFwiLFwiZnVsbE5hbWVcIjpcIkhhbm5pZiBJenphdHVsIElzbGFtXCIsXCJwaG9uZVwiOlwiKzYyODU3OTk0MTA1MDJcIixcImlzU2VsbGVyXCI6ZmFsc2UsXCJyb2xlXCI6XCJBRE1JTl9QRU5HRUxPTEFcIixcImluc3RpdHV0aW9uSWRcIjpcIjAxSkJKV0ozS1YwN0I2VEFDRFdWQkc2UE1SXCIsXCJsZWdhY3lBcHBzVXNlcklkXCI6XCJcIixcImxlZ2FjeUFwcHNVc2VybmFtZVwiOlwiXCIsXCJwZXJzb25hSWRcIjpcIjAxSktDUE4wSzFXVlFEMjNYUDlWRkJSRVY4XCIsXCJwZXJzb25hT3duZXJcIjpcIjAxSktDTlZSUERZN1MwREVUS1Q2M1FaTTQ2XCIsXCJwZXJtaXNzaW9uc1wiOltcIm1hc3RlclByb2R1Y3Q6dmlld1wiLFwibWFzdGVyUHJvZHVjdDphY3Rpb25cIixcInByb2R1Y3Q6dmlld1wiLFwicHJvZHVjdDphY3Rpb25cIixcIm9yZGVyOnZpZXdcIixcIm1vbmV2OnZpZXdcIixcIm1vbmV2OmFjdGlvblwiLFwiY206dmlld1wiXX0sXCJpYXRcIjoxNzYzMTE3NjMxLFwiZXhwXCI6MTc2MzIwNDAzMSxcImp0aVwiOlwiNThkNzI1OTAtYmJkYy00YmMxLTllMjAtOWFiOWFhNDg2YzljXCJ9Ig.Kw2BQl_3ml3z902FTQjXR1Gce4PVAoITCvt1JXPGSoI; __Secure.ss-tkn-internal=eyJhbGciOiJkaXIiLCJlbmMiOiJBMjU2R0NNIn0..-EA2PZImlm2grgwe.yJSf1aJuGoABRC20jnUEKGCtQSDW_8xsi_i0PHMuYWO-DipoIMBWmopRYDZhxL282AVlQ_ZuXmemlh96FVSreoiTm3_QBqj-WWqqeTex-XelgGPHWzTkpGs6pQfZg4ofeNTWVrIRV5No-utNjnTJ2g2bHq2RAp-dAHoyh6SFrw5e2lXx4TdKhnBs0erwp0nP3wW1KsJzP0dIYCEYSWVVvcFeBWgMmMrsABP5MkjX6ia2TFGdagw5S6pnOXtVtePoUrWdFKMemjBgp1L5e3uOm5ET8EQ_WXe9Jq8S9ZzlRPa7GNeRSPq_GUbD54he6ZrLrYlaQZJwkh65ZGIKHKLftpdVbbFEickdzF8JdpSoAu9P8ktGWvXfORiigBmJsBiau0-6v1fWmxbAfo3WmMUDnV7Qzj8HDYfC2d4ffPMQC2D19Skfsn5UX4MwoHr3tRW304dH4pZ6CM-UXkxz4AXyCjFrbSjMf7yBuGPFuupoWADLFopjnkMs-68hedeBLH7V0Mv5JKlyubiPj59Mh7t1jcvu-thrZMs_hNM_Q8D-50sMtOuWq73nF7lOE5m0kvtVWGl5h3kvfiiuhDfmi4zQw3nX1izYOEwt5MO6RSEtsLsedBohQFFNxTG-N1bS7RZ7mT5DZ1Tzm4JwEmcr5XpQ6Ifuv_Uj1h96NSmq6GQKh9Y459E3uVF7wXnxbSSuxjgSxsU2jqsJaoI5G0WS62bHGoRE4Jyn02NbQ995DshaHMB-fONaCegyR3eY7fx1YWBzrvmZEDQqFrraf_-btiZ2hFyR4HBU-LzQ9acBRuvAC8fK3DQ8OYZX4QeI0CR-jzONznGMZNKKwvyIDQuFLAXT_IMxn20r3ml06OubjtPT6JzrJN8UT_YZ9XtZiySwqQiGAvU0IGk6tVMO4M1iNCL_kjUmPS6FGmhypUQXgN9jZevOBDasTAdlV2BbvjwJ_k52r1S2usQVgSrPBoUBX7LLcb223cLvriBZ5KhR42GQKB-32d9Fn3t4u9L1nPHYoWntllXmvAg4k7zl7ByjOwV_cNSZ_NUmD0JmJf-zmrW8khjJd_NvTrEhFQu-jV7nzOBJsLf1Wt3NyJGKSOAH6QlVjimHxP79Xe4T1mxbHZOXq9vnnPCAdvEtgKzrM-VnA9BK_AQYsER0HIpD7m_KuME3gvhdU6z1ADAVWpk4YHgrIs6chfa6hdTgesrejzBBvm5YvesEpZh_988Tr8qsbPDrXJil5BufzFr-_V4SwB11eWM3HgKTcQH-SiR3Joyi2J1PwA3SJ8o8AQwnRx-9E4JOud8BvLkETUpmQ5cSXfA36EDs4Y6LS2IazILXruPoJiDLEMqDiKlX1xxLwpP9oh9y36yhaG5vc6xzOw1KvkaDiLMWja7qfkYYwY0m4uSq_VKGlZm0s-c8t1rTsquUA0nsOO4ikM_eUdBLPA0eXmDzQYOLwHGFWKKtf8oEsR92HJBzkC13bi6eLU4kMIeHcF7NjuMcI7L7km6NclEd5iE8Le6GGm7xPTDc-6IzwgT4qE-5BbTdbJlyaekN1jfbWyldMcdqQynhzrRBpQxOok-3Wz8YiagKyIKAa6Vz-g3ozhqrhL8X7ADQ8JXxOuFIpm_TP1m9B1ki0jwvhvBC0hOe4-z947fVf3IohB9mfi414udpymfKdpGyhscn-J_DPm2ufNB6mGhDCNHqot8zLcpWW32OdGTpt5_LazlBjxS-Ctp66MyHE4F4m3weUEZ9zxb08nhAYs140QYxNO2RcycWx0sfBRTrh7J4vcap_H3UyBtcwjHdfxUTi12GbdTKeFL5qY7pHe00QRTWf3sZzMkgeKrGqSb01AoyQ3XX6996TvsgKYakzHlbmUyrH2bfTEPHl2WsrMx-zfGluxAoMuJLA-w6No0Egl6dcX44s3c5aKylDKiLvnNVEK51hj6wsmX6XV3j1jYe-e3EPVunxndMUkEfN_WbtTSra_lhobLJpSNDy9ueGc9PxeaSQJ_fJdQP2OH_3HqPnm4-tbMQMSE7a1R9U0zNitI27jA6PG3NW-OOVLNR48rVV8PbHfgt3ObZalsVXkaO2yww5qQEiMJQDDA_o9FYyFxPOcakKinGKj-V3PS1BnU_6k8pPY2theSMJQUoKUcDVXGWql6fpjyyNtA7QR0-Q289-nCJPhFLzerbWpxa-YqIMuTgNqA8ucF_I-Myb8XvCiyn3w4qgAND7uhwC1N_gloUrE9djyRAxjRVUgSFMxUkyiUAMKu1zbjruRLVu1ShKcDlxyamRu7P1g8ris5ldUmn7x9MPY7B-6jQiJao8AN9Pny06Mo78-mGjPkMtGoNgI0RQBjauU3olbhsa5aVrBhzm-pkhWRem3w8AU1t7R7vNRLj12CbLFsL0GUQWRUZJ4Zcgr49vWWlHMTxMe77Hk2jpCjS6vvB2YY2yil9dJh6hy-CKdNAwucR1P8cLdGBVqTDomBrX7a6mN0KU0FUtXjEC7SQw5o23fyPMErf3DUVUCn16HNhA0kM2ofZa_W93Bjo23uQ7f7Ujp1aJ5T7HsfrSMBZ13de7_REwO6YbXZ389VsRvWlWPyZznpyL_4pJyGIFBs1D1zlyRRMsM3atek7FxlMgP8kFJSJ1G8k8U-c7dnIZ80zhqVxk1V9V4N0t8wihJG5qiMtPmBJF9JjkIPL1d7rMllLWU6qtNf_glLdJDBXfK9bN5W34sGb6I25IA5E14qspqdGyP4.GfwJvmjEAheucXxjaHRNQw" \
        -H "Content-Type: application/json" \
        -H "User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36" \
        -H "Accept: */*" \
        -H "Accept-Encoding: gzip, deflate, br" \
        -H "Connection: keep-alive" \
        "${AUTH_URL}" 2>&1)
    
    response_body=$(echo "$response" | head -n -1)
    response_code=$(echo "$response" | tail -n 1)
    
    if [ "$response_code" -eq 200 ] || [ "$response_code" -eq 201 ]; then
        log_message "✓ Auth request successful (HTTP $response_code)"
        if [ -n "$response_body" ]; then
            log_message "Response: $response_body"
        else
            log_message "Response: (blank/empty)"
        fi
        return 0
    else
        log_message "✗ Auth request failed (HTTP $response_code)"
        if [ -n "$response_body" ]; then
            log_message "Response: $response_body"
        else
            log_message "Response: (blank/empty)"
        fi
        return 1
    fi
}

# Run the authentication loop
run_auth_loop() {
    log_message "========================================="
    log_message "Starting auth session keep-alive"
    log_message "Endpoint: $AUTH_URL"
    log_message "Interval: ${INTERVAL}s"
    log_message "========================================="
    
    while true; do
        make_auth_request
        sleep "$INTERVAL"
    done
}

# Start the service in background
start_service() {
    if [ -f "$PID_FILE" ]; then
        local pid=$(cat "$PID_FILE")
        if ps -p "$pid" > /dev/null 2>&1; then
            print_info "Auth service is already running (PID: $pid)"
            return 0
        else
            print_info "Removing stale PID file"
            rm -f "$PID_FILE"
        fi
    fi
    
    check_cookies
    
    print_info "Starting auth session service..."
    
    # Run in background and save PID
    nohup bash -c "$(declare -f run_auth_loop make_auth_request log_message); \
                    AUTH_URL='$AUTH_URL'; \
                    INTERVAL='$INTERVAL'; \
                    LOG_FILE='$LOG_FILE'; \
                    COOKIES='$COOKIES'; \
                    run_auth_loop" > /dev/null 2>&1 &
    
    local pid=$!
    echo $pid > "$PID_FILE"
    
    sleep 1
    
    if ps -p $pid > /dev/null 2>&1; then
        print_success "Auth service started successfully (PID: $pid)"
        echo ""
        echo "Monitor logs:"
        echo "  tail -f $LOG_FILE"
        echo ""
        echo "Stop service:"
        echo "  $0 stop"
    else
        print_error "Failed to start auth service"
        rm -f "$PID_FILE"
        exit 1
    fi
}

# Stop the service
stop_service() {
    if [ ! -f "$PID_FILE" ]; then
        print_info "Auth service is not running (no PID file found)"
        return 0
    fi
    
    local pid=$(cat "$PID_FILE")
    
    if ps -p "$pid" > /dev/null 2>&1; then
        print_info "Stopping auth service (PID: $pid)..."
        kill "$pid"
        rm -f "$PID_FILE"
        print_success "Auth service stopped"
    else
        print_info "Auth service is not running (process not found)"
        rm -f "$PID_FILE"
    fi
}

# Check service status
check_status() {
    if [ ! -f "$PID_FILE" ]; then
        print_info "Auth service is not running (no PID file)"
        return 1
    fi
    
    local pid=$(cat "$PID_FILE")
    
    if ps -p "$pid" > /dev/null 2>&1; then
        print_success "Auth service is running (PID: $pid)"
        echo ""
        echo "Process info:"
        ps -p "$pid" -o pid,etime,command
        echo ""
        echo "Recent logs (last 10 lines):"
        if [ -f "$LOG_FILE" ]; then
            tail -n 10 "$LOG_FILE"
        else
            echo "No logs found"
        fi
        return 0
    else
        print_error "Auth service is not running (stale PID file)"
        rm -f "$PID_FILE"
        return 1
    fi
}

# Test the connection once
test_connection() {
    check_cookies
    print_info "Testing connection to $AUTH_URL..."
    make_auth_request
    if [ $? -eq 0 ]; then
        print_success "Connection test passed!"
    else
        print_error "Connection test failed!"
        exit 1
    fi
}

# View logs
view_logs() {
    if [ ! -f "$LOG_FILE" ]; then
        print_info "No log file found at $LOG_FILE"
        return 1
    fi
    
    if command -v less &> /dev/null; then
        less +G "$LOG_FILE"
    else
        cat "$LOG_FILE"
    fi
}

# Main script
case "${1:-help}" in
    start)
        start_service
        ;;
    stop)
        stop_service
        ;;
    restart)
        stop_service
        sleep 1
        start_service
        ;;
    status)
        check_status
        ;;
    test)
        test_connection
        ;;
    logs)
        view_logs
        ;;
    tail)
        tail -f "$LOG_FILE"
        ;;
    clean)
        stop_service
        print_info "Cleaning up log files..."
        rm -f "$LOG_FILE"
        print_success "Cleanup complete"
        ;;
    help|*)
        echo "Auth Session Keep-Alive Script"
        echo ""
        echo "Usage: $0 {start|stop|restart|status|test|logs|tail|clean}"
        echo ""
        echo "Commands:"
        echo "  start    - Start the auth session service in background"
        echo "  stop     - Stop the auth session service"
        echo "  restart  - Restart the auth session service"
        echo "  status   - Check service status and show recent logs"
        echo "  test     - Test the connection once without starting service"
        echo "  logs     - View all logs"
        echo "  tail     - Follow logs in real-time"
        echo "  clean    - Stop service and remove logs"
        echo ""
        echo "Environment Variables:"
        echo "  COOKIES     - Cookie header value (required)"
        echo "  AUTH_URL    - Authentication endpoint (default: https://kendali.inaproc.id/api/auth/session)"
        echo "  INTERVAL    - Request interval in seconds (default: 60)"
        echo "  LOG_FILE    - Log file path (default: ./auth-session.log)"
        echo "  PID_FILE    - PID file path (default: ./auth-session.pid)"
        echo ""
        echo "Examples:"
        echo "  # Start the service with cookies"
        echo "  COOKIES='session_id=abc123; token=xyz789' $0 start"
        echo ""
        echo "  # Test connection without starting service"
        echo "  COOKIES='session_id=abc123' $0 test"
        echo ""
        echo "  # Use custom interval (30 seconds)"
        echo "  INTERVAL=30 COOKIES='session_id=abc123' $0 start"
        echo ""
        echo "  # Monitor logs"
        echo "  $0 tail"
        echo ""
        if [ "$1" != "help" ]; then
            exit 1
        fi
        ;;
esac

