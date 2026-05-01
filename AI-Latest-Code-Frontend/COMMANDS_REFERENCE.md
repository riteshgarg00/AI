# 🚀 TFNR MCP System - Complete Command Reference

This file contains all commands to run, test, and use the TFNR MCP System.

---

## 📋 Table of Contents

1. [Environment Setup](#environment-setup)
2. [Server Management](#server-management)
3. [Testing Commands](#testing-commands)
4. [Frontend](#frontend)
5. [CLI Usage](#cli-usage)
6. [GitHub Copilot Integration](#github-copilot-integration)
7. [HTTP Bridge for Copilot](#http-bridge-for-copilot)
8. [Troubleshooting](#troubleshooting)

---

## 🔧 Environment Setup

### Activate Virtual Environment
```bash
source /home/rgarg.ctr/MCPClientServer/MCPClientServer/.venv/bin/activate
```

**IMPORTANT:** Always activate the virtual environment before running any commands!

### Check Python Version
```bash
python3 --version
```

### Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 🖥️ Server Management

### Start All MCP HTTP Servers

#### Embed Server (Port 8001)
```bash
cd /home/rgarg.ctr/MCPClientServer/MCPClientServer
python3 servers/embed_mcp_http.py > scripts/logs/embed_http.log 2>&1 &
```

#### Query Server (Port 8002)
```bash
cd /home/rgarg.ctr/MCPClientServer/MCPClientServer
python3 servers/query_mcp_http.py > scripts/logs/query_http.log 2>&1 &
```

#### TFNR Server (Port 8003)
```bash
cd /home/rgarg.ctr/MCPClientServer/MCPClientServer
python3 servers/tfnr_mcp_http.py > scripts/logs/tfnr_http.log 2>&1 &
```

### Health Checks

```bash
# Check all servers
curl -s http://localhost:8001/health && curl -s http://localhost:8002/health && curl -s http://localhost:8003/health

# Pretty print health status
curl -s http://localhost:8001/health | python3 -m json.tool
curl -s http://localhost:8002/health | python3 -m json.tool
curl -s http://localhost:8003/health | python3 -m json.tool
```

### Stop Servers

```bash
# Stop HTTP servers
pkill -f "embed_mcp_http.py"
pkill -f "query_mcp_http.py"
pkill -f "tfnr_mcp_http.py"

# Stop frontend backend
pkill -f "frontend/backend/app.py"
```

### Check Server Logs

```bash
# View logs
tail -f scripts/logs/embed_http.log
tail -f scripts/logs/query_http.log
tail -f scripts/logs/tfnr_http.log
tail -f scripts/logs/frontend_backend.log
```

---

## 🧪 Testing Commands

### Quick Regression Test (Core Functionality)
```bash
python3 tests/quick_test.py
```

### HTTP Server Comprehensive Test
```bash
python3 tests/test_http_servers.py
```

### stdio Server Test (for GitHub Copilot)
```bash
python3 tests/test_stdio_servers.py
```

### Individual Tool Testing
```bash
python3 tests/test_individual_tools.py
```

### Run All Tests
```bash
echo "=== QUICK TEST ===" && \
python3 tests/quick_test.py && \
echo -e "\n=== STDIO SERVERS TEST ===" && \
python3 tests/test_stdio_servers.py && \
echo -e "\n=== HTTP SERVERS TEST ===" && \
python3 tests/test_http_servers.py
```

---

## 🌐 Frontend

### Start Flask Backend (Port 5000)
```bash
cd /home/rgarg.ctr/MCPClientServer/MCPClientServer/frontend/backend
python3 app.py > ../../scripts/logs/frontend_backend.log 2>&1 &
```

### Check Frontend Health
```bash
curl -s http://localhost:5000/api/health | python3 -m json.tool
```

### Access Frontend
Open in browser: **http://localhost:5000**

### Frontend Features
- Login with TFNR credentials
- Interactive tool calling with smart prompts
- Semantic search
- Document management
- API discovery and execution
- Pretty JSON output

---

## 💻 CLI Usage

### Start CLI Interface
```bash
python3 cli_interface.py
```

### CLI Commands

```
Available commands:
  help              - Show this help message
  login             - Login to TFNR
  logout            - Logout from TFNR
  status            - Show authentication status
  info              - Show system information
  health            - Check system health
  tools             - List available tools
  call              - Call a tool interactively
  embed <filepath>  - Embed a file
  search <query>    - Semantic search
  list              - List embedded documents
  chat              - Start chat mode
  clear             - Clear screen
  quit/exit         - Exit CLI
```

### Interactive Tool Calling

The CLI now supports smart prompting for tools:

```bash
# Example: Execute TFNR API
call
> Server (embed/query/tfnr): tfnr
> Tool name: execute_api_call
> What API operation do you want to execute?
> (e.g., 'get my session info', 'list all users')
> get my session info
> Do you need to provide additional parameters? (yes/no) [no]: no
```

---

## 🔌 GitHub Copilot Integration

### Using stdio MCP Servers (Direct)

GitHub Copilot works with **stdio** servers configured in `.vscode/settings.json`.

#### Configuration File Location
```
/home/rgarg.ctr/MCPClientServer/MCPClientServer/.vscode/settings.json
```

#### stdio Servers
- `servers/embed_mcp_server.py` - Document embedding
- `servers/query_mcp_server.py` - Semantic search
- `servers/tfnr_mcp_server.py` - TFNR API operations

#### Testing stdio Servers
```bash
python3 tests/test_stdio_servers.py
```

### Available MCP Tools in Copilot

**Embed Server:**
- `list_documents` - List all embedded documents
- `add_file` - Add file to vector database
- `remove_file` - Remove file from database
- `reembed_file` - Re-embed file with fresh embeddings
- `clear_database` - Clear all documents

**Query Server:**
- `semantic_search` - Search documents semantically
- `document_stats` - Get document statistics

**TFNR Server:**
- `tfnr_api_discover` - Find APIs by natural language
- `tfnr_api_details` - Get API endpoint details
- `tfnr_api_call` - Make direct API call
- `generate_api_request` - Generate API request JSON
- `execute_api_call` - Execute API with smart discovery

---

## 🌉 HTTP Bridge for Copilot

If you want GitHub Copilot to use **HTTP servers** instead of stdio:

### 1. Start HTTP Servers (see above)

### 2. Use HTTP-to-stdio Bridge

The bridge converts HTTP MCP servers to stdio protocol for Copilot.

#### Bridge File
```
core/http_to_stdio_bridge.py
```

#### Update .vscode/settings.json

Replace stdio server commands with bridge commands:

```json
{
  "github.copilot.chat.codeGeneration.instructions": [...],
  "github.copilot.chat.mcp": {
    "embeddocuments": {
      "command": "python3",
      "args": [
        "/home/rgarg.ctr/MCPClientServer/MCPClientServer/core/http_to_stdio_bridge.py",
        "http://localhost:8001"
      ]
    },
    "querydocuments": {
      "command": "python3",
      "args": [
        "/home/rgarg.ctr/MCPClientServer/MCPClientServer/core/http_to_stdio_bridge.py",
        "http://localhost:8002"
      ]
    },
    "tfnrapis": {
      "command": "python3",
      "args": [
        "/home/rgarg.ctr/MCPClientServer/MCPClientServer/core/http_to_stdio_bridge.py",
        "http://localhost:8003"
      ]
    }
  }
}
```

### 3. Restart VS Code

After updating settings, restart VS Code for changes to take effect.

---

## 🛠️ Troubleshooting

### Servers Not Starting

```bash
# Check if ports are in use
netstat -tuln | grep -E '8001|8002|8003|5000'

# Kill processes on specific ports
lsof -ti:8001 | xargs kill -9
lsof -ti:8002 | xargs kill -9
lsof -ti:8003 | xargs kill -9
lsof -ti:5000 | xargs kill -9
```

### Virtual Environment Issues

```bash
# Recreate virtual environment
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Database Issues

```bash
# Check ChromaDB
ls -la chromadb/

# Backup database
cp -r chromadb/ chromadb_backup_$(date +%Y%m%d_%H%M%S)/
```

### Model Files Missing

```bash
# Check sentence transformer model
ls -la all-MiniLM-L6-v2-main/
```

### Import Errors

```bash
# Verify Python path
python3 -c "import sys; print('\n'.join(sys.path))"

# Test core imports
python3 -c "from core.db_client import DatabaseClient; print('✅ DB Client OK')"
python3 -c "from core.tfnr_authenticator import TFNRAuthenticator; print('✅ Auth OK')"
python3 -c "from clients.unified_client import UnifiedMCPClient; print('✅ Client OK')"
```

### Frontend Not Loading

```bash
# Check Flask backend
curl http://localhost:5000/api/health

# Check static files
ls -la frontend/static/

# Check logs
tail -50 scripts/logs/frontend_backend.log
```

---

## 📊 Test Results Summary

### Current Test Status (Latest Run)

- ✅ **Quick Test**: 5/5 tests passed (100%)
- ✅ **HTTP Servers**: 12/12 tests passed (100%)
- ✅ **stdio Servers**: 6/6 tests passed (100%)
- ✅ **Individual Tools**: 9/9 tests passed (100%)

**Total: 32/32 tests passing (100%)**

---

## 🔐 Authentication

### TFNR Credentials

Stored in: `~/.tfnr_credentials.json`

### Environment Variables

`api_key.env` contains API keys for:
- GROQ_API_KEY
- OPENAI_API_KEY
- etc.

---

## 📝 Quick Command Cheat Sheet

```bash
# Activate environment
source .venv/bin/activate

# Start all servers
python3 servers/embed_mcp_http.py > scripts/logs/embed_http.log 2>&1 &
python3 servers/query_mcp_http.py > scripts/logs/query_http.log 2>&1 &
python3 servers/tfnr_mcp_http.py > scripts/logs/tfnr_http.log 2>&1 &
cd frontend/backend && python3 app.py > ../../scripts/logs/frontend_backend.log 2>&1 &

# Run all tests
python3 tests/quick_test.py && python3 tests/test_stdio_servers.py && python3 tests/test_http_servers.py

# Stop all servers
pkill -f "mcp_http.py"
pkill -f "app.py"

# View logs
tail -f scripts/logs/*.log
```

---

## 🎯 Common Workflows

### Development Workflow
1. Activate venv
2. Start HTTP servers
3. Start frontend backend
4. Run tests
5. Open frontend in browser
6. Make changes
7. Test changes
8. Stop servers

### GitHub Copilot Workflow
1. Ensure stdio servers work: `python3 tests/test_stdio_servers.py`
2. Verify .vscode/settings.json configuration
3. Restart VS Code
4. Use Copilot chat with MCP tools
5. Check logs if issues occur

### Testing Workflow
1. Activate venv
2. Ensure all servers running
3. Run quick_test.py (core functionality)
4. Run test_http_servers.py (HTTP endpoints)
5. Run test_stdio_servers.py (Copilot integration)
6. Run test_individual_tools.py (each tool)
7. Review test results
8. Fix any failures
9. Re-run tests

---

## 📚 Additional Resources

- **Main README**: `/home/rgarg.ctr/MCPClientServer/MCPClientServer/README.md`
- **Documentation**: `/home/rgarg.ctr/MCPClientServer/MCPClientServer/documentation/`
- **API Specs**: `/home/rgarg.ctr/MCPClientServer/MCPClientServer/docs/TFNR_APIs_Admin.json`

---

**Last Updated**: May 1, 2026
**Version**: 2.0.0
**Status**: All systems operational ✅
