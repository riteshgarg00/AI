"""
MCP Server for TFNR Embed operations using FastMCP
"""
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import asyncio
from typing import Any
from fastmcp import FastMCP
from pydantic import BaseModel
import os
from sentence_transformers import SentenceTransformer
from pypdf import PdfReader
import docx
from core.db_client import DatabaseClient

# Initialize FastMCP server
mcp = FastMCP("TFNR Embed Server")

# Initialize database and model
db = DatabaseClient()
model = SentenceTransformer("/home/rgarg.ctr/MCPClientServer/MCPClientServer/all-MiniLM-L6-v2-main")

def read_text_file(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception:
        return ""

def read_pdf_file(path: str) -> str:
    text = []
    try:
        reader = PdfReader(path)
        for page in reader.pages:
            try:
                text.append(page.extract_text() or "")
            except Exception:
                continue
    except Exception:
        return ""
    return "\n".join(text)

def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50):
    if not text.strip():
        return []
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
        if i + chunk_size >= len(words):
            break
    return chunks

@mcp.tool()
def list_documents() -> dict[str, Any]:
    """List all documents in the embedding database with their chunk counts"""
    try:
        data = db.get_all()
        if not data or 'metadatas' not in data:
            return {"files": [], "total_chunks": 0}
        
        file_counts = {}
        for meta in data['metadatas']:
            path = meta.get('path', 'unknown')
            file_counts[path] = file_counts.get(path, 0) + 1
        
        files = [{"path": path, "chunks": count} for path, count in file_counts.items()]
        return {"files": files, "total_chunks": len(data['metadatas'])}
    except Exception as e:
        return {"error": str(e)}

@mcp.tool()
def add_file(path: str) -> dict[str, Any]:
    """Add a file to the embedding database by reading and chunking it"""
    try:
        if not os.path.exists(path):
            return {"error": f"File not found: {path}"}
        
        # Read file content based on extension
        ext = os.path.splitext(path)[1].lower()
        if ext == ".txt":
            content = read_text_file(path)
        elif ext == ".pdf":
            content = read_pdf_file(path)
        elif ext == ".md":
            content = read_text_file(path)
        elif ext == ".json":
            content = read_text_file(path)
        else:
            return {"error": f"Unsupported file type: {ext}"}
        
        if not content.strip():
            return {"error": "File appears to be empty or unreadable"}
        
        # Chunk the content
        chunks = chunk_text(content)
        if not chunks:
            return {"error": "No chunks generated from file"}
        
        # Generate embeddings and store
        embeddings = model.encode(chunks)
        ids = [f"{path}_{i}" for i in range(len(chunks))]
        metadatas = [{"path": path, "chunk_id": i} for i in range(len(chunks))]
        
        db.add(ids=ids, documents=chunks, embeddings=embeddings.tolist(), metadatas=metadatas)
        
        return {"message": f"Added {len(chunks)} chunks from {path}"}
    except Exception as e:
        return {"error": str(e)}

@mcp.tool()
def remove_file(path: str) -> dict[str, Any]:
    """Remove all chunks for a specific file from the database"""
    try:
        # Get all data to find matching chunks
        data = db.get_all()
        if not data or 'metadatas' not in data:
            return {"message": "No data in database"}
        
        # Find IDs to delete
        ids_to_delete = []
        for i, meta in enumerate(data['metadatas']):
            if meta.get('path') == path:
                ids_to_delete.append(data['ids'][i])
        
        if not ids_to_delete:
            return {"message": f"No chunks found for file: {path}"}
        
        # Delete the chunks
        db.delete_by_ids(ids_to_delete)
        
        return {"message": f"Removed {len(ids_to_delete)} chunks for {path}"}
    except Exception as e:
        return {"error": str(e)}

@mcp.tool()
def clear_database() -> dict[str, Any]:
    """Clear all documents from the embedding database"""
    try:
        # Get all IDs and delete them
        data = db.get_all()
        if data and 'ids' in data and data['ids']:
            db.delete_by_ids(data['ids'])
            return {"message": f"Cleared {len(data['ids'])} documents from database"}
        else:
            return {"message": "Database was already empty"}
    except Exception as e:
        return {"error": str(e)}

@mcp.tool()
def reembed_file(path: str) -> dict[str, Any]:
    """Remove and re-embed a file with fresh embeddings"""
    try:
        if not os.path.exists(path):
            return {"error": f"File not found: {path}"}
        
        # First remove existing embeddings for this file
        print(f"Removing existing embeddings for: {path}")
        remove_result = remove_file(path)
        
        # Then re-add with fresh embeddings
        print(f"Re-embedding file: {path}")
        add_result = add_file(path)
        
        if "error" in add_result:
            return add_result
        
        return {
            "message": f"Successfully re-embedded file: {path}",
            "removed": remove_result.get("message", "Previous embeddings removed"),
            "added": add_result.get("message", "New embeddings created")
        }
        
    except Exception as e:
        return {"error": f"Error re-embedding file: {str(e)}"}

if __name__ == "__main__":
    mcp.run()