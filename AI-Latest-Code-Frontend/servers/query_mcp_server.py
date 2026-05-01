"""
MCP Server for TFNR Query operations using FastMCP
"""
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import asyncio
from typing import Any
from fastmcp import FastMCP
from sentence_transformers import SentenceTransformer
from core.db_client import DatabaseClient
import os
import json
import numpy as np
import requests

# Initialize FastMCP server
mcp = FastMCP("TFNR Query Server")

# Initialize database and model
db = DatabaseClient()
model = SentenceTransformer("/home/rgarg.ctr/MCPClientServer/MCPClientServer/all-MiniLM-L6-v2-main")

@mcp.tool()
def semantic_search(query: str, top_k: int = 5) -> list[dict[str, Any]]:
    """Perform semantic search in the document database"""
    try:
        # Get query embedding
        query_embedding = model.encode([query])
        
        # Search in database
        results = db.query(
            query_embeddings=query_embedding.tolist(),
            n_results=top_k
        )
        
        if not results or 'documents' not in results:
            return []
        
        # Format results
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

@mcp.tool()
def document_stats() -> dict[str, Any]:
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

def extract_request_body_from_swagger(swagger_dict, endpoint, method):
    """Extract request body schema from Swagger/OpenAPI specification"""
    try:
        paths = swagger_dict.get('paths', {})
        if endpoint not in paths:
            return None
        method_obj = paths[endpoint].get(method.lower())
        if not method_obj:
            return None
        req_body = method_obj.get('requestBody')
        if req_body:
            content = req_body.get('content', {})
            for content_type, schema_obj in content.items():
                schema = schema_obj.get('schema')
                if schema:
                    return {"content_type": content_type, "schema": schema}
        # Swagger 2.0 style
        parameters = method_obj.get('parameters', [])
        for param in parameters:
            if param.get('in') == 'body':
                return {"content_type": "application/json", "schema": param.get('schema')}
        return None
    except Exception as e:
        return {"error": str(e)}

def extract_request_body_from_postman(postman_dict, endpoint, method):
    """Extract request body from Postman collection"""
    try:
        items = postman_dict.get('item', [])
        for item in items:
            request = item.get('request', {})
            url = request.get('url', {})
            raw_path = url.get('raw') if isinstance(url, dict) else url
            if raw_path and endpoint in raw_path and request.get('method', '').lower() == method.lower():
                body = request.get('body', {})
                if body.get('mode') == 'raw':
                    return {"content_type": body.get('options', {}).get('raw', {}).get('language', 'application/json'), "example": body.get('raw')}
                elif body.get('mode') == 'formdata':
                    return {"content_type": "multipart/form-data", "formdata": body.get('formdata')}
        return None
    except Exception as e:
        return {"error": str(e)}

# TFNR API Tools for MCP
# Helper functions for smart API functionality (copied from HTTP server)
def extract_api_info_mcp(swagger_spec, endpoint, method):
    """Extract comprehensive API information from swagger spec"""
    try:
        paths = swagger_spec.get('paths', {})
        if endpoint not in paths:
            return None, f"Endpoint {endpoint} not found"
        
        method_spec = paths[endpoint].get(method.lower())
        if not method_spec:
            return None, f"Method {method} not found for endpoint {endpoint}"
        
        # Extract parameters
        parameters = method_spec.get('parameters', [])
        path_params = []
        query_params = []
        header_params = []
        body_schema = None
        
        for param in parameters:
            if isinstance(param, dict) and '$ref' in param:
                # Resolve parameter reference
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
        
        # Also check for requestBody (OpenAPI 3.0)
        request_body = method_spec.get('requestBody')
        if request_body and not body_schema:
            content = request_body.get('content', {})
            json_content = content.get('application/json', {})
            body_schema = json_content.get('schema')
        
        # Resolve $ref in body_schema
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
        return None, f"Error extracting API info: {str(e)}"

def find_matching_apis_mcp(swagger_spec, query_text):
    """Find APIs that match the user's query using semantic and keyword matching"""
    try:
        paths = swagger_spec.get('paths', {})
        matches = []
        
        for endpoint, methods in paths.items():
            for method, spec in methods.items():
                if isinstance(spec, dict):
                    # Create searchable text
                    searchable_text = f"{endpoint} {method} {spec.get('summary', '')} {spec.get('description', '')}"
                    searchable_text += " " + " ".join(spec.get('tags', []))
                    
                    # Enhanced keyword matching with semantic scoring
                    query_lower = query_text.lower()
                    searchable_lower = searchable_text.lower()
                    
                    score = 0
                    query_words = query_lower.split()
                    
                    # Exact phrase matching gets higher score
                    if query_lower in searchable_lower:
                        score += 10
                    
                    # Word matching
                    for word in query_words:
                        if word in searchable_lower:
                            score += 2
                        
                        # Partial word matching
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
                            'similarity': score / max(len(query_words), 1)  # Normalize score
                        })
        
        # Sort by relevance score
        matches.sort(key=lambda x: x['score'], reverse=True)
        return matches[:10]  # Return top 10 matches
        
    except Exception as e:
        return []

def generate_template_from_schema_mcp(schema, definitions=None):
    """Generate a JSON template from OpenAPI schema"""
    if not schema:
        return {}
    
    if definitions is None:
        definitions = {}
    
    # Handle $ref
    if '$ref' in schema:
        ref_path = schema['$ref']
        if ref_path.startswith('#/definitions/'):
            def_name = ref_path.replace('#/definitions/', '')
            if def_name in definitions:
                return generate_template_from_schema_mcp(definitions[def_name], definitions)
        return {}
    
    schema_type = schema.get('type', 'object')
    
    if schema_type == 'object':
        template = {}
        properties = schema.get('properties', {})
        required = schema.get('required', [])
        
        for prop_name, prop_schema in properties.items():
            template[prop_name] = generate_template_from_schema_mcp(prop_schema, definitions)
            
            # Mark required fields
            if prop_name in required:
                if isinstance(template[prop_name], str) and template[prop_name].startswith('<'):
                    template[prop_name] = template[prop_name].replace('>', '_REQUIRED>')
        
        return template
    
    elif schema_type == 'array':
        items_schema = schema.get('items', {})
        return [generate_template_from_schema_mcp(items_schema, definitions)]
    
    elif schema_type == 'string':
        enum_values = schema.get('enum')
        if enum_values:
            return f"<{enum_values[0]}|{'/'.join(enum_values)}>"
        return f"<{schema.get('description', 'string_value')}>"
    
    elif schema_type == 'integer':
        return 0
    
    elif schema_type == 'number':
        return 0.0
    
    elif schema_type == 'boolean':
        return False
    
    else:
        return f"<{schema_type}_value>"

def extract_user_inputs_from_template_mcp(template, user_inputs):
    """Extract user inputs and build final JSON"""
    def fill_template(obj):
        if isinstance(obj, dict):
            result = {}
            for key, value in obj.items():
                filled_value = fill_template(value)
                if filled_value is not None:  # Only include non-None values
                    result[key] = filled_value
            return result if result else None
        
        elif isinstance(obj, list):
            if obj and len(obj) > 0:
                filled_item = fill_template(obj[0])
                return [filled_item] if filled_item is not None else []
            return []
        
        elif isinstance(obj, str) and obj.startswith('<') and obj.endswith('>'):
            # This is a placeholder
            placeholder = obj[1:-1]  # Remove < >
            
            # Handle required fields
            if placeholder.endswith('_REQUIRED'):
                placeholder = placeholder.replace('_REQUIRED', '')
            
            # Handle enum values
            if '|' in placeholder:
                options = placeholder.split('|')
                placeholder = options[0]  # Use first option as key
            
            # Look for matching user input
            for key, value in user_inputs.items():
                if key.lower() == placeholder.lower() or placeholder.lower() in key.lower():
                    return value
            
            # Try direct key match
            if placeholder in user_inputs:
                return user_inputs[placeholder]
            
            return None  # Skip if no input provided
        
        else:
            return obj
    
    return fill_template(template)

def build_json_from_inputs_mcp(api_info, user_inputs, swagger_spec=None):
    """Build JSON request body from user inputs using schema"""
    try:
        body_schema = api_info.get('body_schema')
        if not body_schema and api_info.get('request_body'):
            # Try to get schema from requestBody
            content = api_info['request_body'].get('content', {})
            json_content = content.get('application/json', {})
            body_schema = json_content.get('schema')
        
        if not body_schema:
            # No schema available, return user inputs as-is
            return user_inputs, []
        
        # Get definitions for reference resolution
        definitions = swagger_spec.get('definitions', {}) if swagger_spec else {}
        
        # Generate template from schema
        template = generate_template_from_schema_mcp(body_schema, definitions)
        
        if not template:
            return user_inputs, []
        
        # Fill template with user inputs
        filled_json = extract_user_inputs_from_template_mcp(template, user_inputs)
        
        return filled_json or {}, []
        
    except Exception as e:
        return {}, [f"Error building JSON: {str(e)}"]

# ============================================================================
# REMOVED TOOL: tfnr_api_call_smart
# Reason: Duplicate functionality - Use execute_api_call from Enhanced Server (port 8003)
# This tool has been removed to eliminate redundancy
# ============================================================================

# ============================================================================
# REMOVED: tfnr_api_call_smart - Use execute_api_call from Enhanced Server
# ============================================================================

if __name__ == "__main__":
    mcp.run()
