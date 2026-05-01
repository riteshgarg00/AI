# 📄 Embed Server - stdio

> **MCP server for document embedding operations via stdio protocol**

**File**: `servers/embed_mcp_server.py` (183 lines)  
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
- [Integration](#integration)

---

## 🎯 Overview

The **Embed stdio Server** is the stdio protocol version of the Embed HTTP Server, designed specifically for GitHub Copilot integration. It provides the same document embedding functionality through stdin/stdout communication.

### What It Does
- ✅ Reads documents (PDF, DOCX, TXT, JSON)
- ✅ Chunks text intelligently (500 words, 50 overlap)
- ✅ Generates embeddings (all-MiniLM-L6-v2)
- ✅ Stores in ChromaDB
- ✅ stdio/JSON-RPC protocol for Copilot
- ✅ Same tools as HTTP version

### What It Does NOT Do
- ❌ No HTTP endpoints (see embed_mcp_http.py)
- ❌ No semantic search (see Query Server)
- ❌ No TFNR API operations (see TFNR Server)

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
SentenceTransformer (all-MiniLM-L6-v2)
    ↓
ChromaDB (vector storage)
```

### Communication Flow
```
GitHub Copilot
    ↓ (stdin)
JSON-RPC Request
    ↓
FastMCP Server
    ↓
Tool Execution
    ↓ (stdout)
JSON-RPC Response
    ↑
GitHub Copilot
```

---

## 🔧 Available Tools

### 1. **list_documents**
List all documents in the embedding database

**Purpose**: Get overview of stored documents

**Parameters**: None

**Returns**:
```json
{
  "files": [
    {
      "path": "/docs/TFNR_APIs_Admin.json",
      "chunks": 45
    }
  ],
  "total_chunks": 45
}
```

---

### 2. **add_file**
Add a document to the embedding database

**Purpose**: Process and embed a document

**Parameters**:
- `path` (string): Absolute file path

**Returns**:
```json
{
  "success": true,
  "message": "Added 12 chunks from /path/to/document.pdf",
  "chunks_added": 12,
  "file_path": "/path/to/document.pdf"
}
```

---

### 3. **delete_document**
Remove a document from the database

**Purpose**: Delete all chunks from a specific file

**Parameters**:
- `path` (string): File path to delete

**Returns**:
```json
{
  "success": true,
  "message": "Deleted document: /docs/old_file.pdf",
  "chunks_deleted": 15
}
```

---

## ⚙️ Configuration

### MCP Server Configuration
Add to `.vscode/settings.json` or `~/.config/Code/User/globalStorage/github.copilot-chat/mcp_servers.json`:

```json
{
  "mcpServers": {
    "tfnr-embed": {
      "command": "python",
      "args": [
        "/home/rgarg.ctr/MCPClientServer/MCPClientServer/servers/embed_mcp_server.py"
      ],
      "description": "TFNR Document Embedding Server"
    }
  }
}
```

### Path Configuration
The server automatically adds the parent directory to Python path:

```python
import sys
from pathlib import Path

# Add parent directory for imports
sys.path.insert(0, str(Path(__file__).parent.parent))
```

This ensures `core.db_client` imports work correctly.

---

## 💻 Usage Examples

### GitHub Copilot Chat

**Add Document**:
```
@tfnr-embed Add the TFNR API documentation file at /home/rgarg.ctr/MCPClientServer/MCPClientServer/docs/TFNR_APIs_Admin.json
```

**List Documents**:
```
@tfnr-embed List all documents in the embedding database
```

**Delete Document**:
```
@tfnr-embed Delete the document at /docs/old_file.pdf
```

### Direct stdio Testing
```bash
# Start server
python servers/embed_mcp_server.py

# Send JSON-RPC request via stdin
echo '{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "list_documents",
    "arguments": {}
  }
}' | python servers/embed_mcp_server.py
```

### Python stdio Client
```python
import subprocess
import json

def call_embed_tool(tool_name, arguments):
    process = subprocess.Popen(
        ['python', 'servers/embed_mcp_server.py'],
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

# Use it
result = call_embed_tool("add_file", {
    "path": "/docs/TFNR_APIs_Admin.json"
})
print(result)
```

---

## 🔄 Tool Comparison: HTTP vs stdio

| Feature | HTTP Server | stdio Server |
|---------|------------|--------------|
| **Protocol** | HTTP/JSON-RPC | stdio/JSON-RPC |
| **Port** | 8001 | N/A |
| **Transport** | FastAPI | FastMCP |
| **Tools** | ✅ Same | ✅ Same |
| **Logic** | ✅ Identical | ✅ Identical |
| **Use Case** | Web/API clients | Copilot/CLI |
| **Endpoint** | `/mcp` | stdin/stdout |

**Both servers share**:
- Same chunking strategy
- Same embedding model
- Same database
- Same file type support
- Same error handling

---

## 🎨 Copilot Integration Examples

### Example 1: Add Documentation
```
User: @tfnr-embed Add the TFNR API docs
Copilot: [Calls add_file with correct path]
Result: "Added 45 chunks from /docs/TFNR_APIs_Admin.json"
```

### Example 2: Check What's Indexed
```
User: @tfnr-embed What documents are in the database?
Copilot: [Calls list_documents]
Result: Shows all files with chunk counts
```

### Example 3: Clean Up
```
User: @tfnr-embed Remove the old version of the user guide
Copilot: [Calls delete_document]
Result: "Deleted document: /docs/user_guide_v1.pdf"
```

---

## 🔗 Integration Points

### Used By
- **GitHub Copilot**: Chat interface
- **VS Code Extensions**: MCP clients
- **CLI Tools**: stdio communication
- **Test Suites**: stdio protocol tests

### Uses
- **Database Client** (core/db_client.py): ChromaDB operations
- **SentenceTransformer**: Embedding generation
- **PyPDF**: PDF reading
- **python-docx**: DOCX reading

### Companion Servers
- **Embed HTTP** (embed_mcp_http.py): Same functionality, HTTP protocol
- **Query stdio** (query_mcp_server.py): Semantic search

---

## 🎯 Best Practices

### 1. Use Absolute Paths
```python
# ✅ Good
add_file(path="/home/user/docs/file.pdf")

# ❌ Bad
add_file(path="./docs/file.pdf")
```

### 2. Check Server in Copilot
```
@tfnr-embed List documents
# If it responds, server is working
```

### 3. Restart After Code Changes
```bash
# Kill existing server
pkill -f embed_mcp_server.py

# Restart VS Code or reload window
# Server auto-starts on next use
```

---

## 🚨 Common Issues

### Issue 1: Import Errors
```
Error: ModuleNotFoundError: No module named 'core'

Solution:
- sys.path.insert is at top of file ✅
- Run from project root
- Check Python path
```

### Issue 2: Server Not Found in Copilot
```
Error: Server not available

Solution:
1. Check mcp_servers.json config
2. Verify file path is absolute
3. Reload VS Code window
4. Check Copilot logs
```

### Issue 3: Database Access Error
```
Error: Cannot access ChromaDB

Solution:
- Ensure chromadb/ directory exists
- Check write permissions
- Verify db_client.py path
```

---

## 📚 Related Documentation

- [Embed Server - HTTP](embed_mcp_http.md) - HTTP version
- [Query Server - stdio](query_mcp_server.md) - Semantic search
- [MCP Server Configuration](../config/mcp_servers_json.md) - Copilot setup
- [Database Client](../core/db_client.md) - ChromaDB interface

---

## 📊 Quick Reference

### Tool Decorators
```python
@mcp.tool()
def list_documents() -> dict[str, Any]:
    """List all documents"""

@mcp.tool()
def add_file(path: str) -> dict[str, Any]:
    """Add document"""

@mcp.tool()
def delete_document(path: str) -> dict[str, Any]:
    """Delete document"""
```

### Configuration
```json
{
  "mcpServers": {
    "tfnr-embed": {
      "command": "python",
      "args": ["<path>/embed_mcp_server.py"]
    }
  }
}
```

### Copilot Usage
```
@tfnr-embed [your request about documents]
```

---

**Status**: Production Ready ✅  
**Protocol**: stdio (JSON-RPC)  
**Transport**: FastMCP  
**Model**: all-MiniLM-L6-v2  
**For**: GitHub Copilot
