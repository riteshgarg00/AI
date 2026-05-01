# 🔐 TFNR Server - HTTP

> **MCP server for TFNR API operations with smart discovery via HTTP**

**File**: `servers/tfnr_mcp_http.py` (1224 lines)  
**Protocol**: HTTP + JSON-RPC 2.0  
**Port**: 8003  
**Endpoint**: `/mcp`

---

## 📋 Table of Contents
- [Overview](#overview)
- [Architecture](#architecture)
- [Available Tools](#available-tools)
- [Smart Features](#smart-features)
- [API Reference](#api-reference)
- [Usage Examples](#usage-examples)

---

## 🎯 Overview

The **TFNR HTTP Server** is the most feature-rich MCP server, providing authenticated access to the TFNR API with **smart discovery** capabilities that allow natural language queries.

### What It Does
- ✅ TFNR authentication (login/logout)
- ✅ **Smart API discovery** from natural language
- ✅ **Smart request generation** (dry-run)
- ✅ **Smart execution** (discover + execute)
- ✅ Direct API calls (full control)
- ✅ Semantic search in API docs
- ✅ HTTP/JSON-RPC 2.0 protocol

### Smart Features 🎯
This server includes **AI-powered features** that make the TFNR API easier to use:

1. **Natural Language → API Discovery**: "get toll free number details" → finds `/tfns/{tfn}` endpoint
2. **Automatic Request Generation**: Builds complete JSON request from parameters
3. **Parameter Validation**: Smart type conversion and validation
4. **One-Step Execution**: Discover + validate + execute in one call

---

## 🏗️ Architecture

### Technology Stack
```
FastAPI (HTTP server)
    ↓
JSON-RPC 2.0 Protocol
    ↓
Tool Functions (8 tools total)
    ↓
EnhancedTFNRParameterProcessor (Smart features)
    ↓
SentenceTransformer (API discovery)
    ↓
TFNR API (actual execution)
```

### Smart Discovery Flow
```
1. User: "list all sessions"
2. Embed query → Search API docs
3. Find matching: GET /sessions
4. Extract parameters from docs
5. Validate user inputs
6. Build complete JSON request
7. Execute API call
8. Return result
```

---

## 🔧 Available Tools

### 1. **tfnr_login** 🔐
Authenticate with TFNR and get OAuth token

**Purpose**: Login and obtain auth token for API calls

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
  "expires_in": 3600,
  "username": "BROPRRIT"
}
```

---

### 2. **tfnr_logout** 🚪
End TFNR session

**Purpose**: Logout and invalidate token

**Parameters**:
- `auth_token` (string): Current auth token

**Returns**:
```json
{
  "success": true,
  "message": "Logout successful"
}
```

---

### 3. **tfnr_api_discover** 🔍
Discover TFNR API endpoint from natural language

**Purpose**: Find matching API endpoint

**Parameters**:
- `query` (string): Natural language description

**Returns**:
```json
{
  "endpoint": "/tfns/{tfn}",
  "method": "GET",
  "summary": "Get toll free number details",
  "parameters": [
    {
      "name": "tfn",
      "type": "string",
      "in": "path",
      "required": true
    }
  ],
  "confidence": 0.89
}
```

**Examples**:
- "get toll free number details" → `/tfns/{tfn}`
- "list all sessions" → `/sessions`
- "create new session" → `POST /sessions`

---

### 4. **generate_api_request** ⚙️ (Smart)
Generate API request JSON without executing

**Purpose**: Dry-run mode - see what will be sent before execution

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
    "endpoint": "/tfns/{tfn}",
    "method": "GET",
    "summary": "Get TFN details"
  },
  "request_details": {
    "url": "https://e2e1-admin-api-tfnregistry.tfnregistrypoc.com/v3/ip/admin/tfns/8001234567",
    "method": "GET",
    "headers": {
      "Authorization": "Bearer ...",
      "Accept": "application/vnd.somos.tfnr+json;version=3.10"
    },
    "path_params": {"tfn": "8001234567"},
    "query_params": {},
    "body": null
  },
  "validation": {
    "status": "valid",
    "warnings": []
  }
}
```

**Use Case**: Preview API call before executing

---

### 5. **execute_api_call** 🚀 (Smart + Execute)
Discover API, validate, and execute in one step

**Purpose**: Natural language → API execution

**Parameters**:
- `query` (string): Natural language query
- `user_inputs` (dict): Parameter values
- `auth_token` (string): Auth token
- `roid` (string, optional): ROID
- `accept_version` (string): API version (default: "3.10")
- `debug_mode` (bool): Show request details (default: false)

**Returns**:
```json
{
  "success": true,
  "api_used": "/tfns/{tfn}",
  "method": "GET",
  "response": {
    "tfn": "8001234567",
    "status": "ACTIVE",
    "effectiveDate": "2024-01-15",
    ...
  },
  "debug_info": {
    "discovery_confidence": 0.92,
    "parameters_validated": true,
    "request_url": "...",
    "response_time_ms": 245
  }
}
```

**Use Case**: One-step API execution from natural language

---

### 6. **tfnr_api_call** 📞 (Direct)
Execute API call with full control (no discovery)

**Purpose**: Direct API execution when you know exact endpoint

**Parameters**:
- `endpoint` (string): API endpoint (e.g., "/sessions")
- `method` (string): HTTP method
- `auth_token` (string): Auth token
- `path_params` (dict, optional): Path parameters
- `query_params` (dict, optional): Query parameters
- `headers` (dict, optional): Custom headers
- `body` (dict, optional): Request body
- `roid` (string, optional): ROID
- `accept_version` (string): API version

**Returns**:
```json
{
  "success": true,
  "response": { ... },
  "status_code": 200
}
```

**Use Case**: When you need full control or already know the endpoint

---

### 7. **semantic_search** 🔍
Search API documentation

**Purpose**: Find relevant API documentation

**Parameters**:
- `query` (string): Search query
- `top_k` (int): Number of results (default: 5)

**Returns**:
```json
{
  "results": [
    {
      "text": "GET /tfns/{tfn} - Retrieve details...",
      "endpoint": "/tfns/{tfn}",
      "distance": 0.234
    }
  ]
}
```

---

### 8. **list_tfnr_apis** 📋
List all available TFNR API endpoints

**Purpose**: Get overview of available APIs

**Parameters**: None

**Returns**:
```json
{
  "total_endpoints": 45,
  "endpoints": [
    {
      "endpoint": "/tfns/{tfn}",
      "method": "GET",
      "summary": "Get TFN details"
    },
    {
      "endpoint": "/sessions",
      "method": "GET",
      "summary": "List sessions"
    }
  ]
}
```

---

## 🎯 Smart Features Explained

### What Makes This "Smart"?

**Traditional API Usage**:
```json
// User must know:
- Exact endpoint: "/tfns/{tfn}"
- Exact method: "GET"
- Parameter names: "tfn"
- Parameter types: string
- Required headers
- API version
```

**Smart API Usage**:
```json
// User only provides:
{
  "query": "get toll free number details",
  "user_inputs": {"tfn": "8001234567"},
  "auth_token": "..."
}

// Server figures out everything else!
```

### How Smart Discovery Works

1. **Semantic Search**: Embed user query, search API documentation
2. **Best Match**: Find API with highest similarity score
3. **Parameter Extraction**: Extract parameter requirements from OpenAPI spec
4. **Validation**: Check user inputs against requirements
5. **Type Conversion**: Auto-convert types (string → int, etc.)
6. **Request Building**: Construct complete HTTP request
7. **Execution**: Make API call with proper headers/auth

### Smart Type Conversion

```python
# User provides: "8001234567"
# API expects: string ✅ (no conversion needed)

# User provides: "5"
# API expects: integer ✅ (auto-converts to 5)

# User provides: "true"
# API expects: boolean ✅ (auto-converts to true)

# User provides: invalid value
# Result: ❌ Validation error with helpful message
```

---

## 💻 Usage Examples

### Start Server
```bash
# Default port (8003)
python servers/tfnr_mcp_http.py

# Custom port
python servers/tfnr_mcp_http.py --port 8007
```

### Example 1: Login
```bash
curl -X POST http://localhost:8003/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "tfnr_login",
      "arguments": {
        "username": "BROPRRIT",
        "password": "your_password"
      }
    }
  }'
```

### Example 2: Smart Discovery
```bash
curl -X POST http://localhost:8003/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/call",
    "params": {
      "name": "tfnr_api_discover",
      "arguments": {
        "query": "list all sessions"
      }
    }
  }'
```

### Example 3: Generate Request (Dry-Run)
```bash
curl -X POST http://localhost:8003/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
      "name": "generate_api_request",
      "arguments": {
        "query": "get toll free number details",
        "user_inputs": {"tfn": "8001234567"},
        "auth_token": "your_token_here"
      }
    }
  }'
```

### Example 4: Execute API Call (Smart)
```bash
curl -X POST http://localhost:8003/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 4,
    "method": "tools/call",
    "params": {
      "name": "execute_api_call",
      "arguments": {
        "query": "list all sessions",
        "user_inputs": {},
        "auth_token": "your_token_here",
        "debug_mode": true
      }
    }
  }'
```

### Example 5: Direct API Call
```bash
curl -X POST http://localhost:8003/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 5,
    "method": "tools/call",
    "params": {
      "name": "tfnr_api_call",
      "arguments": {
        "endpoint": "/sessions",
        "method": "GET",
        "auth_token": "your_token_here"
      }
    }
  }'
```

### Python Client
```python
import requests

class TFNRClient:
    def __init__(self):
        self.base_url = "http://localhost:8003/mcp"
        self.token = None
    
    def login(self, username, password):
        response = requests.post(self.base_url, json={
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "tfnr_login",
                "arguments": {"username": username, "password": password}
            }
        })
        result = response.json()
        self.token = result['result']['content'][0]['text']['token']
        return self.token
    
    def execute_smart(self, query, user_inputs):
        response = requests.post(self.base_url, json={
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": "execute_api_call",
                "arguments": {
                    "query": query,
                    "user_inputs": user_inputs,
                    "auth_token": self.token
                }
            }
        })
        return response.json()

# Use it
client = TFNRClient()
client.login("BROPRRIT", "password")
result = client.execute_smart("list all sessions", {})
print(result)
```

---

## 🎯 When to Use Which Tool?

### Use **execute_api_call** when:
- ✅ You want easy, natural language interface
- ✅ You don't know exact endpoint
- ✅ You want smart validation
- ✅ One-step execution

**Example**: "Get toll free number details" with TFN value

### Use **generate_api_request** when:
- ✅ You want to see request before executing
- ✅ Debugging or learning
- ✅ Preview mode

**Example**: Check what API will be called

### Use **tfnr_api_call** when:
- ✅ You know exact endpoint
- ✅ Need full control
- ✅ Performance critical (no discovery overhead)
- ✅ Custom headers/parameters

**Example**: Direct call to `/sessions` with specific filters

---

## 🔗 Integration

### Used By
- **MCP Connector** (clients/mcp_connector.py)
- **Unified Client** (clients/unified_client.py)
- **Web Gateway** (clients/web_gateway.py)
- **CLI Interface** (cli_interface.py)

### Uses
- **TFNR Authenticator** (core/tfnr_authenticator.py): OAuth2
- **Database Client** (core/db_client.py): API docs storage
- **SentenceTransformer**: Semantic search for discovery

### Companion Server
- **TFNR stdio** (tfnr_mcp_server.py): Same functionality, stdio protocol

---

## 🚨 Common Issues

### Issue 1: Authentication Failed
```
Error: Invalid credentials

Solution:
1. Check username/password
2. Verify TFNR API is accessible
3. Check network connectivity
```

### Issue 2: API Discovery Returns Wrong Endpoint
```
Problem: Low confidence score (<0.6)

Solution:
1. Be more specific in query
2. Include key terms from API name
3. Use tfnr_api_discover to check match
4. Fall back to tfnr_api_call (direct)
```

### Issue 3: Parameter Validation Error
```
Error: Required parameter missing

Solution:
1. Use generate_api_request to see required params
2. Check user_inputs dictionary
3. Verify parameter names match
```

---

## 📚 Related Documentation

- [TFNR Server - stdio](tfnr_mcp_server.md) - stdio version
- [TFNR Authenticator](../core/tfnr_authenticator.md) - OAuth2
- [API Testing Guide](../usage/api_testing.md) - Testing examples

---

## 📊 Quick Reference

### Start Server
```bash
python servers/tfnr_mcp_http.py
```

### Endpoint
```
POST http://localhost:8003/mcp
```

### Tools Summary
| Tool | Purpose | Smart? |
|------|---------|--------|
| tfnr_login | Authenticate | - |
| tfnr_logout | End session | - |
| tfnr_api_discover | Find endpoint | ✅ Yes |
| generate_api_request | Preview request | ✅ Yes |
| execute_api_call | Execute smart | ✅ Yes |
| tfnr_api_call | Execute direct | No |
| semantic_search | Search docs | - |
| list_tfnr_apis | List all APIs | - |

---

**Status**: Production Ready ✅  
**Port**: 8003  
**Protocol**: HTTP + JSON-RPC 2.0  
**Smart Features**: ✅ Enabled
