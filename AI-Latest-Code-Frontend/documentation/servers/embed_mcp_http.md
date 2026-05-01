# 📄 Embed Server - HTTP

> **MCP server for document embedding operations via HTTP/JSON-RPC**

**File**: `servers/embed_mcp_http.py` (375 lines)  
**Protocol**: HTTP + JSON-RPC 2.0  
**Port**: 8001  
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

The **Embed HTTP Server** processes documents (PDF, DOCX, TXT, JSON) and stores their embeddings in ChromaDB for semantic search. It provides HTTP/JSON-RPC endpoints for document management.

### What It Does
- ✅ Reads documents (PDF, DOCX, TXT, JSON)
- ✅ Chunks text intelligently (500 words, 50 overlap)
- ✅ Generates embeddings (all-MiniLM-L6-v2)
- ✅ Stores in ChromaDB
- ✅ Lists and deletes documents
- ✅ HTTP/JSON-RPC 2.0 protocol

### What It Does NOT Do
- ❌ No semantic search (see Query Server)
- ❌ No TFNR API operations (see TFNR Server)
- ❌ No stdio protocol (see embed_mcp_server.py)

---

## 🏗️ Architecture

### Technology Stack
```
FastAPI (HTTP server)
    ↓
JSON-RPC 2.0 Protocol
    ↓
Tool Functions (add_file, list_documents, delete_document)
    ↓
SentenceTransformer (all-MiniLM-L6-v2)
    ↓
ChromaDB (vector storage)
```

### Document Processing Flow
```
1. Receive file path
2. Detect file type (PDF/DOCX/TXT/JSON)
3. Read content
4. Chunk text (500 words, 50 overlap)
5. Generate embeddings
6. Store in ChromaDB
7. Return success
```

---

## 🔧 Available Tools

### 1. **add_file**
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

### 2. **list_documents**
List all documents in the database

**Purpose**: Get overview of stored documents

**Parameters**: None

**Returns**:
```json
{
  "files": [
    {
      "path": "/docs/TFNR_APIs_Admin.json",
      "chunks": 45
    },
    {
      "path": "/docs/user_guide.pdf",
      "chunks": 23
    }
  ],
  "total_chunks": 68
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

## 📡 API Reference

### Endpoint
```
POST http://localhost:8001/mcp
```

### Request Format (JSON-RPC 2.0)
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "add_file",
    "arguments": {
      "path": "/path/to/document.pdf"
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
        "text": "{\"success\": true, \"chunks_added\": 12}"
      }
    ]
  }
}
```

### Health Check
```
GET http://localhost:8001/health

Response:
{
  "status": "healthy",
  "server": "Embed Server",
  "protocol": "HTTP",
  "port": 8001
}
```

---

## 💻 Usage Examples

### Start Server
```bash
# Default port (8001)
python servers/embed_mcp_http.py

# Custom port
python servers/embed_mcp_http.py --port 8005
```

### Add Document (curl)
```bash
curl -X POST http://localhost:8001/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "add_file",
      "arguments": {
        "path": "/home/user/docs/TFNR_APIs_Admin.json"
      }
    }
  }'
```

### List Documents (curl)
```bash
curl -X POST http://localhost:8001/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/call",
    "params": {
      "name": "list_documents",
      "arguments": {}
    }
  }'
```

### Delete Document (curl)
```bash
curl -X POST http://localhost:8001/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
      "name": "delete_document",
      "arguments": {
        "path": "/home/user/docs/old_file.pdf"
      }
    }
  }'
```

### Python Client
```python
import requests

def add_document(file_path):
    response = requests.post('http://localhost:8001/mcp', json={
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": "add_file",
            "arguments": {"path": file_path}
        }
    })
    return response.json()

# Use it
result = add_document("/docs/TFNR_APIs_Admin.json")
print(result)
```

---

## 🔄 Supported File Types

### PDF Files
```python
# Extracts text from all pages
# Handles multi-page documents
# Chunks automatically

add_file(path="/docs/manual.pdf")
```

### DOCX Files
```python
# Reads paragraphs and tables
# Preserves structure

add_file(path="/docs/report.docx")
```

### Text Files
```python
# Plain text reading
# UTF-8 encoding

add_file(path="/docs/notes.txt")
```

### JSON Files
```python
# Formatted JSON parsing
# Pretty-printed output

add_file(path="/docs/TFNR_APIs_Admin.json")
```

---

## 📊 Chunking Strategy

### Default Settings
```python
chunk_size = 500   # words per chunk
overlap = 50       # words overlap between chunks
```

### Example
```
Document: 1500 words

Chunk 1: words 0-500
Chunk 2: words 450-950   (50 overlap)
Chunk 3: words 900-1400  (50 overlap)
Chunk 4: words 1350-1500 (50 overlap)

Result: 4 chunks with context preservation
```

### Why Overlap?
- ✅ Preserves context across chunks
- ✅ Prevents information loss at boundaries
- ✅ Improves search accuracy

---

## 🔗 Integration

### Used By
- **MCP Connector** (clients/mcp_connector.py)
- **Unified Client** (clients/unified_client.py)
- **Web Gateway** (clients/web_gateway.py)
- **Direct HTTP clients**

### Uses
- **Database Client** (core/db_client.py): ChromaDB operations
- **SentenceTransformer**: Embedding generation
- **PyPDF**: PDF reading
- **python-docx**: DOCX reading

### Companion Server
- **Query Server** (query_mcp_http.py): Semantic search on embedded docs

---

## 🎯 Best Practices

### 1. Add Documents at Startup
```python
# In initialization script
docs = [
    "/docs/TFNR_APIs_Admin.json",
    "/docs/user_guide.pdf",
    "/docs/api_reference.docx"
]

for doc in docs:
    add_file(path=doc)
```

### 2. Check Before Adding
```python
# List existing documents
existing = list_documents()
paths = [f['path'] for f in existing['files']]

# Only add if not already present
if new_path not in paths:
    add_file(path=new_path)
```

### 3. Clean Up Old Documents
```python
# Remove outdated docs
delete_document(path="/docs/old_version.pdf")

# Then add new version
add_file(path="/docs/new_version.pdf")
```

---

## 🚨 Common Issues

### Issue 1: File Not Found
```
Error: FileNotFoundError

Solution:
- Use absolute paths, not relative
- Verify file exists before adding
```

### Issue 2: Unsupported Format
```
Error: Cannot read file type

Solution:
- Supported: PDF, DOCX, TXT, JSON
- Convert other formats first
```

### Issue 3: Large Files Timeout
```
Error: Request timeout

Solution:
- Split large files into smaller parts
- Increase timeout in client
```

---

## 📚 Related Documentation

- [Embed Server - stdio](embed_mcp_server.md) - stdio version
- [Query Server - HTTP](query_mcp_http.md) - Semantic search
- [Database Client](../core/db_client.md) - ChromaDB interface
- [MCP Connector](../clients/mcp_connector.md) - HTTP client

---

## 📊 Quick Reference

### Start Server
```bash
python servers/embed_mcp_http.py
```

### Endpoint
```
POST http://localhost:8001/mcp
```

### Tools
- `add_file`: Add document to database
- `list_documents`: List all documents
- `delete_document`: Remove document

### File Types
- ✅ PDF (.pdf)
- ✅ DOCX (.docx)
- ✅ Text (.txt)
- ✅ JSON (.json)

---

**Status**: Production Ready ✅  
**Port**: 8001  
**Protocol**: HTTP + JSON-RPC 2.0  
**Model**: all-MiniLM-L6-v2
