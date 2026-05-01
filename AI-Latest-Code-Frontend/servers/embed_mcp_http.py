#!/usr/bin/env python3
"""
MCP Server for TFNR Embed operations using HTTP Transport
Exact same functionality as embed_mcp_server.py but with HTTP instead of stdio
"""
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Any, Optional
import uvicorn
from sentence_transformers import SentenceTransformer
from pypdf import PdfReader
import docx
from core.db_client import DatabaseClient

# Initialize FastAPI app
app = FastAPI(title="TFNR Embed MCP Server - HTTP", version="1.0.0")

# Initialize database and model
db = DatabaseClient()
model = SentenceTransformer("/home/rgarg.ctr/MCPClientServer/MCPClientServer/all-MiniLM-L6-v2-main")

# ============================================================================
# MCP Protocol Models
# ============================================================================

class MCPRequest(BaseModel):
    jsonrpc: str = "2.0"
    id: int
    method: str
    params: dict[str, Any] = {}

class MCPResponse(BaseModel):
    jsonrpc: str = "2.0"
    id: int
    result: Optional[Any] = None
    error: Optional[dict[str, Any]] = None

# ============================================================================
# Helper Functions (Same as original)
# ============================================================================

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

# ============================================================================
# Tool Functions (Exact same logic as MCP server)
# ============================================================================

def list_documents_tool() -> dict[str, Any]:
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

def add_file_tool(path: str) -> dict[str, Any]:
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

def remove_file_tool(path: str) -> dict[str, Any]:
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

def clear_database_tool() -> dict[str, Any]:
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

def reembed_file_tool(path: str) -> dict[str, Any]:
    """Remove and re-embed a file with fresh embeddings"""
    try:
        if not os.path.exists(path):
            return {"error": f"File not found: {path}"}
        
        # First remove existing embeddings for this file
        print(f"Removing existing embeddings for: {path}")
        remove_result = remove_file_tool(path)
        
        # Then re-add with fresh embeddings
        print(f"Re-embedding file: {path}")
        add_result = add_file_tool(path)
        
        if "error" in add_result:
            return add_result
        
        return {
            "message": f"Successfully re-embedded file: {path}",
            "removed": remove_result.get("message", "Previous embeddings removed"),
            "added": add_result.get("message", "New embeddings created")
        }
        
    except Exception as e:
        return {"error": f"Error re-embedding file: {str(e)}"}

# ============================================================================
# MCP Protocol HTTP Endpoint
# ============================================================================

@app.post("/mcp")
async def mcp_endpoint(request: MCPRequest) -> MCPResponse:
    """MCP protocol endpoint over HTTP"""
    
    try:
        # Handle initialize
        if request.method == "initialize":
            return MCPResponse(
                jsonrpc="2.0",
                id=request.id,
                result={
                    "protocolVersion": "2024-11-05",
                    "serverInfo": {
                        "name": "TFNR Embed Server - HTTP",
                        "version": "1.0.0"
                    },
                    "capabilities": {
                        "tools": {}
                    }
                }
            )
        
        # Handle tools/list
        elif request.method == "tools/list":
            return MCPResponse(
                jsonrpc="2.0",
                id=request.id,
                result={
                    "tools": [
                        {
                            "name": "list_documents",
                            "description": "List all documents in the embedding database with their chunk counts",
                            "inputSchema": {
                                "type": "object",
                                "properties": {},
                                "required": []
                            }
                        },
                        {
                            "name": "add_file",
                            "description": "Add a file to the embedding database by reading and chunking it",
                            "inputSchema": {
                                "type": "object",
                                "properties": {
                                    "path": {"type": "string", "description": "Path to the file to add"}
                                },
                                "required": ["path"]
                            }
                        },
                        {
                            "name": "remove_file",
                            "description": "Remove all chunks for a specific file from the database",
                            "inputSchema": {
                                "type": "object",
                                "properties": {
                                    "path": {"type": "string", "description": "Path to the file to remove"}
                                },
                                "required": ["path"]
                            }
                        },
                        {
                            "name": "clear_database",
                            "description": "Clear all documents from the embedding database",
                            "inputSchema": {
                                "type": "object",
                                "properties": {},
                                "required": []
                            }
                        },
                        {
                            "name": "reembed_file",
                            "description": "Remove and re-embed a file with fresh embeddings",
                            "inputSchema": {
                                "type": "object",
                                "properties": {
                                    "path": {"type": "string", "description": "Path to the file to re-embed"}
                                },
                                "required": ["path"]
                            }
                        }
                    ]
                }
            )
        
        # Handle tools/call
        elif request.method == "tools/call":
            tool_name = request.params.get("name")
            arguments = request.params.get("arguments", {})
            
            # Route to appropriate tool function
            if tool_name == "list_documents":
                result = list_documents_tool()
            elif tool_name == "add_file":
                result = add_file_tool(arguments.get("path"))
            elif tool_name == "remove_file":
                result = remove_file_tool(arguments.get("path"))
            elif tool_name == "clear_database":
                result = clear_database_tool()
            elif tool_name == "reembed_file":
                result = reembed_file_tool(arguments.get("path"))
            else:
                return MCPResponse(
                    jsonrpc="2.0",
                    id=request.id,
                    error={"code": -32601, "message": f"Tool not found: {tool_name}"}
                )
            
            return MCPResponse(
                jsonrpc="2.0",
                id=request.id,
                result={"content": [{"type": "text", "text": str(result)}]}
            )
        
        else:
            return MCPResponse(
                jsonrpc="2.0",
                id=request.id,
                error={"code": -32601, "message": "Method not found"}
            )
    
    except Exception as e:
        return MCPResponse(
            jsonrpc="2.0",
            id=request.id,
            error={"code": -32603, "message": f"Internal error: {str(e)}"}
        )

# ============================================================================
# Health Check and Info Endpoints
# ============================================================================

@app.get("/")
async def root():
    return {
        "name": "TFNR Embed MCP Server - HTTP Transport",
        "version": "1.0.0",
        "mcp_endpoint": "/mcp",
        "description": "Exact same functionality as embed_mcp_server.py but with HTTP transport",
        "tools": [
            "list_documents",
            "add_file",
            "remove_file",
            "clear_database",
            "reembed_file"
        ]
    }

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "server": "TFNR Embed MCP Server - HTTP",
        "database": "connected",
        "model": "loaded"
    }

# ============================================================================
# Main Entry Point
# ============================================================================

if __name__ == "__main__":
    print("=" * 80)
    print("🚀 TFNR Embed MCP Server - HTTP Transport")
    print("=" * 80)
    print("📦 Server: TFNR Embed Server")
    print("🌐 Transport: HTTP (instead of stdio)")
    print("🔗 MCP Endpoint: http://localhost:8001/mcp")
    print("💊 Health Check: http://localhost:8001/health")
    print("📋 Server Info: http://localhost:8001/")
    print("=" * 80)
    print("✅ Starting server on port 8001...")
    print()
    
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")
