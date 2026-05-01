# 🧪 API Testing Guide

> **Complete guide to testing TFNR APIs with prompts and expected responses**

---

## 📋 Table of Contents
- [Overview](#overview)
- [Testing Tools](#testing-tools)
- [Smart Features Testing](#smart-features-testing)
- [Direct API Testing](#direct-api-testing)
- [Prompt Examples](#prompt-examples)
- [Expected Responses](#expected-responses)
- [Testing Workflows](#testing-workflows)

---

## 🎯 Overview

This guide shows you **exactly what to say** and **what you'll get back** when testing the TFNR MCP System's smart API features.

### Two Ways to Test

**1. Smart Mode** (Natural Language)
```
Input: "Get toll free number details for 8001234567"
Output: Discovers API, validates params, shows request, executes
```

**2. Direct Mode** (Full JSON)
```
Input: Full endpoint + method + parameters
Output: Direct execution, no discovery
```

---

## 🛠️ Testing Tools

### CLI Interface
```bash
python cli_interface.py

# Then type commands:
> login
> chat get toll free number details for 8001234567
> call tfnr generate_api_request "query" "search sessions"
```

### Web Interface
```bash
python clients/web_gateway.py --port 5000
# Open browser: http://localhost:5000
# Login, then use chat interface
```

### GitHub Copilot
```
Open VS Code Copilot Chat

@tfnr-server login as BROPRRIT
@tfnr-server search for session APIs
@tfnr-server generate API request to list my sessions
```

### HTTP Direct (curl/Postman)
```bash
curl -X POST http://localhost:8003/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "execute_api_call",
      "arguments": {
        "query": "get toll free number details",
        "user_inputs": {"tfn": "8001234567"},
        "auth_token": "..."
      }
    }
  }'
```

---

## 🧠 Smart Features Testing

### 1. API Discovery
**What it does**: Finds matching API endpoint from natural language

**Prompt**:
```
"Find APIs for toll free number search"
```

**MCP Tool**:
```python
call_tool('tfnr', 'tfnr_api_discover', {
    'query': 'toll free number search'
})
```

**Expected Response**:
```json
{
  "query": "toll free number search",
  "results": [
    {
      "endpoint": "/num/tfn/specific",
      "method": "PUT",
      "summary": "Search Specific Number(s)",
      "similarity": 0.335
    },
    {
      "endpoint": "/num/tfn/wildcard",
      "method": "PUT",
      "summary": "Search Wildcard Number(s)",
      "similarity": 0.298
    },
    {
      "endpoint": "/num/trq",
      "method": "GET",
      "summary": "Query Toll-Free Number Requests",
      "similarity": 0.287
    }
  ],
  "total_apis_searched": 156
}
```

**What to test**:
- ✅ Returns multiple matching APIs
- ✅ Sorted by similarity (best match first)
- ✅ Includes endpoint, method, summary
- ✅ Shows total APIs searched

---

### 2. Smart Request Generation
**What it does**: Generates API request from natural language (dry-run, no execution)

**Prompt**:
```
"Generate request to get toll free number details for 8001234567"
```

**MCP Tool**:
```python
call_tool('tfnr', 'generate_api_request', {
    'query': 'get toll free number details',
    'user_inputs': {'tfn': '8001234567'},
    'auth_token': '<your_token>'
})
```

**Expected Response**:
```json
{
  "success": true,
  "dry_run": true,
  "request_details": {
    "method": "PUT",
    "url": "https://e2e1-admin-api-tfnregistry.tfnregistrypoc.com/v3/ip/admin/num/tfn/specific",
    "headers": {
      "Authorization": "Bearer abc123...",
      "Accept-Version": "3.10",
      "Content-Type": "application/json"
    },
    "body": {
      "queryDtls": {
        "tfnList": ["8001234567"]
      }
    }
  },
  "api_discovered": {
    "endpoint": "/num/tfn/specific",
    "method": "PUT",
    "summary": "Search Specific Number(s)"
  },
  "debug_info": {
    "api_details": {
      "parameters": {
        "body": {
          "queryDtls": {
            "type": "object",
            "properties": {
              "tfnList": {
                "type": "array",
                "items": {"type": "string"}
              }
            }
          }
        }
      }
    },
    "parameter_mapping": {
      "tfn → queryDtls.tfnList[0]": "8001234567"
    }
  }
}
```

**What to test**:
- ✅ `dry_run: true` (not executed)
- ✅ Complete request details (method, URL, headers, body)
- ✅ Shows which API was discovered
- ✅ Debug info shows parameter mapping
- ✅ Validates parameter types

---

### 3. Smart Execution
**What it does**: Discovers API + validates + executes in one step

**Prompt**:
```
"Get toll free number details for 8001234567"
```

**MCP Tool**:
```python
call_tool('tfnr', 'execute_api_call', {
    'query': 'get toll free number details',
    'user_inputs': {'tfn': '8001234567'},
    'auth_token': '<your_token>',
    'debug_mode': true
})
```

**Expected Response (Success)**:
```json
{
  "success": true,
  "status_code": 200,
  "response": {
    "respOrgList": [
      {
        "entity": "SOMOS",
        "respOrgId": "RO123",
        "tfnList": [
          {
            "tfn": "8001234567",
            "status": "ACTIVE",
            "createDate": "2024-01-01"
          }
        ]
      }
    ]
  },
  "request_details": {
    "url": "https://e2e1-admin-api-tfnregistry.tfnregistrypoc.com/v3/ip/admin/num/tfn/specific",
    "method": "PUT",
    "endpoint": "/num/tfn/specific"
  },
  "api_discovered": {
    "endpoint": "/num/tfn/specific",
    "method": "PUT",
    "summary": "Search Specific Number(s)"
  },
  "debug_info": {
    "api_details": {...},
    "parameter_mapping": {...},
    "validation_results": {...}
  }
}
```

**Expected Response (Validation Error)**:
```json
{
  "success": false,
  "error": "Parameter validation failed",
  "validation_errors": [
    "Required parameter 'tfn' is missing",
    "Parameter 'limit' must be integer, got string"
  ],
  "api_discovered": {...},
  "debug_info": {...}
}
```

**What to test**:
- ✅ Actually executes API call
- ✅ Returns real TFNR response
- ✅ Includes request details
- ✅ Shows which API was discovered
- ✅ Validates parameters before execution
- ✅ Returns helpful error messages

---

## 📞 Direct API Testing

### Direct Call (No Discovery)
**What it does**: Execute API call with explicit endpoint/method

**Prompt**: (Not natural language, use tool directly)

**MCP Tool**:
```python
call_tool('tfnr', 'tfnr_api_call', {
    'endpoint': '/sec/usr',
    'method': 'GET',
    'auth_token': '<your_token>',
    'query_params': {'limit': 10}
})
```

**Expected Response**:
```json
{
  "success": true,
  "status_code": 200,
  "response": {
    "usrList": [
      {
        "usrName": "USER001",
        "status": "ACTIVE"
      }
    ]
  },
  "request_details": {
    "url": "https://e2e1-admin-api-tfnregistry.tfnregistrypoc.com/v3/ip/admin/sec/usr?limit=10",
    "method": "GET",
    "endpoint": "/sec/usr"
  }
}
```

**What to test**:
- ✅ No API discovery (you specify endpoint)
- ✅ Faster (skips discovery)
- ✅ Still validates parameters
- ✅ Returns actual response

---

## 💬 Prompt Examples with Expected Outputs

### Example 1: Search Sessions
**User Input**:
```
"Show me all my active sessions"
```

**What Happens**:
1. API Discovery: `/sec/usr/sessions` (GET)
2. Parameter Mapping: None needed
3. Execution: Calls GET /sec/usr/sessions

**Response**:
```json
{
  "success": true,
  "response": {
    "sessionList": [
      {
        "sessionId": "sess_123",
        "usrName": "BROPRRIT",
        "loginTime": "2024-05-01T10:00:00",
        "status": "ACTIVE"
      }
    ]
  }
}
```

---

### Example 2: Get Number Details
**User Input**:
```
"Get details for toll free number 8001234567"
```

**What Happens**:
1. API Discovery: `/num/tfn/specific` (PUT)
2. Parameter Mapping: `tfn → queryDtls.tfnList[0]`
3. Validation: Check tfn format
4. Execution: PUT /num/tfn/specific

**Response**:
```json
{
  "success": true,
  "response": {
    "respOrgList": [{
      "tfnList": [{
        "tfn": "8001234567",
        "status": "ACTIVE",
        "effectiveDate": "2024-01-01"
      }]
    }]
  }
}
```

---

### Example 3: Search with Parameters
**User Input**:
```
"Search toll free numbers starting with 800123"
```

**What Happens**:
1. API Discovery: `/num/tfn/wildcard` (PUT)
2. Parameter Mapping: `800123* → queryDtls.tfnWildCardSrch`
3. Execution: PUT /num/tfn/wildcard

**Response**:
```json
{
  "success": true,
  "response": {
    "respOrgList": [{
      "tfnList": [
        {"tfn": "8001230000"},
        {"tfn": "8001231111"},
        {"tfn": "8001234567"}
      ]
    }]
  }
}
```

---

### Example 4: List Requests
**User Input**:
```
"Show my toll free number requests"
```

**What Happens**:
1. API Discovery: `/num/trq` (GET)
2. Parameter Mapping: None
3. Execution: GET /num/trq

**Response**:
```json
{
  "success": true,
  "response": {
    "trqList": [
      {
        "trqId": "TRQ001",
        "tfn": "8001234567",
        "status": "PENDING"
      }
    ]
  }
}
```

---

### Example 5: Error Handling
**User Input**:
```
"Get number details"  // Missing required parameter
```

**What Happens**:
1. API Discovery: `/num/tfn/specific` (PUT)
2. Parameter Validation: FAIL (missing tfn)
3. Execution: BLOCKED

**Response**:
```json
{
  "success": false,
  "error": "Parameter validation failed",
  "validation_errors": [
    "Required parameter 'tfn' is missing. Please provide toll free number."
  ],
  "api_discovered": {
    "endpoint": "/num/tfn/specific",
    "method": "PUT",
    "summary": "Search Specific Number(s)"
  },
  "debug_info": {
    "required_parameters": ["tfn"],
    "provided_parameters": []
  }
}
```

---

## 🔄 Testing Workflows

### Complete Testing Flow

#### 1. Authentication
```python
# Login
auth.login_with_username_password("BROPRRIT", "password")
token = auth.get_auth_token()
```

#### 2. API Discovery
```python
# Find relevant APIs
result = call_tool('tfnr', 'tfnr_api_discover', {
    'query': 'session management'
})
# Returns: List of session-related APIs
```

#### 3. Generate Request (Dry Run)
```python
# See what request would be made
result = call_tool('tfnr', 'generate_api_request', {
    'query': 'list sessions',
    'user_inputs': {},
    'auth_token': token
})
# Returns: Complete request details, NOT executed
```

#### 4. Execute Request
```python
# Actually execute
result = call_tool('tfnr', 'execute_api_call', {
    'query': 'list sessions',
    'user_inputs': {},
    'auth_token': token,
    'debug_mode': True
})
# Returns: Real API response
```

#### 5. Logout
```python
auth.logout()
```

---

### Semantic Search Testing
```python
# Search documentation
result = call_tool('query', 'semantic_search', {
    'query': 'toll free number search API',
    'top_k': 5
})

# Expected response:
[
  {
    "text": "Search Specific Number(s). This API allows...",
    "path": "docs/TFNR_APIs_Admin.json",
    "chunk_id": 42,
    "distance": 0.234
  },
  ...
]
```

---

### Document Management Testing
```python
# List indexed documents
result = call_tool('embed', 'list_documents', {})

# Expected response:
{
  "files": [
    {"path": "docs/TFNR_APIs_Admin.json", "chunks": 503},
    {"path": "README.md", "chunks": 12}
  ],
  "total_chunks": 515
}

# Add new document
result = call_tool('embed', 'add_document', {
    'path': '/path/to/doc.txt',
    'content': 'Document content...'
})
```

---

## 🎯 Test Cases

### Positive Test Cases
1. ✅ Valid single parameter
2. ✅ Multiple parameters
3. ✅ Optional parameters
4. ✅ Array parameters
5. ✅ Nested object parameters
6. ✅ GET with query params
7. ✅ POST with body
8. ✅ PUT with body

### Negative Test Cases
1. ❌ Missing required parameter
2. ❌ Invalid parameter type
3. ❌ Invalid parameter value
4. ❌ Expired auth token
5. ❌ Invalid endpoint
6. ❌ Network timeout
7. ❌ API rate limit
8. ❌ Invalid JSON

---

## 📊 Comparison: Smart vs Direct

| Feature | Smart Mode | Direct Mode |
|---------|-----------|-------------|
| **Input** | Natural language | Full endpoint + method |
| **Discovery** | Automatic | Manual |
| **Validation** | Automatic | Automatic |
| **Speed** | Slower (discovery) | Faster |
| **Use Case** | Exploration | Production |
| **User Friendly** | ✅ Easy | ❌ Complex |
| **Precision** | 🟨 May not match | ✅ Exact |

---

## 🔗 Related Documentation

- [Smart Features](../architecture/smart_features.md) - How it works
- [TFNR Server](../servers/tfnr_mcp_http.md) - Implementation
- [CLI Usage](cli_usage.md) - Using CLI interface
- [Copilot Integration](copilot_integration.md) - Using with Copilot

---

**Pro Tip**: Always use `debug_mode: true` when testing to see detailed parameter mapping and validation info!
