#!/bin/bash
# start_all.sh - Launch all Web-Based AI Course applications
#
# This script starts all three apps (ports 8001-8003) plus the
# communication monitor (port 8004) as background processes.
#
# Usage:
#   chmod +x start_all.sh
#   ./start_all.sh
#
# To stop all apps:
#   ./start_all.sh stop

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

PID_FILE=".running_pids"

stop_all() {
    echo -e "${YELLOW}Stopping all applications...${NC}"
    if [ -f "$PID_FILE" ]; then
        while read -r pid; do
            if kill -0 "$pid" 2>/dev/null; then
                kill "$pid"
                echo "  Stopped process $pid"
            fi
        done < "$PID_FILE"
        rm -f "$PID_FILE"
        echo -e "${GREEN}All applications stopped.${NC}"
    else
        echo "No running applications found."
    fi
}

start_all() {
    # Stop any previously running instances
    if [ -f "$PID_FILE" ]; then
        stop_all
    fi

    echo -e "${GREEN}Starting Web-Based AI Course applications...${NC}"
    echo ""

    # Clear PID file
    > "$PID_FILE"

    # Start chatbot-app (port 8001)
    echo -e "  Starting ${GREEN}chatbot-app${NC} on port 8001..."
    python chatbot-app/run.py &
    echo $! >> "$PID_FILE"

    # Start rag-app (port 8002)
    echo -e "  Starting ${GREEN}rag-app${NC} on port 8002..."
    python rag-app/run.py &
    echo $! >> "$PID_FILE"

    # Start agents-app (port 8003)
    echo -e "  Starting ${GREEN}agents-app${NC} on port 8003..."
    python agents-app/run.py &
    echo $! >> "$PID_FILE"

    # Start monitor (port 8004)
    echo -e "  Starting ${GREEN}monitor${NC} on port 8004..."
    python monitor/app.py &
    echo $! >> "$PID_FILE"

    echo ""
    echo -e "${GREEN}All applications started!${NC}"
    echo ""
    echo "  Chatbot:  http://localhost:8001"
    echo "  RAG:      http://localhost:8002"
    echo "  Agents:   http://localhost:8003"
    echo "  Monitor:  http://localhost:8004"
    echo ""
    echo -e "To stop all apps: ${YELLOW}./start_all.sh stop${NC}"
    echo ""

    # Wait for all background processes
    wait
}

# Handle command line arguments
case "${1:-start}" in
    stop)
        stop_all
        ;;
    start|"")
        start_all
        ;;
    *)
        echo "Usage: $0 [start|stop]"
        exit 1
        ;;
esac
