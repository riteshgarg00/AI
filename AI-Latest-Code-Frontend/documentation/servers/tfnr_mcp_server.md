# 🔐 TFNR Server - stdio

> **MCP server for TFNR API operations with smart discovery via stdio**

**File**: `servers/tfnr_mcp_server.py` (1051 lines)  
**Protocol**: stdio (JSON-RPC over stdin/stdout)  
**Transport**: FastMCP  
**For**: GitHub Copilot integration

---

## 📋 Table of Contents
- [Overview](#overview)
- [Architecture](#architecture)
- [Available Tools](#available-tools)
- [Configuration](#configuration)
- [Usage Examples](#usage-examples)
- [Smart Features](#smart-features)

---

## 🎯 Overview

The **TFNR stdio Server** provides the same powerful TFNR API capabilities as the HTTP version, but through stdio protocol for GitHub Copilot integration. It includes all smart discovery features.

### What It Does
- ✅ TFNR authentication via Copilot
- ✅ **Smart API discovery** from natural language
- ✅ **Smart request generation** (dry-run)
- ✅ **Smart execution** (discover + execute)
- ✅ Direct API calls
- ✅ Semantic search in API docs
- ✅ stdio/JSON-RPC protocol for Copilot

### Smart Features via Copilot 🎯
Ask Copilot natural language questions, it uses smart discovery to figure out the API:

```
@tfnr-server List all TFNR sessions
→ Discovers GET /sessions
→ Executes API call
→ Returns results
```

---

## 🏗️ Architecture

### Technology Stack
```
FastMCP (stdio server)
    ↓
JSON-RPC over stdin/stdout
    ↓
Tool Functions (@mcp.tool decorators)
    ↓
EnhancedTFNRParameterProcessor (Smart features)
    ↓
SentenceTransformer (API discovery)
    ↓
TFNR API (actual execution)
```

### Copilot Integration Flow
```
GitHub Copilot Chat
    ↓ (stdin)
"List all sessions"
    ↓
TFNR stdio Server
    ↓
Smart Discovery → GET /sessions
    ↓
Parameter Validation
    ↓
API Execution
    ↓ (stdout)
Results to Copilot
    ↑
Displayed to user
```

---

## 🔧 Available Tools

### 1. **tfnr_login** 🔐
Authenticate with TFNR

**Purpose**: Login and get OAuth token

**Parameters**:
- `username` (string): TFNR username
- `password` (string): TFNR password
- `roid` (string, optional): ROID value

**Returns**:
```json
{
  "success": true,
  "message": "Login successful",
  "token": "eyJhbGc...",
  "expires_in": 3600
}
```

---

### 2. **tfnr_logout** 🚪
End TFNR session

**Parameters**:
- `auth_token` (string): Current token

**Returns**:
```json
{
  "success": true,
  "message": "Logout successful"
}
```

---

### 3. **tfnr_api_discover** 🔍
Discover API from natural language

**Purpose**: Find matching endpoint

**Parameters**:
- `query` (string): Natural language query

**Returns**:
```json
{
  "endpoint": "/tfns/{tfn}",
  "method": "GET",
  "summary": "Get TFN details",
  "confidence": 0.89
}
```

---

### 4. **generate_api_request** ⚙️ (Smart)
Generate API request without executing

**Purpose**: Preview API call (dry-run)

**Parameters**:
- `query` (string): Natural language query
- `user_inputs` (dict): Parameter values
- `auth_token` (string): Auth token
- `roid` (string, optional): ROID
- `accept_version` (string): API version (default: "3.10")

**Returns**:
```json
{
  "api_info": {
    "endpoint": "/sessions",
    "method": "GET"
  },
  "request_details": {
    "url": "https://...",
    "headers": {...},
    "method": "GET"
  },
  "validation": {
    "status": "valid"
  }
}
```

---

### 5. **execute_api_call** 🚀 (Smart + Execute)
Discover and execute API in one step

**Purpose**: Natural language → API execution

**Parameters**:
- `query` (string): Natural language query
- `user_inputs` (dict): Parameter values
- `auth_token` (string): Auth token
- `roid` (string, optional): ROID
- `accept_version` (string): API version
- `debug_mode` (bool): Show details (default: false)

**Returns**:
```json
{
  "success": true,
  "api_used": "/sessions",
  "method": "GET",
  "response": [...],
  "debug_info": {
    "discovery_confidence": 0.92,
    "parameters_validated": true
  }
}
```

---

### 6. **tfnr_api_call** 📞 (Direct)
Execute API with full control

**Purpose**: Direct execution (no discovery)

**Parameters**:
- `endpoint` (string): API endpoint
- `method` (string): HTTP method
- `auth_token` (string): Auth token
- `path_params` (dict, optional): Path parameters
- `query_params` (dict, optional): Query parameters
- `body` (dict, optional): Request body
- `roid` (string, optional): ROID

**Returns**:
```json
{
  "success": true,
  "response": {...},
  "status_code": 200
}
```

---

### 7. **semantic_search** 🔍
Search API documentation

**Parameters**:
- `query` (string): Search query
- `top_k` (int): Results count (default: 5)

**Returns**: Array of matching API docs

---

### 8. **list_tfnr_apis** 📋
List all TFNR APIs

**Parameters**: None

**Returns**: List of all available endpoints

---

## ⚙️ Configuration

### MCP Server Configuration
Add to `.vscode/settings.json` or MCP config:

```json
{
  "mcpServers": {
    "tfnr-server": {
      "command": "python",
      "args": [
        "/home/rgarg.ctr/MCPClientServer/MCPClientServer/servers/tfnr_mcp_server.py"
      ],
      "description": "TFNR API Server with Smart Discovery"
    }
  }
}
```

### Path Configuration
Auto-configured:

```python
import sys
from pathlib import Path

# Add parent directory for imports
sys.path.insert(0, str(Path(__file__).parent.parent))
```

---

## 💻 Usage Examples

### GitHub Copilot Chat

**Login**:
```
@tfnr-server Login to TFNR with username BROPRRIT
```

**Smart API Call**:
```
@tfnr-server Get details for toll free number 8001234567
```

**List Sessions**:
```
@tfnr-server List all TFNR sessions
```

**Discover API**:
```
@tfnr-server What API endpoint would I use to search toll free numbers?
```

**Preview Request**:
```
@tfnr-server Show me the API request for listing sessions without executing it
```

### Direct stdio Testing
```bash
# Start server
python servers/tfnr_mcp_server.py

# Send request
echo '{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "tfnr_login",
    "arguments": {
      "username": "BROPRRIT",
      "password": "password"
    }
  }
}' | python servers/tfnr_mcp_server.py
```

### Python stdio Client
```python
import subprocess
import json

def call_tfnr_tool(tool_name, arguments):
    process = subprocess.Popen(
        ['python', 'servers/tfnr_mcp_server.py'],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": tool_name,
            "arguments": arguments
        }
    }
    
    stdout, _ = process.communicate(
        input=json.dumps(request).encode()
    )
    
    return json.loads(stdout)

# Login
result = call_tfnr_tool("tfnr_login", {
    "username": "BROPRRIT",
    "password": "password"
})
token = result['token']

# Execute smart API call
result = call_tfnr_tool("execute_api_call", {
    "query": "list all sessions",
    "user_inputs": {},
    "auth_token": token
})
print(result)
```

---

## 🎯 Smart Features Explained

### How Copilot Uses Smart Discovery

**Traditional Way**:
```
User: "I need to call GET /sessions endpoint"
Copilot: [Calls tfnr_api_call with exact endpoint]
```

**Smart Way**:
```
User: "List all TFNR sessions"
Copilot: [Calls execute_api_call]
Server: [Discovers GET /sessions automatically]
Result: Sessions data returned
```

### Example Copilot Interactions

**Example 1: Natural Question**
```
User: @tfnr-server How do I get details for a toll free number?
Copilot: [Uses tfnr_api_discover]
Result: "Use GET /tfns/{tfn} endpoint"
```

**Example 2: Execute with Parameters**
```
User: @tfnr-server Get toll free number 8001234567 details
Copilot: [Uses execute_api_call]
Server: [Discovers GET /tfns/{tfn}]
Server: [Fills tfn=8001234567]
Server: [Executes API]
Result: TFN details returned
```

**Example 3: Preview Before Execute**
```
User: @tfnr-server Show me what API call would list sessions
Copilot: [Uses generate_api_request]
Result: {
  "endpoint": "/sessions",
  "method": "GET",
  "url": "https://..."
}
```

---

## 🔄 Tool Comparison: HTTP vs stdio

| Feature | HTTP Server | stdio Server |
|---------|------------|--------------|
| **Protocol** | HTTP/JSON-RPC | stdio/JSON-RPC |
| **Port** | 8003 | N/A |
| **Transport** | FastAPI | FastMCP |
| **Tools** | ✅ 8 tools | ✅ 8 tools |
| **Smart Discovery** | ✅ Yes | ✅ Yes |
| **Logic** | ✅ Identical | ✅ Identical |
| **Use Case** | Web/API clients | Copilot/CLI |

**Both servers share**:
- Same smart discovery algorithm
- Same parameter validation
- Same API execution logic
- Same authentication flow
- Same error handling

---

## 🎨 Copilot Integration Examples

### Example 1: Complete Workflow
```
User: @tfnr-server Login as BROPRRIT
Copilot: [Calls tfnr_login]
Result: ✅ Logged in, token saved

User: @tfnr-server List all sessions
Copilot: [Calls execute_api_call with saved token]
Result: [Session list displayed]

User: @tfnr-server Logout
Copilot: [Calls tfnr_logout]
Result: ✅ Logged out
```

### Example 2: Discovery Workflow
```
User: @tfnr-server What API finds toll free numbers?
Copilot: [Calls tfnr_api_discover]
Result: GET /tfns endpoint

User: @tfnr-server Search for toll free numbers with status ACTIVE
Copilot: [Calls execute_api_call]
Server: [Discovers GET /tfns with filter]
Result: List of active TFNs
```

### Example 3: Debug Workflow
```
User: @tfnr-server Preview the API call for listing sessions
Copilot: [Calls generate_api_request]
Result: Shows complete request JSON

User: @tfnr-server Now execute it
Copilot: [Calls execute_api_call]
Result: Actual session data
```

---

## 🔗 Integration Points

### Used By
- **GitHub Copilot**: Chat interface
- **VS Code Extensions**: MCP clients
- **CLI Tools**: stdio communication
- **Test Suites**: stdio protocol tests

### Uses
- **TFNR Authenticator** (core/tfnr_authenticator.py): OAuth2
- **Database Client** (core/db_client.py): API docs
- **SentenceTransformer**: Semantic search

### Companion Servers
- **TFNR HTTP** (tfnr_mcp_http.py): HTTP version
- **Query stdio** (query_mcp_server.py): Search
- **Embed stdio** (embed_mcp_server.py): Docs

---

## 🎯 Best Practices

### 1. Use Smart Features
```
✅ "List all sessions"
✅ "Get TFN details for 8001234567"
✅ "Search toll free numbers"

❌ Don't specify exact endpoints unless needed
```

### 2. Check Discovery Confidence
```
@tfnr-server Discover API for "fuzzy query"
# If confidence < 0.6, rephrase query
```

### 3. Preview Before Execute
```
# For important operations
@tfnr-server Preview request for creating session

# Review, then execute
@tfnr-server Execute it
```

---

## 🚨 Common Issues

### Issue 1: Server Not Found
```
Error: Server not available

Solution:
1. Check mcp_servers.json config
2. Verify absolute path to .py file
3. Reload VS Code window
4. Check Copilot logs
```

### Issue 2: Import Errors
```
Error: ModuleNotFoundError

Solution:
- sys.path.insert at top ✅
- Check core/ directory exists
- Verify Python path
```

### Issue 3: Low Discovery Confidence
```
Problem: Wrong API selected

Solution:
1. Be more specific
2. Include key terms
3. Use tfnr_api_discover to verify
4. Fall back to tfnr_api_call
```

---

## 📚 Related Documentation

- [TFNR Server - HTTP](tfnr_mcp_http.md) - HTTP version
- [TFNR Authenticator](../core/tfnr_authenticator.md) - OAuth2
- [MCP Configuration](../config/mcp_servers_json.md) - Copilot setup
- [API Testing](../usage/api_testing.md) - Testing guide

---

## 📊 Quick Reference

### Tool Decorators
```python
@mcp.tool()
def tfnr_login(username, password, roid=None):
    """Authenticate"""

@mcp.tool()
def execute_api_call(query, user_inputs, auth_token, ...):
    """Smart execution"""

@mcp.tool()
def generate_api_request(query, user_inputs, auth_token, ...):
    """Dry-run preview"""

@mcp.tool()
def tfnr_api_call(endpoint, method, auth_token, ...):
    """Direct call"""
```

### Configuration
```json
{
  "mcpServers": {
    "tfnr-server": {
      "command": "python",
      "args": ["<path>/tfnr_mcp_server.py"]
    }
  }
}
```

### Copilot Usage
```
@tfnr-server [your TFNR request]
```

### Tools Summary
- **Login/Logout**: Authentication
- **Smart Tools**: execute_api_call, generate_api_request
- **Direct Tool**: tfnr_api_call
- **Discovery**: tfnr_api_discover, semantic_search
- **List**: list_tfnr_apis

---

**Status**: Production Ready ✅  
**Protocol**: stdio (JSON-RPC)  
**Transport**: FastMCP  
**Smart Features**: ✅ Enabled  
**For**: GitHub Copilot
