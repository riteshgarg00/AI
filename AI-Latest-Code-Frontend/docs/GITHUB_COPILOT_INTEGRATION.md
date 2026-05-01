# GitHub Copilot Integration Guide

## Connecting Your MCP Servers to GitHub Copilot

### ✅ Recommended: Use stdio Servers Directly

Your stdio servers are **already MCP-compliant** and work perfectly with GitHub Copilot!

---

## Setup Instructions

### Step 1: Locate GitHub Copilot MCP Config

The config file location depends on your environment:

**VS Code**:
```
~/.config/Code/User/globalStorage/github.copilot/mcp_servers.json
```

**Claude Desktop** (if using):
```
~/Library/Application Support/Claude/claude_desktop_config.json  # macOS
~/.config/claude/claude_desktop_config.json                      # Linux
```

**GitHub Copilot Workspace Extension**:
```
.vscode/mcp_servers.json  # In your workspace
```

---

### Step 2: Add Your MCP Servers

**Create or edit `mcp_servers.json`**:

```json
{
  "mcpServers": {
    "embed-service": {
      "command": "python",
      "args": [
        "/home/rgarg.ctr/MCPClientServer/MCPClientServer/embed_mcp_server.py"
      ],
      "env": {
        "PYTHONUNBUFFERED": "1"
      }
    },
    "query-service": {
      "command": "python",
      "args": [
        "/home/rgarg.ctr/MCPClientServer/MCPClientServer/query_mcp_server.py"
      ],
      "env": {
        "PYTHONUNBUFFERED": "1"
      }
    },
    "tfnr-service": {
      "command": "python",
      "args": [
        "/home/rgarg.ctr/MCPClientServer/MCPClientServer/tfnr_mcp_server.py"
      ],
      "env": {
        "PYTHONUNBUFFERED": "1"
      }
    }
  }
}
```

---

### Step 3: Restart GitHub Copilot

After adding the configuration:
1. Reload VS Code window (Ctrl+Shift+P → "Reload Window")
2. Or restart VS Code completely

---

### Step 4: Verify Integration

In GitHub Copilot chat, you should now be able to use tools like:

```
@workspace Use the semantic_search tool to find customer APIs

@workspace Use the tfnr_api_discover tool to find payment APIs

@workspace Use the add_file tool to embed this document
```

---

## Alternative: Using HTTP Servers with Bridge

If you prefer using HTTP servers, use the bridge script:

### Step 1: Start Your HTTP Servers

```bash
python embed_mcp_http.py &
python query_mcp_http.py &
python tfnr_mcp_http.py &
```

### Step 2: Configure Bridge in mcp_servers.json

```json
{
  "mcpServers": {
    "embed-service": {
      "command": "python",
      "args": [
        "/home/rgarg.ctr/MCPClientServer/MCPClientServer/http_to_stdio_bridge.py",
        "http://localhost:8001"
      ],
      "env": {
        "PYTHONUNBUFFERED": "1"
      }
    },
    "query-service": {
      "command": "python",
      "args": [
        "/home/rgarg.ctr/MCPClientServer/MCPClientServer/http_to_stdio_bridge.py",
        "http://localhost:8002"
      ],
      "env": {
        "PYTHONUNBUFFERED": "1"
      }
    },
    "tfnr-service": {
      "command": "python",
      "args": [
        "/home/rgarg.ctr/MCPClientServer/MCPClientServer/http_to_stdio_bridge.py",
        "http://localhost:8003"
      ],
      "env": {
        "PYTHONUNBUFFERED": "1"
      }
    }
  }
}
```

**Note**: HTTP servers must be running before starting GitHub Copilot!

---

## Available Tools in GitHub Copilot

Once integrated, GitHub Copilot can use all your tools:

### Embed Service (5 tools)
- `list_documents` - List all embedded documents
- `add_file` - Add file to database
- `remove_file` - Remove file
- `clear_database` - Clear all
- `reembed_file` - Re-embed file

### Query Service (2 tools)
- `semantic_search` - Search documents
- `document_stats` - Database statistics

### TFNR Service (5 tools)
- `tfnr_api_discover` - Find APIs
- `tfnr_api_details` - Get API details
- `tfnr_api_call` - Execute API
- `generate_api_request` - Generate request
- `execute_api_call` - Execute generated request

---

## Usage Examples in GitHub Copilot

### Example 1: Search Documentation
```
User: Find all documentation about customer APIs
Copilot: [Uses semantic_search tool]
Result: Found 10 relevant documents...
```

### Example 2: Discover API
```
User: Which API should I use to create a new order?
Copilot: [Uses tfnr_api_discover tool]
Result: Create Order API - POST /api/v1/orders...
```

### Example 3: Add New Document
```
User: Index this new API documentation file
Copilot: [Uses add_file tool]
Result: File embedded successfully, 12 chunks created
```

---

## Troubleshooting

### Problem: Tools Not Showing Up

**Solution 1**: Check config file location
```bash
# Find GitHub Copilot config
find ~ -name "mcp_servers.json" 2>/dev/null
```

**Solution 2**: Check Python path
```bash
# Make sure Python is in PATH
which python
# Should show: /usr/bin/python or similar
```

**Solution 3**: Check server startup
```bash
# Test stdio server directly
echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' | python embed_mcp_server.py
```

### Problem: Bridge Not Working

**Check HTTP server is running**:
```bash
curl http://localhost:8001/health
# Should return: {"status":"healthy"}
```

### Problem: Permission Denied

**Make bridge executable**:
```bash
chmod +x http_to_stdio_bridge.py
```

---

## Best Practices

### 1. Use stdio Servers for GitHub Copilot
- ✅ Direct integration (no bridge needed)
- ✅ Automatic process management
- ✅ No port conflicts
- ✅ Better error handling

### 2. Use HTTP Servers for Web/API Integration
- ✅ REST API clients
- ✅ Web applications
- ✅ Cross-language integration
- ✅ Load balancing

### 3. Development vs Production
**Development** (GitHub Copilot):
```json
{
  "command": "python",
  "args": ["./embed_mcp_server.py"]
}
```

**Production** (HTTP servers):
```bash
docker-compose up -d
# Exposes ports 8001, 8002, 8003
```

---

## GitHub Copilot Workspace Extension

If using **GitHub Copilot Workspace Extension**:

### Create `.vscode/mcp_servers.json` in your project:

```json
{
  "mcpServers": {
    "mcp-servers": {
      "command": "python",
      "args": ["${workspaceFolder}/embed_mcp_server.py"]
    }
  }
}
```

Then Copilot will automatically discover and use your tools!

---

## Testing Integration

### Test 1: Verify Server Discovery

In GitHub Copilot chat:
```
List all available MCP tools
```

Expected: Should show your 12 tools

### Test 2: Use a Tool

In GitHub Copilot chat:
```
Search for "customer API" using semantic search
```

Expected: Should call `semantic_search` tool and return results

### Test 3: Check Logs

**stdio server logs**:
```bash
# Copilot automatically captures stderr
# Check VS Code Output → MCP Servers
```

**HTTP server logs** (if using bridge):
```bash
tail -f /tmp/embed_http.log
tail -f /tmp/query_http.log
tail -f /tmp/tfnr_http.log
```

---

## Summary

### ✅ Your Servers ARE Pure MCP Servers
- All 6 servers implement MCP protocol correctly
- stdio servers: Direct GitHub Copilot integration
- HTTP servers: Web/API integration

### ✅ GitHub Copilot Integration Options

**Option 1: stdio Servers (Recommended)**
```json
{
  "command": "python",
  "args": ["./embed_mcp_server.py"]
}
```
✅ Works immediately  
✅ No additional setup  
✅ Automatic process management  

**Option 2: HTTP Servers with Bridge**
```json
{
  "command": "python",
  "args": ["./http_to_stdio_bridge.py", "http://localhost:8001"]
}
```
⚠️ Requires HTTP servers running  
⚠️ More complex setup  
✅ Can use existing HTTP infrastructure  

### 🎯 Recommendation
**Use stdio servers for GitHub Copilot** - they're already perfect for it!

---

**Last Updated**: May 1, 2026  
**Status**: Ready for GitHub Copilot Integration
