#!/usr/bin/env python3
"""
MCP Server for TFNR Query operations using HTTP Transport
Exact same functionality as query_mcp_server.py but with HTTP instead of stdio
"""
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Any, Optional, Dict, List
import uvicorn
import json
import numpy as np
import requests
from sentence_transformers import SentenceTransformer
from core.db_client import DatabaseClient

# Initialize FastAPI app
app = FastAPI(title="TFNR Query MCP Server - HTTP", version="2.0.0")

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
# All Tool Functions (Exact same logic as MCP server)
# ============================================================================

def semantic_search_tool(query: str, top_k: int = 5) -> list[dict[str, Any]]:
    """Perform semantic search in the document database"""
    try:
        query_embedding = model.encode([query])
        results = db.query(query_embeddings=query_embedding.tolist(), n_results=top_k)
        
        if not results or 'documents' not in results:
            return []
        
        matches = []
        for i in range(len(results['documents'][0])):
            match = {
                "text": results['documents'][0][i],
                "path": results['metadatas'][0][i].get('path', 'unknown'),
                "chunk_id": results['metadatas'][0][i].get('chunk_id', i),
                "distance": results['distances'][0][i] if 'distances' in results else 0
            }
            matches.append(match)
        return matches
    except Exception as e:
        return [{"error": str(e)}]

def document_stats_tool() -> dict[str, Any]:
    """Get statistics about documents in the database"""
    try:
        data = db.get_all()
        if not data or 'metadatas' not in data:
            return {"total_chunks": 0, "unique_files": 0}
        
        unique_files = set()
        for meta in data['metadatas']:
            path = meta.get('path', 'unknown')
            unique_files.add(path)
        
        return {
            "total_chunks": len(data['metadatas']),
            "unique_files": len(unique_files)
        }
    except Exception as e:
        return {"error": str(e)}

def load_tfnr_spec():
    """Load TFNR API specification"""
    data = db.get_all()
    if not data or 'metadatas' not in data:
        return None, "No TFNR API specification found"
    
    tfnr_path = None
    for i, meta in enumerate(data['metadatas']):
        if 'TFNR_APIs_Admin.json' in meta.get('path', ''):
            tfnr_path = meta.get('path', '')
            break
    
    if not tfnr_path or not os.path.exists(tfnr_path):
        return None, "TFNR_APIs_Admin.json not found"
    
    try:
        with open(tfnr_path, 'r', encoding='utf-8') as f:
            return json.loads(f.read()), None
    except Exception as e:
        return None, f"Error loading spec: {str(e)}"

def extract_api_info(swagger_spec, endpoint, method):
    """Extract API information from swagger spec"""
    try:
        paths = swagger_spec.get('paths', {})
        if endpoint not in paths:
            return None, f"Endpoint {endpoint} not found"
        
        method_spec = paths[endpoint].get(method.lower())
        if not method_spec:
            return None, f"Method {method} not found"
        
        parameters = method_spec.get('parameters', [])
        path_params = []
        query_params = []
        header_params = []
        body_schema = None
        
        for param in parameters:
            if isinstance(param, dict) and '$ref' in param:
                ref_path = param['$ref'].replace('#/', '').split('/')
                resolved_param = swagger_spec
                for part in ref_path:
                    resolved_param = resolved_param.get(part, {})
                param = resolved_param
            
            param_in = param.get('in')
            if param_in == 'path':
                path_params.append(param)
            elif param_in == 'query':
                query_params.append(param)
            elif param_in == 'header':
                header_params.append(param)
            elif param_in == 'body':
                body_schema = param.get('schema')
        
        request_body = method_spec.get('requestBody')
        if request_body and not body_schema:
            content = request_body.get('content', {})
            json_content = content.get('application/json', {})
            body_schema = json_content.get('schema')
        
        if body_schema and isinstance(body_schema, dict) and '$ref' in body_schema:
            ref_path = body_schema['$ref'].replace('#/', '').split('/')
            resolved_schema = swagger_spec
            for part in ref_path:
                resolved_schema = resolved_schema.get(part, {})
            body_schema = resolved_schema if resolved_schema else body_schema
        
        return {
            'endpoint': endpoint,
            'method': method.upper(),
            'summary': method_spec.get('summary', ''),
            'description': method_spec.get('description', ''),
            'path_params': path_params,
            'query_params': query_params,
            'header_params': header_params,
            'body_schema': body_schema,
            'request_body': request_body,
            'responses': method_spec.get('responses', {}),
            'tags': method_spec.get('tags', [])
        }, None
    except Exception as e:
        return None, f"Error: {str(e)}"

def find_matching_apis(swagger_spec, query_text):
    """Find APIs matching query"""
    try:
        paths = swagger_spec.get('paths', {})
        matches = []
        
        for endpoint, methods in paths.items():
            for method, spec in methods.items():
                if isinstance(spec, dict):
                    searchable_text = f"{endpoint} {method} {spec.get('summary', '')} {spec.get('description', '')}"
                    searchable_text += " " + " ".join(spec.get('tags', []))
                    
                    query_lower = query_text.lower()
                    searchable_lower = searchable_text.lower()
                    
                    score = 0
                    query_words = query_lower.split()
                    
                    if query_lower in searchable_lower:
                        score += 10
                    
                    for word in query_words:
                        if word in searchable_lower:
                            score += 2
                        if any(word in search_word for search_word in searchable_lower.split()):
                            score += 1
                    
                    if score > 0:
                        matches.append({
                            'endpoint': endpoint,
                            'method': method.upper(),
                            'summary': spec.get('summary', ''),
                            'description': spec.get('description', ''),
                            'score': score,
                            'tags': spec.get('tags', []),
                            'similarity': score / max(len(query_words), 1)
                        })
        
        matches.sort(key=lambda x: x['score'], reverse=True)
        return matches[:10]
    except Exception as e:
        return []

# ============================================================================
# REMOVED: tfnr_api_call_smart_tool - Use execute_api_call from Enhanced Server (port 8003)
# ============================================================================

@app.post("/mcp")
async def mcp_endpoint(request: MCPRequest) -> MCPResponse:
    """MCP protocol endpoint over HTTP"""
    
    try:
        if request.method == "initialize":
            return MCPResponse(
                jsonrpc="2.0",
                id=request.id,
                result={
                    "protocolVersion": "2024-11-05",
                    "serverInfo": {
                        "name": "TFNR Query Server - HTTP",
                        "version": "2.0.0"
                    },
                    "capabilities": {"tools": {}}
                }
            )
        
        elif request.method == "tools/list":
            return MCPResponse(
                jsonrpc="2.0",
                id=request.id,
                result={
                    "tools": [
                        {"name": "semantic_search", "description": "Perform semantic search in the document database",
                         "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}, "top_k": {"type": "integer", "default": 5}}, "required": ["query"]}},
                        {"name": "document_stats", "description": "Get statistics about documents in the database",
                         "inputSchema": {"type": "object", "properties": {}, "required": []}}
                    ]
                }
            )
        
        elif request.method == "tools/call":
            tool_name = request.params.get("name")
            arguments = request.params.get("arguments", {})
            
            # Route to appropriate tool function
            if tool_name == "semantic_search":
                result = semantic_search_tool(arguments.get("query"), arguments.get("top_k", 5))
            elif tool_name == "document_stats":
                result = document_stats_tool()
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
        "name": "TFNR Query MCP Server - HTTP Transport",
        "version": "2.0.0",
        "mcp_endpoint": "/mcp",
        "description": "Discovery & Information Server - Use Enhanced Server (port 8003) for API execution",
        "tools": 5
    }

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "server": "TFNR Query MCP Server - HTTP",
        "database": "connected",
        "model": "loaded"
    }

# ============================================================================
# Main Entry Point
# ============================================================================

if __name__ == "__main__":
    print("=" * 80)
    print("🚀 TFNR Query MCP Server - HTTP Transport")
    print("=" * 80)
    print("📦 Server: TFNR Query Server (Discovery & Information)")
    print("🌐 Transport: HTTP (instead of stdio)")
    print("🔗 MCP Endpoint: http://localhost:8002/mcp")
    print("💊 Health Check: http://localhost:8002/health")
    print("📋 Server Info: http://localhost:8002/")
    print("🛠️  Tools: 10 discovery and information tools")
    print("📝 Note: For API execution, use Enhanced Server (port 8003)")
    print("=" * 80)
    print("✅ Starting server on port 8002...")
    print()
    
    uvicorn.run(app, host="0.0.0.0", port=8002, log_level="info")
