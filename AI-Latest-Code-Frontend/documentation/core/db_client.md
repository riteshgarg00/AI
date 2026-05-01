# 💾 Database Client

> **ChromaDB vector database interface for semantic search**

**File**: `core/db_client.py` (39 lines)

---

## 📋 Table of Contents
- [Overview](#overview)
- [Purpose](#purpose)
- [Architecture](#architecture)
- [Key Methods](#key-methods)
- [Usage Examples](#usage-examples)
- [ChromaDB Concepts](#chromadb-concepts)
- [Testing](#testing)

---

## 🎯 Overview

**Database Client** is a thin wrapper around ChromaDB that provides a simple interface for storing and querying document embeddings. It's used by all MCP servers (Embed, Query, TFNR) for semantic search capabilities.

### What It Does
- ✅ Creates/connects to ChromaDB collection
- ✅ Stores document embeddings with metadata
- ✅ Performs vector similarity search
- ✅ Deletes documents by path
- ✅ Counts total documents

### What It Does NOT Do
- ❌ No embedding generation (done by servers)
- ❌ No document parsing (done by servers)
- ❌ No authentication (ChromaDB is local)

---

## 🏗️ Architecture

### Class Structure
```python
class DatabaseClient:
    def __init__(self, collection_name="documents", db_path="./chromadb")
    def _get_collection(self)
    def add(self, ids, documents, embeddings, metadatas)
    def query(self, query_embeddings, n_results=5)
    def delete_by_path(self, path)
    def get_all_paths(self)
    def count_documents(self)
```

### Design Pattern
**Facade Pattern**: Simplifies ChromaDB's API for our specific use case.

**Lazy Loading**: Collection is retrieved on-demand via `_get_collection()`, not stored.

---

## 🔧 Key Methods

### 1. Initialization
```python
def __init__(self, collection_name="documents", db_path="./chromadb"):
    """
    Initialize database client
    
    Args:
        collection_name: ChromaDB collection name (default: "documents")
        db_path: Path to ChromaDB storage (default: "./chromadb")
    """
    self.collection_name = collection_name
    self.db_path = db_path
```

**Why Lazy Loading?**
- Avoids keeping connection open
- Prevents stale collection references
- Thread-safe (each call gets fresh connection)

### 2. Get Collection (Private)
```python
def _get_collection(self):
    """
    Get or create ChromaDB collection
    
    Returns:
        chromadb.Collection: Collection instance
    """
    client = chromadb.PersistentClient(path=self.db_path)
    return client.get_or_create_collection(self.collection_name)
```

**How it works**:
1. Creates `PersistentClient` pointing to `./chromadb/`
2. Gets existing collection OR creates new one
3. Returns collection instance

### 3. Add Documents
```python
def add(self, ids, documents, embeddings, metadatas):
    """
    Add documents with embeddings to database
    
    Args:
        ids: List of unique IDs (e.g., ["doc_1_chunk_0", "doc_1_chunk_1"])
        documents: List of text chunks
        embeddings: List of embedding vectors (384-dim for all-MiniLM-L6-v2)
        metadatas: List of metadata dicts (e.g., [{"path": "file.txt", "chunk_id": 0}])
    
    Returns:
        None
    """
    collection = self._get_collection()
    return collection.add(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )
```

**Example**:
```python
db.add(
    ids=["file.txt_chunk_0", "file.txt_chunk_1"],
    documents=["First paragraph...", "Second paragraph..."],
    embeddings=[[0.1, 0.2, ...], [0.3, 0.4, ...]],  # 384-dim vectors
    metadatas=[
        {"path": "file.txt", "chunk_id": 0},
        {"path": "file.txt", "chunk_id": 1}
    ]
)
```

### 4. Query (Semantic Search)
```python
def query(self, query_embeddings, n_results=5):
    """
    Search for similar documents
    
    Args:
        query_embeddings: List of query embedding vectors
        n_results: Number of results to return (default: 5)
    
    Returns:
        dict: ChromaDB query results with 'documents', 'metadatas', 'distances'
    """
    collection = self._get_collection()
    return collection.query(
        query_embeddings=query_embeddings,
        n_results=n_results
    )
```

**Response Format**:
```python
{
    'documents': [["First paragraph...", "Second paragraph..."]],
    'metadatas': [[
        {"path": "file.txt", "chunk_id": 0},
        {"path": "file.txt", "chunk_id": 1}
    ]],
    'distances': [[0.234, 0.567]],  # Lower = more similar
    'ids': [["file.txt_chunk_0", "file.txt_chunk_1"]]
}
```

### 5. Delete by Path
```python
def delete_by_path(self, path):
    """
    Delete all chunks for a specific file path
    
    Args:
        path: File path to delete
    
    Returns:
        int: Number of chunks deleted
    """
    collection = self._get_collection()
    results = collection.get(where={"path": path})
    
    if results['ids']:
        collection.delete(ids=results['ids'])
        return len(results['ids'])
    return 0
```

**Use Case**: Re-embedding updated files

### 6. Get All Paths
```python
def get_all_paths(self):
    """
    Get list of all unique file paths in database
    
    Returns:
        List[str]: Unique file paths
    """
    collection = self._get_collection()
    all_data = collection.get()
    paths = set()
    
    for metadata in all_data['metadatas']:
        if 'path' in metadata:
            paths.add(metadata['path'])
    
    return sorted(list(paths))
```

**Use Case**: Listing indexed documents

### 7. Count Documents
```python
def count_documents(self):
    """
    Get total number of chunks in database
    
    Returns:
        int: Total chunk count
    """
    collection = self._get_collection()
    return collection.count()
```

---

## 💻 Usage Examples

### Basic Usage
```python
from core.db_client import DatabaseClient

# Initialize
db = DatabaseClient()

# Add document
db.add(
    ids=["doc1_0"],
    documents=["This is a test document"],
    embeddings=[[0.1, 0.2, ...]],  # 384-dim
    metadatas=[{"path": "test.txt", "chunk_id": 0}]
)

# Search
results = db.query(
    query_embeddings=[[0.15, 0.25, ...]],
    n_results=3
)
print(results['documents'])
```

### Custom Collection
```python
# Use custom collection name
db = DatabaseClient(collection_name="tfnr_docs")

# Use custom database path
db = DatabaseClient(db_path="/data/chromadb")
```

### Delete and Re-index
```python
# Delete old version
deleted_count = db.delete_by_path("docs/api_spec.json")
print(f"Deleted {deleted_count} chunks")

# Add new version
db.add(ids, documents, embeddings, metadatas)
```

### List All Documents
```python
paths = db.get_all_paths()
print(f"Indexed files: {paths}")
# ['docs/TFNR_APIs_Admin.json', 'README.md']

total = db.count_documents()
print(f"Total chunks: {total}")
# Total chunks: 504
```

---

## 🗄️ ChromaDB Concepts

### What is ChromaDB?
An open-source vector database optimized for:
- **Embedding storage**: Store high-dimensional vectors
- **Similarity search**: Find nearest neighbors
- **Metadata filtering**: Search with conditions
- **Persistence**: Data survives restarts

### Collections
Like database tables, but for vectors:
- Each collection has a name (`"documents"`)
- Stored in `./chromadb/<collection_name>/`
- Can have multiple collections

### Embeddings
Numerical representations of text:
- **Dimension**: 384 (for all-MiniLM-L6-v2 model)
- **Format**: List of floats `[0.1, 0.2, 0.3, ...]`
- **Similarity**: Cosine or L2 distance

### Metadata
JSON data attached to each document:
```python
{
    "path": "docs/file.txt",      # Source file
    "chunk_id": 0,                 # Chunk number
    "type": "documentation",       # Custom fields
    "created_at": "2024-05-01"
}
```

### IDs
Unique identifiers for each chunk:
- Format: `"<filename>_chunk_<number>"`
- Example: `"api_spec.json_chunk_42"`
- Must be unique across collection

---

## 🔗 Dependencies

### External Libraries
```python
import chromadb  # Vector database
```

### Python Packages
```
chromadb>=0.4.0    # Vector database
```

### File System
- **Database Path**: `./chromadb/` (default)
- **Persistence**: SQLite + HNSW index
- **Size**: Grows with document count

---

## 🧪 Testing

### Test Database Operations
```python
def test_db_operations():
    db = DatabaseClient(collection_name="test_collection")
    
    # Add
    db.add(
        ids=["test_1"],
        documents=["Test document"],
        embeddings=[[0.0] * 384],
        metadatas=[{"path": "test.txt"}]
    )
    
    # Query
    results = db.query(
        query_embeddings=[[0.0] * 384],
        n_results=1
    )
    assert len(results['documents'][0]) == 1
    
    # Delete
    deleted = db.delete_by_path("test.txt")
    assert deleted == 1
    
    # Verify
    assert db.count_documents() == 0
```

### Test Similarity Search
```python
import numpy as np

def test_similarity_search():
    db = DatabaseClient()
    
    # Add similar documents
    db.add(
        ids=["doc1", "doc2"],
        documents=["Machine learning", "Deep learning"],
        embeddings=[
            [1.0, 0.5, 0.0] * (384 // 3),  # Similar
            [1.0, 0.6, 0.1] * (384 // 3)   # Similar
        ],
        metadatas=[{"id": 1}, {"id": 2}]
    )
    
    # Query with similar embedding
    results = db.query(
        query_embeddings=[[1.0, 0.55, 0.05] * (384 // 3)],
        n_results=2
    )
    
    # Should return both, sorted by similarity
    assert results['ids'][0][0] in ["doc1", "doc2"]
```

---

## 🚨 Error Handling

### Common Errors

**1. Database Locked**
```
Error: database is locked
Cause: Multiple processes accessing same DB
Solution: Use separate collections or ensure single process
```

**2. Dimension Mismatch**
```
Error: Embedding dimension mismatch
Cause: Adding 768-dim embedding to 384-dim collection
Solution: Use correct model (all-MiniLM-L6-v2 = 384-dim)
```

**3. Duplicate IDs**
```
Error: Duplicate IDs
Cause: Adding same ID twice
Solution: Delete old document first or use unique IDs
```

**4. Directory Permissions**
```
Error: Permission denied: ./chromadb
Cause: No write permission
Solution: chmod or use different path
```

---

## 🔄 Data Flow

```
MCP Server (Embed/Query/TFNR)
    ↓
DatabaseClient.add() / query()
    ↓
_get_collection()
    ↓
ChromaDB PersistentClient
    ↓
./chromadb/<collection>/
    ↓
SQLite + HNSW Index
```

---

## 📊 Performance

### Indexing
- **Algorithm**: HNSW (Hierarchical Navigable Small World)
- **Complexity**: O(log n) for search
- **Space**: ~1.5KB per 384-dim vector
- **Speed**: 1000s of queries/sec

### Optimization
```python
# Batch adding is faster
db.add(
    ids=list_of_1000_ids,
    documents=list_of_1000_docs,
    embeddings=list_of_1000_embeddings,
    metadatas=list_of_1000_metadatas
)
# Much faster than 1000 individual adds
```

---

## 🎯 Best Practices

### 1. **Consistent Embedding Dimensions**
Always use same model (all-MiniLM-L6-v2 = 384-dim)

### 2. **Unique IDs**
Use predictable format: `f"{filename}_chunk_{idx}"`

### 3. **Rich Metadata**
Include useful fields:
```python
metadata = {
    "path": file_path,
    "chunk_id": idx,
    "source_type": "API",
    "version": "3.10",
    "indexed_at": "2024-05-01"
}
```

### 4. **Batch Operations**
Group adds/deletes for better performance

### 5. **Error Handling**
```python
try:
    db.add(...)
except Exception as e:
    logger.error(f"Failed to add documents: {e}")
```

---

## 🔗 Integration Points

### Used By
- **Embed Server** (`embed_mcp_http.py`, `embed_mcp_server.py`)
- **Query Server** (`query_mcp_http.py`, `query_mcp_server.py`)
- **TFNR Server** (`tfnr_mcp_http.py`, `tfnr_mcp_server.py`)

### Uses
- **ChromaDB**: Vector database library
- **File System**: Persistent storage

### Does NOT Use
- Any other components (completely independent)

---

## 📚 Related Documentation

- [Embed Server](../servers/embed_mcp_http.md) - Uses DB Client for storage
- [Query Server](../servers/query_mcp_http.md) - Uses DB Client for search
- [System Overview](../architecture/system_overview.md) - Overall architecture

---

**Next**: See [TFNR Authenticator](tfnr_authenticator.md) for authentication system.
