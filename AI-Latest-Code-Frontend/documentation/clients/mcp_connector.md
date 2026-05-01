# 🔌 MCP Connector

> **HTTP communication layer for MCP servers**

**File**: `clients/mcp_connector.py` (163 lines)

---

## 🎯 Overview

**MCP Connector** handles all HTTP communication with MCP servers (Embed, Query, TFNR). It implements the MCP protocol over HTTP, sending JSON-RPC requests and parsing responses.

### What It Does
- ✅ Connects to 3 MCP servers on ports 8001-8003
- ✅ Sends MCP protocol requests (JSON-RPC 2.0)
- ✅ Parses MCP responses (handles multiple formats)
- ✅ Health check endpoints
- ✅ Error handling and retries

---

## 🏗️ Architecture

```python
class MCPConnector:
    def __init__(self, embed_url, query_url, tfnr_url):
        self.servers = {
            'embed': {'url': 'http://localhost:8001/mcp'},
            'query': {'url': 'http://localhost:8002/mcp'},
            'tfnr': {'url': 'http://localhost:8003/mcp'}
        }
    
    def call_tool(self, server, tool_name, arguments)
    def get_tools(self, server)
    def health_check(self, server=None)
```

---

## 🔧 Key Methods

### Call Tool
```python
def call_tool(self, server: str, tool_name: str, arguments: Dict):
    """
    Call MCP tool via HTTP
    
    Args:
        server: 'embed', 'query', or 'tfnr'
        tool_name: Tool to call (e.g., 'semantic_search')
        arguments: Tool arguments as dict
    
    Returns:
        Tool result (parsed from MCP response)
    """
    # Build JSON-RPC request
    request = {
        "jsonrpc": "2.0",
        "id": self.request_id,
        "method": "tools/call",
        "params": {
            "name": tool_name,
            "arguments": arguments
        }
    }
    
    # POST to server
    response = requests.post(url, json=request)
    
    # Parse MCP response
    result = response.json()
    return result['result']['content'][0]['text']
```

---

## 💻 Usage Examples

### Basic Usage
```python
from clients.mcp_connector import MCPConnector

mcp = MCPConnector()

# Call embed server
result = mcp.call_tool('embed', 'list_documents', {})

# Call query server
result = mcp.call_tool('query', 'semantic_search', {
    'query': 'toll free number',
    'top_k': 5
})

# Call TFNR server
result = mcp.call_tool('tfnr', 'generate_api_request', {
    'query': 'get sessions',
    'auth_token': token
})
```

### Health Checks
```python
# Check all servers
health = mcp.health_check()
# {'embed': {'status': 'healthy'}, 'query': {...}, 'tfnr': {...}}

# Check specific server
status = mcp.health_check('embed')
```

---

## 📚 Related Documentation

- [Unified Client](unified_client.md) - Uses MCP Connector
- [System Overview](../architecture/system_overview.md) - Architecture
- [MCP Protocol](../architecture/mcp_protocol.md) - Protocol details

---

**Key Point**: MCP Connector handles the `/mcp` endpoint which expects MCP protocol JSON-RPC messages, not direct HTTP REST calls.
