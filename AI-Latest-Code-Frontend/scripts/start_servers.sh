#!/bin/bash
# Start all MCP HTTP servers

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
PYTHON_BIN="$PROJECT_ROOT/.venv/bin/python"

echo "========================================="
echo "🚀 Starting All MCP HTTP Servers"
echo "========================================="

# Create logs directory
mkdir -p "$SCRIPT_DIR/logs"

# Start Embed Server (Port 8001)
echo "📦 Starting Embed Server on port 8001..."
nohup "$PYTHON_BIN" "$PROJECT_ROOT/servers/embed_mcp_http.py" > "$SCRIPT_DIR/logs/embed.log" 2>&1 &
echo "   PID: $!"
sleep 2

# Start Query Server (Port 8002)
echo "🔍 Starting Query Server on port 8002..."
nohup "$PYTHON_BIN" "$PROJECT_ROOT/servers/query_mcp_http.py" > "$SCRIPT_DIR/logs/query.log" 2>&1 &
echo "   PID: $!"
sleep 2

# Start TFNR Server (Port 8003)
echo "✨ Starting TFNR Server on port 8003..."
nohup "$PYTHON_BIN" "$PROJECT_ROOT/servers/tfnr_mcp_http.py" > "$SCRIPT_DIR/logs/tfnr.log" 2>&1 &
echo "   PID: $!"
sleep 3

echo ""
echo "✅ All Servers Started!"
echo "========================================="
echo "Logs: $SCRIPT_DIR/logs/"
echo "========================================="
