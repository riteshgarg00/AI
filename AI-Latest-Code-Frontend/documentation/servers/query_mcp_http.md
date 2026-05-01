# 🔍 Query Server - HTTP

> **MCP server for semantic search and LLM-powered operations via HTTP**

**File**: `servers/query_mcp_http.py` (329 lines)  
**Protocol**: HTTP + JSON-RPC 2.0  
**Port**: 8002  
**Endpoint**: `/mcp`

---

## 📋 Table of Contents
- [Overview](#overview)
- [Architecture](#architecture)
- [Available Tools](#available-tools)
- [API Reference](#api-reference)
- [Usage Examples](#usage-examples)
- [Integration](#integration)

---

## 🎯 Overview

The **Query HTTP Server** provides semantic search capabilities over embedded documents, plus LLM-powered smart search features. It's the companion to the Embed Server.

### What It Does
- ✅ Semantic search using embeddings
- ✅ Document statistics and metadata
- ✅ LLM-powered smart search (with context)
- ✅ HTTP/JSON-RPC 2.0 protocol
- ✅ Configurable result ranking

### What It Does NOT Do
- ❌ No document embedding (see Embed Server)
- ❌ No TFNR API operations (see TFNR Server)
- ❌ No stdio protocol (see query_mcp_server.py)

---

## 🏗️ Architecture

### Technology Stack
```
FastAPI (HTTP server)
    ↓
JSON-RPC 2.0 Protocol
    ↓
Tool Functions (semantic_search, document_stats, smart_search)
    ↓
SentenceTransformer (query embedding)
    ↓
ChromaDB (vector search)
    ↓
Optional: LLM (answer generation)
```

### Search Flow
```
1. Receive search query
2. Generate query embedding
3. Search ChromaDB (cosine similarity)
4. Rank results by distance
5. Optional: LLM answer generation
6. Return results
```

---

## 🔧 Available Tools

### 1. **semantic_search**
Perform semantic search in document database

**Purpose**: Find relevant documents using natural language

**Parameters**:
- `query` (string): Search query
- `top_k` (int): Number of results (default: 5)

**Returns**:
```json
{
  "results": [
    {
      "text": "The TFNR Sessions API allows you to...",
      "path": "/docs/TFNR_APIs_Admin.json",
      "chunk_id": 12,
      "distance": 0.234
    },
    {
      "text": "To authenticate, use the login endpoint...",
      "path": "/docs/auth_guide.pdf",
      "chunk_id": 5,
      "distance": 0.456
    }
  ]
}
```

**Distance**: Lower = more relevant (0.0 = perfect match)

---

### 2. **document_stats**
Get statistics about documents in database

**Purpose**: Overview of indexed content

**Parameters**: None

**Returns**:
```json
{
  "total_chunks": 68,
  "unique_files": 3,
  "files": [
    {
      "path": "/docs/TFNR_APIs_Admin.json",
      "chunks": 45
    },
    {
      "path": "/docs/user_guide.pdf",
      "chunks": 15
    },
    {
      "path": "/docs/api_ref.docx",
      "chunks": 8
    }
  ]
}
```

---

### 3. **smart_search**
AI-powered search with answer generation

**Purpose**: Get direct answer to question using document context

**Parameters**:
- `query` (string): Natural language question
- `top_k` (int): Context documents (default: 3)
- `llm_provider` (string): LLM to use (default: "phi3mini")

**Returns**:
```json
{
  "answer": "To search toll free numbers, use the /tfns endpoint with GET method. You can filter by status, effective date, and other parameters...",
  "sources": [
    {
      "text": "The /tfns endpoint supports...",
      "path": "/docs/TFNR_APIs_Admin.json",
      "distance": 0.123
    }
  ],
  "context_used": 3
}
```

**Supported LLMs**:
- `phi3mini` (local, default)
- `openai` (GPT-4)
- `groq` (Llama)
- `claude`
- `gemini`

---

## 📡 API Reference

### Endpoint
```
POST http://localhost:8002/mcp
```

### Request Format (JSON-RPC 2.0)
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "semantic_search",
    "arguments": {
      "query": "How do I authenticate with TFNR?",
      "top_k": 5
    }
  }
}
```

### Response Format
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"results\": [...]}"
      }
    ]
  }
}
```

### Health Check
```
GET http://localhost:8002/health

Response:
{
  "status": "healthy",
  "server": "Query Server",
  "protocol": "HTTP",
  "port": 8002
}
```

---

## 💻 Usage Examples

### Start Server
```bash
# Default port (8002)
python servers/query_mcp_http.py

# Custom port
python servers/query_mcp_http.py --port 8006
```

### Semantic Search (curl)
```bash
curl -X POST http://localhost:8002/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "semantic_search",
      "arguments": {
        "query": "toll free number API",
        "top_k": 3
      }
    }
  }'
```

### Document Stats (curl)
```bash
curl -X POST http://localhost:8002/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/call",
    "params": {
      "name": "document_stats",
      "arguments": {}
    }
  }'
```

### Smart Search (curl)
```bash
curl -X POST http://localhost:8002/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
      "name": "smart_search",
      "arguments": {
        "query": "How do I search toll free numbers?",
        "top_k": 3,
        "llm_provider": "phi3mini"
      }
    }
  }'
```

### Python Client
```python
import requests

def semantic_search(query, top_k=5):
    response = requests.post('http://localhost:8002/mcp', json={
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
    })
    return response.json()

# Use it
results = semantic_search("TFNR sessions API", top_k=3)
for result in results['result']['content'][0]['text']:
    print(f"Match: {result['text'][:100]}...")
    print(f"Source: {result['path']}")
    print(f"Relevance: {1 - result['distance']:.2%}\n")
```

---

## 🎯 Search Strategies

### 1. Basic Semantic Search
```python
# Simple keyword-based
semantic_search(
    query="toll free number",
    top_k=5
)
```

### 2. Natural Language Query
```python
# Full question
semantic_search(
    query="How do I authenticate with the TFNR API?",
    top_k=3
)
```

### 3. Smart Search with Answer
```python
# Get direct answer
smart_search(
    query="What is the sessions API used for?",
    top_k=3,
    llm_provider="phi3mini"
)
```

### 4. Context-Rich Search
```python
# More context = better answers
smart_search(
    query="Explain the toll free number reservation process",
    top_k=10,  # Use more context
    llm_provider="openai"  # Better LLM
)
```

---

## 📊 Search Quality

### Distance Interpretation
```
0.0 - 0.3:  Excellent match (highly relevant)
0.3 - 0.5:  Good match (relevant)
0.5 - 0.7:  Fair match (somewhat relevant)
0.7 - 1.0:  Poor match (low relevance)
```

### Optimizing Results

**Increase `top_k`**:
```python
# More results = higher chance of finding answer
semantic_search(query="...", top_k=10)
```

**Use Smart Search**:
```python
# LLM synthesizes answer from multiple sources
smart_search(query="...", top_k=5)
```

**Refine Query**:
```python
# ✅ Specific
"TFNR sessions API authentication method"

# ❌ Too vague
"API"
```

---

## 🔗 Integration

### Used By
- **MCP Connector** (clients/mcp_connector.py)
- **Unified Client** (clients/unified_client.py)
- **Web Gateway** (clients/web_gateway.py)
- **Direct HTTP clients**

### Uses
- **Database Client** (core/db_client.py): ChromaDB search
- **SentenceTransformer**: Query embeddings
- **LLM Manager** (optional): Answer generation

### Companion Server
- **Embed Server** (embed_mcp_http.py): Document indexing

---

## 🎯 Best Practices

### 1. Start with Semantic Search
```python
# First, see what's available
results = semantic_search(query="sessions", top_k=5)

# Then use smart search for specific questions
answer = smart_search(query="How do sessions work?")
```

### 2. Adjust top_k Based on Need
```python
# Quick lookup: top_k=3
semantic_search(query="...", top_k=3)

# Comprehensive search: top_k=10
semantic_search(query="...", top_k=10)

# Smart search context: top_k=5
smart_search(query="...", top_k=5)
```

### 3. Use Appropriate LLM
```python
# Fast, local: phi3mini
smart_search(query="...", llm_provider="phi3mini")

# Better quality: openai
smart_search(query="...", llm_provider="openai")

# Balance: groq
smart_search(query="...", llm_provider="groq")
```

---

## 🚨 Common Issues

### Issue 1: No Results
```
Error: Empty results array

Solution:
1. Check if documents are embedded
2. Use document_stats to verify
3. Try broader query
```

### Issue 2: Poor Relevance
```
Problem: High distance values (>0.7)

Solution:
1. Refine query with more specific terms
2. Increase top_k to see more results
3. Check if right documents are indexed
```

### Issue 3: Smart Search Fails
```
Error: LLM error

Solution:
1. Check API keys (OPENAI_API_KEY, etc.)
2. Use phi3mini (local, no API key needed)
3. Verify LLM provider name
```

---

## 📚 Related Documentation

- [Query Server - stdio](query_mcp_server.md) - stdio version
- [Embed Server - HTTP](embed_mcp_http.md) - Document indexing
- [Database Client](../core/db_client.md) - ChromaDB interface
- [LLM Manager](../clients/llm_manager.md) - AI providers

---

## 📊 Quick Reference

### Start Server
```bash
python servers/query_mcp_http.py
```

### Endpoint
```
POST http://localhost:8002/mcp
```

### Tools
- `semantic_search`: Find relevant documents
- `document_stats`: Database statistics
- `smart_search`: AI-powered answers

### Search Quality
- Distance 0.0-0.3: Excellent
- Distance 0.3-0.5: Good
- Distance 0.5-0.7: Fair
- Distance 0.7-1.0: Poor

---

**Status**: Production Ready ✅  
**Port**: 8002  
**Protocol**: HTTP + JSON-RPC 2.0  
**Model**: all-MiniLM-L6-v2
