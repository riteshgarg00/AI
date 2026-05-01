#!/bin/bash
# Start Frontend (Flask backend + Static frontend)

cd "$(dirname "$0")/.." || exit 1
PROJECT_ROOT="$(pwd)"
PYTHON_BIN="$PROJECT_ROOT/.venv/bin/python"

echo "========================================="
echo "🌐 Starting Frontend Services"
echo "========================================="
echo "Project Root: $PROJECT_ROOT"
echo ""

# Check if MCP servers are running
echo "🔍 Checking if MCP servers are running..."
if ! curl -s http://localhost:8001/health > /dev/null 2>&1; then
    echo "⚠️  MCP servers not running. Starting them first..."
    "$PROJECT_ROOT/scripts/start_servers.sh"
    echo ""
fi

# Start Flask backend (Port 5000)
echo "🔧 Starting Flask Backend on port 5000..."
cd "$PROJECT_ROOT/frontend/backend" || exit 1
nohup "$PYTHON_BIN" app.py > "$PROJECT_ROOT/scripts/logs/flask.log" 2>&1 &
FLASK_PID=$!
echo "   PID: $FLASK_PID"
sleep 2

# Start static file server (Port 3000)
echo "📱 Starting Static Frontend on port 3000..."
cd "$PROJECT_ROOT/frontend/static" || exit 1
nohup python3 -m http.server 3000 > "$PROJECT_ROOT/scripts/logs/frontend.log" 2>&1 &
FRONTEND_PID=$!
echo "   PID: $FRONTEND_PID"
sleep 2

# Save PIDs
echo "$FLASK_PID" > "$PROJECT_ROOT/scripts/frontend_pids.txt"
echo "$FRONTEND_PID" >> "$PROJECT_ROOT/scripts/frontend_pids.txt"

echo ""
echo "✅ Frontend services started!"
echo ""
echo "🌐 Access the web UI at: http://localhost:3000"
echo "🔧 Flask API running at: http://localhost:5000"
echo ""
echo "📝 Logs: $PROJECT_ROOT/scripts/logs/"
echo "🛑 To stop, run: pkill -f 'http.server 3000' && pkill -f 'frontend/backend/app.py'"
echo "========================================="
