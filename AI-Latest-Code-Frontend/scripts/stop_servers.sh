#!/bin/bash
# Stop all MCP HTTP servers

cd "$(dirname "$0")/.." || exit 1
PROJECT_ROOT="$(pwd)"

echo "========================================="
echo "🛑 Stopping All MCP HTTP Servers"
echo "========================================="

PID_FILE="$PROJECT_ROOT/scripts/server_pids.txt"

if [ -f "$PID_FILE" ]; then
    echo "📝 Reading PIDs from $PID_FILE"
    while read -r pid; do
        if kill -0 "$pid" 2>/dev/null; then
            echo "   Stopping process $pid..."
            kill "$pid"
        else
            echo "   Process $pid not running"
        fi
    done < "$PID_FILE"
    rm "$PID_FILE"
    echo "✅ Stopped all servers from PID file"
else
    echo "⚠️  No PID file found, searching for MCP server processes..."
fi

# Also kill any remaining processes on the ports
for port in 8001 8002 8003; do
    pid=$(lsof -ti:$port)
    if [ ! -z "$pid" ]; then
        echo "   Found process on port $port (PID: $pid), stopping..."
        kill $pid 2>/dev/null
    fi
done

sleep 1

echo ""
echo "✅ All MCP HTTP servers stopped"
echo "========================================="
