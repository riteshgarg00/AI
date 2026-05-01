# 🔍 Query Server - stdio

> **MCP server for semantic search via stdio protocol**

**File**: `servers/query_mcp_server.py` (388 lines)  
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

The **Query stdio Server** provides semantic search capabilities through GitHub Copilot. It's the stdio version of the Query HTTP Server with the same search functionality.

### What It Does
- ✅ Semantic search using natural language
- ✅ Document statistics and metadata
- ✅ LLM-powered smart search
- ✅ stdio/JSON-RPC protocol for Copilot
- ✅ Same tools as HTTP version

### What It Does NOT Do
- ❌ No HTTP endpoints (see query_mcp_http.py)
- ❌ No document embedding (see Embed Server)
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
SentenceTransformer (query embedding)
    ↓
ChromaDB (vector search)
    ↓
Optional: LLM (answer generation)
```

### Search Flow via Copilot
```
GitHub Copilot
    ↓ (stdin)
Search Query
    ↓
FastMCP Server
    ↓
Vector Search
    ↓ (stdout)
Results
    ↑
Copilot formats for user
```

---

## 🔧 Available Tools

### 1. **semantic_search**
Find relevant documents using natural language

**Purpose**: Search indexed documents semantically

**Parameters**:
- `query` (string): Search query
- `top_k` (int): Number of results (default: 5)

**Returns**:
```json
{
  "results": [
    {
      "text": "The TFNR Sessions API...",
      "path": "/docs/TFNR_APIs_Admin.json",
      "chunk_id": 12,
      "distance": 0.234
    }
  ]
}
```

---

### 2. **document_stats**
Get database statistics

**Purpose**: Overview of indexed content

**Parameters**: None

**Returns**:
```json
{
  "total_chunks": 68,
  "unique_files": 3
}
```

---

### 3. **smart_search**
AI-powered search with answer generation

**Purpose**: Get direct answer using LLM and document context

**Parameters**:
- `query` (string): Natural language question
- `top_k` (int): Context documents (default: 3)
- `llm_provider` (string): LLM to use (default: "phi3mini")

**Returns**:
```json
{
  "answer": "To search toll free numbers, use the /tfns endpoint...",
  "sources": [
    {
      "text": "Source document excerpt...",
      "path": "/docs/TFNR_APIs_Admin.json",
      "distance": 0.123
    }
  ],
  "context_used": 3
}
```

---

## ⚙️ Configuration

### MCP Server Configuration
Add to `.vscode/settings.json` or `~/.config/Code/User/globalStorage/github.copilot-chat/mcp_servers.json`:

```json
{
  "mcpServers": {
    "tfnr-query": {
      "command": "python",
      "args": [
        "/home/rgarg.ctr/MCPClientServer/MCPClientServer/servers/query_mcp_server.py"
      ],
      "description": "TFNR Semantic Search Server"
    }
  }
}
```

### Path Configuration
Auto-configured for imports:

```python
import sys
from pathlib import Path

# Add parent directory for imports
sys.path.insert(0, str(Path(__file__).parent.parent))
```

---

## 💻 Usage Examples

### GitHub Copilot Chat

**Semantic Search**:
```
@tfnr-query Search for information about toll free number APIs
```

**Smart Search (with AI answer)**:
```
@tfnr-query How do I authenticate with the TFNR API?
```

**Document Stats**:
```
@tfnr-query What documents are available for search?
```

### Direct stdio Testing
```bash
# Start server
python servers/query_mcp_server.py

# Send request via stdin
echo '{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "semantic_search",
    "arguments": {
      "query": "sessions API",
      "top_k": 3
    }
  }
}' | python servers/query_mcp_server.py
```

### Python stdio Client
```python
import subprocess
import json

def query_documents(query, top_k=5):
    process = subprocess.Popen(
        ['python', 'servers/query_mcp_server.py'],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": "semantic_search",
            "arguments": {
                "query": query,
                "top_k": top_k
            }
        }
    }
    
    stdout, _ = process.communicate(
        input=json.dumps(request).encode()
    )
    
    return json.loads(stdout)

# Use it
results = query_documents("toll free number API", top_k=3)
print(results)
```

---

## 🔄 Tool Comparison: HTTP vs stdio

| Feature | HTTP Server | stdio Server |
|---------|------------|--------------|
| **Protocol** | HTTP/JSON-RPC | stdio/JSON-RPC |
| **Port** | 8002 | N/A |
| **Transport** | FastAPI | FastMCP |
| **Tools** | ✅ Same | ✅ Same |
| **Search Logic** | ✅ Identical | ✅ Identical |
| **Use Case** | Web/API clients | Copilot/CLI |
| **Endpoint** | `/mcp` | stdin/stdout |

**Both servers share**:
- Same semantic search algorithm
- Same embedding model
- Same database
- Same smart search features
- Same result ranking

---

## 🎨 Copilot Integration Examples

### Example 1: Quick Search
```
User: @tfnr-query Find docs about sessions
Copilot: [Calls semantic_search]
Result: Shows relevant documentation chunks
```

### Example 2: Smart Question
```
User: @tfnr-query How do I create a session?
Copilot: [Calls smart_search with LLM]
Result: "To create a session, use the POST /sessions endpoint..."
```

### Example 3: Check Indexed Content
```
User: @tfnr-query What's in the database?
Copilot: [Calls document_stats]
Result: "68 chunks from 3 files"
```

---

## 🎯 Search Quality Tips

### For Best Results

**Be Specific**:
```
✅ "TFNR sessions API authentication"
❌ "API"
```

**Use Natural Language**:
```
✅ "How do I search for toll free numbers?"
❌ "tfn search"
```

**Adjust Context**:
```python
# Quick answer: top_k=3
smart_search(query="...", top_k=3)

# Comprehensive: top_k=10
smart_search(query="...", top_k=10)
```

---

## 🔗 Integration Points

### Used By
- **GitHub Copilot**: Chat interface
- **VS Code Extensions**: MCP clients
- **CLI Tools**: stdio communication
- **Test Suites**: stdio protocol tests

### Uses
- **Database Client** (core/db_client.py): ChromaDB search
- **SentenceTransformer**: Query embeddings
- **LLM Manager** (optional): Answer generation

### Companion Servers
- **Query HTTP** (query_mcp_http.py): Same functionality, HTTP protocol
- **Embed stdio** (embed_mcp_server.py): Document indexing

---

## 🎯 Best Practices

### 1. Index Documents First
```
@tfnr-embed Add the TFNR API docs
# Then search
@tfnr-query Search for sessions API
```

### 2. Use Smart Search for Questions
```
# Semantic search: raw results
@tfnr-query semantic_search "sessions"

# Smart search: AI answer
@tfnr-query How do sessions work?
```

### 3. Check Stats Periodically
```
@tfnr-query Get document stats
# Verify documents are indexed
```

---

## 🚨 Common Issues

### Issue 1: No Results
```
Error: Empty results

Solution:
1. Check if documents are embedded
2. Use @tfnr-embed to add documents first
3. Try document_stats to verify
```

### Issue 2: Server Not Found
```
Error: Server not available

Solution:
1. Check mcp_servers.json config
2. Verify file path is absolute
3. Reload VS Code window
4. Check Copilot logs
```

### Issue 3: Import Errors
```
Error: ModuleNotFoundError

Solution:
- sys.path.insert is at top of file ✅
- Check Python path in config
- Verify core/ directory exists
```

---

## 📚 Related Documentation

- [Query Server - HTTP](query_mcp_http.md) - HTTP version
- [Embed Server - stdio](embed_mcp_server.md) - Document indexing
- [MCP Server Configuration](../config/mcp_servers_json.md) - Copilot setup
- [Database Client](../core/db_client.md) - ChromaDB interface

---

## 📊 Quick Reference

### Tool Decorators
```python
@mcp.tool()
def semantic_search(query: str, top_k: int = 5):
    """Semantic search"""

@mcp.tool()
def document_stats():
    """Database statistics"""

@mcp.tool()
def smart_search(query: str, top_k: int = 3, llm_provider: str = "phi3mini"):
    """AI-powered search"""
```

### Configuration
```json
{
  "mcpServers": {
    "tfnr-query": {
      "command": "python",
      "args": ["<path>/query_mcp_server.py"]
    }
  }
}
```

### Copilot Usage
```
@tfnr-query [your search query]
```

### Distance Interpretation
- 0.0-0.3: Excellent match
- 0.3-0.5: Good match
- 0.5-0.7: Fair match
- 0.7-1.0: Poor match

---

**Status**: Production Ready ✅  
**Protocol**: stdio (JSON-RPC)  
**Transport**: FastMCP  
**Model**: all-MiniLM-L6-v2  
**For**: GitHub Copilot
