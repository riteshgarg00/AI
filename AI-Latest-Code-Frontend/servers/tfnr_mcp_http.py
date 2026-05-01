"""
TFNR MCP Server - HTTP Transport
Pure MCP protocol server for TFNR API operations
"""

import sys
import os
# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import requests
import numpy as np
from typing import Dict, Any, Optional, List, Tuple
from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
import uvicorn
from pathlib import Path
from sentence_transformers import SentenceTransformer


# MCP Protocol Models (JSON-RPC 2.0)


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

# Import database client
try:
    from core.db_client import DatabaseClient
    db = DatabaseClient()
except ImportError as e:
    print(f"Warning: db_client not found, some features may not work: {e}")
    db = None

# Load sentence transformer model for semantic search
try:
    model = SentenceTransformer("/home/rgarg.ctr/MCPClientServer/MCPClientServer/all-MiniLM-L6-v2-main")
except Exception as e:
    print(f"Warning: Could not load sentence transformer model: {e}")
    model = None

app = FastAPI(title="TFNR MCP Server - HTTP", version="2.0.0")

# Configuration
TFNR_BASE_URL = "https://e2e1-admin-api-tfnregistry.tfnregistrypoc.com/v3/ip/admin"


# Enhanced Request Models
class TFNRAPIDiscoverRequest(BaseModel):
    query: str

class TFNRAPIDetailsRequest(BaseModel):
    endpoint: str
    method: str = "GET"

class TFNRAPICallRequest(BaseModel):
    endpoint: str
    method: str
    auth_token: str
    path_params: Optional[Dict] = None
    query_params: Optional[Dict] = None
    headers: Optional[Dict] = None
    body: Optional[Dict] = None
    roid: Optional[str] = None
    accept_version: str = "3.10"

class EnhancedTFNRAPICallRequest(BaseModel):
    query: str
    user_inputs: Dict[str, Any]
    auth_token: str
    roid: Optional[str] = None
    accept_version: str = "3.10"
    debug_mode: bool = False
    dry_run: bool = False  # If true, return request JSON without making actual API call

class SearchRequest(BaseModel):
    query: str
    top_k: int = 5

class FileRequest(BaseModel):
    file_path: str
    metadata: Optional[Dict] = None

class DebugAPICallRequest(BaseModel):
    query: str
    user_inputs: Dict[str, Any]
    auth_token: str


# Enhanced TFNR Parameter Processing
class EnhancedTFNRParameterProcessor:
    """Enhanced parameter processing with client-side logic"""
    
    @staticmethod
    def validate_and_organize_parameters(user_inputs: Dict, api_info: Dict) -> Dict[str, Any]:
        """Enhanced parameter organization with validation"""
        path_params = {}
        query_params = {}
        headers = {}
        body = {}
        validation_errors = []
        
        # Process path parameters with enhanced validation
        for param in api_info.get('path_params', []):
            param_name = param.get('name')
            if param_name in user_inputs:
                value = user_inputs[param_name]
                
                # Enhanced type conversion and validation
                validated_value, error = EnhancedTFNRParameterProcessor._validate_parameter(
                    value, param
                )
                if error:
                    validation_errors.append(f"Path parameter '{param_name}': {error}")
                else:
                    path_params[param_name] = validated_value
            elif param.get('required', False):
                validation_errors.append(f"Required path parameter '{param_name}' is missing")
        
        # Process query parameters with enhanced validation  
        for param in api_info.get('query_params', []):
            param_name = param.get('name')
            if param_name in user_inputs:
                value = user_inputs[param_name]
                
                validated_value, error = EnhancedTFNRParameterProcessor._validate_parameter(
                    value, param
                )
                if error:
                    validation_errors.append(f"Query parameter '{param_name}': {error}")
                else:
                    query_params[param_name] = validated_value
            elif param.get('required', False):
                validation_errors.append(f"Required query parameter '{param_name}' is missing")
        
        # Process header parameters (enhanced)
        for param in api_info.get('header_params', []):
            param_name = param.get('name')
            if param_name in user_inputs and param_name.lower() != 'authorization':
                headers[param_name] = user_inputs[param_name]
        
        # Enhanced body processing
        method = api_info.get('method', 'GET')
        if method in ['POST', 'PUT', 'PATCH']:
            # Build body from schema with enhanced validation
            body_schema = api_info.get('body_schema')
            if body_schema:
                body, body_errors = EnhancedTFNRParameterProcessor._build_body_from_schema(
                    user_inputs, body_schema
                )
                validation_errors.extend(body_errors)
            else:
                # Fallback: use remaining inputs as body
                body = {k: v for k, v in user_inputs.items() 
                       if k not in path_params and k not in query_params 
                       and k not in headers and k != 'auth_token'}
        
        return {
            'path_params': path_params,
            'query_params': query_params,
            'headers': headers,
            'body': body,
            'validation_errors': validation_errors
        }
    
    @staticmethod
    def _validate_parameter(value: Any, param: Dict) -> Tuple[Any, Optional[str]]:
        """Enhanced parameter validation with type conversion"""
        param_type = param.get('type', 'string')
        param_name = param.get('name', 'unknown')
        
        try:
            if param_type == 'integer':
                if isinstance(value, str):
                    return int(value), None
                elif isinstance(value, (int, float)):
                    return int(value), None
                else:
                    return value, f"Cannot convert to integer"
                    
            elif param_type == 'number':
                if isinstance(value, str):
                    return float(value), None
                elif isinstance(value, (int, float)):
                    return float(value), None
                else:
                    return value, f"Cannot convert to number"
                    
            elif param_type == 'boolean':
                if isinstance(value, str):
                    return value.lower() in ['true', '1', 'yes', 'on'], None
                elif isinstance(value, bool):
                    return value, None
                else:
                    return bool(value), None
                    
            else:  # string or other
                return str(value), None
                
        except (ValueError, TypeError) as e:
            return value, f"Validation error: {str(e)}"
    
    @staticmethod
    def _build_body_from_schema(user_inputs: Dict, schema: Dict) -> Tuple[Dict, List[str]]:
        """Enhanced body building from OpenAPI schema"""
        body = {}
        errors = []
        
        if schema.get('type') == 'object':
            properties = schema.get('properties', {})
            required = schema.get('required', [])
            
            for prop_name, prop_schema in properties.items():
                if prop_name in user_inputs:
                    value = user_inputs[prop_name]
                    
                    # Enhanced type conversion for body properties
                    prop_type = prop_schema.get('type', 'string')
                    if prop_type == 'integer':
                        try:
                            body[prop_name] = int(value)
                        except (ValueError, TypeError):
                            errors.append(f"Body property '{prop_name}' must be an integer")
                    elif prop_type == 'number':
                        try:
                            body[prop_name] = float(value)
                        except (ValueError, TypeError):
                            errors.append(f"Body property '{prop_name}' must be a number")
                    elif prop_type == 'boolean':
                        if isinstance(value, str):
                            body[prop_name] = value.lower() in ['true', '1', 'yes', 'on']
                        else:
                            body[prop_name] = bool(value)
                    else:
                        body[prop_name] = value
                        
                elif prop_name in required:
                    errors.append(f"Required body property '{prop_name}' is missing")
        
        return body, errors


# Enhanced TFNR Debugger
class EnhancedTFNRDebugger:
    """Enhanced debugging with detailed analysis"""
    
    @staticmethod
    def generate_debug_info(endpoint: str, method: str, api_info: Dict, 
                           organized_params: Dict, user_inputs: Dict) -> Dict[str, Any]:
        """Generate comprehensive debug information"""
        debug_info = {
            "api_details": {
                "endpoint": endpoint,
                "method": method,
                "summary": api_info.get('summary', 'No summary'),
                "description": api_info.get('description', 'No description')
            },
            "parameter_analysis": {},
            "request_construction": {},
            "validation_results": organized_params.get('validation_errors', []),
            "troubleshooting_tips": []
        }
        
        # Parameter analysis
        debug_info["parameter_analysis"] = {
            "path_params_found": len(organized_params['path_params']),
            "query_params_found": len(organized_params['query_params']),
            "headers_found": len(organized_params['headers']),
            "body_properties": len(organized_params['body']) if organized_params['body'] else 0,
            "unused_inputs": [k for k in user_inputs.keys() 
                            if k not in organized_params['path_params'] 
                            and k not in organized_params['query_params']
                            and k not in organized_params['headers']
                            and k not in organized_params['body']
                            and k != 'auth_token']
        }
        
        # Request construction analysis
        final_endpoint = endpoint
        for param_name, param_value in organized_params['path_params'].items():
            placeholder = f"{{{param_name}}}"
            if placeholder in endpoint:
                final_endpoint = final_endpoint.replace(placeholder, str(param_value))
        
        debug_info["request_construction"] = {
            "original_endpoint": endpoint,
            "final_endpoint": final_endpoint,
            "path_replacements": organized_params['path_params'],
            "query_string": "&".join([f"{k}={v}" for k, v in organized_params['query_params'].items()]),
            "has_body": bool(organized_params['body'])
        }
        
        # Generate troubleshooting tips
        tips = []
        if organized_params['validation_errors']:
            tips.append("Fix validation errors before making the API call")
        if debug_info["parameter_analysis"]["unused_inputs"]:
            tips.append("Check if unused inputs should be included in the request")
        if "{" in final_endpoint:
            tips.append("Some path parameters may be missing - check for remaining {placeholders}")
        if method in ['POST', 'PUT', 'PATCH'] and not organized_params['body']:
            tips.append(f"{method} requests typically require a request body")
            
        debug_info["troubleshooting_tips"] = tips
        
        return debug_info


# Enhanced API Selection Logic
def _determine_primary_method(endpoint: str, methods: Dict, query_text: str) -> str:
    """Determine the primary/standalone method for an endpoint based on intent analysis"""
    query_lower = query_text.lower()
    available_methods = [m.upper() for m in methods.keys() if isinstance(methods[m], dict)]
    
    # Method priority rules based on common usage patterns
    method_priorities = {
        'PUT': 0,  # Primary action method (create/update/search)
        'POST': 1, # Secondary action method
        'GET': 2,  # Retrieval method
        'DELETE': 3 # Deletion method
    }
    
    # Intent-based method selection
    intent_method_map = {
        'search': 'PUT',      # Search operations typically use PUT in TFNR
        'find': 'PUT',
        'random': 'PUT',      # Random search uses PUT
        'reserve': 'PUT',     # Reserve operations use PUT
        'create': 'POST',     # Create operations use POST
        'add': 'POST',
        'update': 'PUT',      # Update operations use PUT
        'modify': 'PUT',
        'get': 'GET',         # Get operations use GET
        'retrieve': 'GET',    # Retrieve operations use GET
        'fetch': 'GET',
        'delete': 'DELETE',   # Delete operations use DELETE
        'remove': 'DELETE'
    }
    
    # Check for explicit intent keywords
    for intent, method in intent_method_map.items():
        if intent in query_lower and method in available_methods:
            return method
    
    # Special case handling for specific endpoints
    if '/random' in endpoint:
        # For random endpoints, PUT is for new search, GET is for retrieval
        if any(word in query_lower for word in ['new', 'search', 'find', 'random']):
            return 'PUT' if 'PUT' in available_methods else available_methods[0]
        elif any(word in query_lower for word in ['retrieve', 'get', 'fetch', 'result']):
            return 'GET' if 'GET' in available_methods else available_methods[0]
        else:
            # Default to PUT for random search (most common use case)
            return 'PUT' if 'PUT' in available_methods else available_methods[0]
    
    if '/search' in endpoint:
        return 'PUT' if 'PUT' in available_methods else available_methods[0]
    
    if '/session' in endpoint:
        return 'POST' if 'POST' in available_methods else available_methods[0]
    
    # Default: Return method with highest priority (lowest number)
    available_methods.sort(key=lambda m: method_priorities.get(m, 99))
    return available_methods[0] if available_methods else 'GET'

def _analyze_endpoint_intent(endpoint: str, methods: Dict, query_text: str) -> Dict[str, Any]:
    """Analyze user intent and provide intelligent method selection"""
    primary_method = _determine_primary_method(endpoint, methods, query_text)
    query_lower = query_text.lower()
    
    # Confidence scoring
    confidence = 0.7  # Base confidence
    
    # Boost confidence for clear intent patterns
    intent_indicators = {
        'high': ['search', 'find', 'create', 'new', 'random'],
        'medium': ['get', 'retrieve', 'update', 'modify'],
        'low': ['api', 'endpoint', 'method']
    }
    
    for level, indicators in intent_indicators.items():
        if any(indicator in query_lower for indicator in indicators):
            if level == 'high':
                confidence = min(0.95, confidence + 0.2)
            elif level == 'medium':
                confidence = min(0.85, confidence + 0.1)
            break
    
    # Check if there's only one meaningful method
    meaningful_methods = [m for m in methods.keys() 
                         if isinstance(methods[m], dict) and 
                         not (m.upper() == 'GET' and 'polling' in methods[m].get('description', '').lower())]
    
    if len(meaningful_methods) == 1:
        confidence = 0.98
    
    return {
        'primary_method': primary_method,
        'confidence': confidence,
        'available_methods': list(methods.keys()),
        'reasoning': f"Selected {primary_method} based on endpoint pattern and query intent",
        'auto_select': confidence >= 0.8
    }

# Load TFNR API specification
def load_tfnr_spec():
    """Load TFNR API specification"""
    spec_path = Path("docs/TFNR_APIs_Admin.json")
    if spec_path.exists():
        with open(spec_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

TFNR_SPEC = load_tfnr_spec()

# Include all the helper functions from query_server_http.py
def extract_api_info(swagger_spec, endpoint, method):
    """Extract comprehensive API information from swagger spec"""
    # [Same implementation as in query_server_http.py]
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

def find_matching_apis(swagger_spec, query_text):
    """Find APIs that match the user's query using semantic and keyword matching with smart method selection"""
    try:
        paths = swagger_spec.get('paths', {})
        matches = []
        
        for endpoint, methods in paths.items():
            # Smart method selection for endpoint
            primary_method = _determine_primary_method(endpoint, methods, query_text)
            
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
                    
                    # Boost score for primary method
                    if method.upper() == primary_method:
                        score += 15
                    
                    # Word matching
                    for word in query_words:
                        if word in searchable_lower:
                            score += 2
                        
                        # Partial word matching
                        if any(word in search_word for search_word in searchable_lower.split()):
                            score += 1
                    
                    if score > 0:
                        # Add method selection intelligence
                        intent_analysis = _analyze_endpoint_intent(endpoint, methods, query_text)
                        
                        match_info = {
                            'endpoint': endpoint,
                            'method': method.upper(),
                            'summary': spec.get('summary', ''),
                            'description': spec.get('description', ''),
                            'score': score,
                            'tags': spec.get('tags', []),
                            'similarity': score / max(len(query_words), 1),
                            'is_primary_method': method.upper() == intent_analysis['primary_method'],
                            'auto_select_confidence': intent_analysis['confidence'],
                            'method_selection': intent_analysis
                        }
                        matches.append(match_info)
        
        # Enhanced sorting: primary methods first, then by score
        matches.sort(key=lambda x: (-int(x['is_primary_method']), -x['score']))
        
        # Group by endpoint and select primary methods
        endpoint_groups = {}
        for match in matches:
            endpoint = match['endpoint']
            if endpoint not in endpoint_groups:
                endpoint_groups[endpoint] = []
            endpoint_groups[endpoint].append(match)
        
        # Return primary method for each endpoint, or all if low confidence
        final_matches = []
        for endpoint, endpoint_matches in endpoint_groups.items():
            primary_match = next((m for m in endpoint_matches if m['is_primary_method']), endpoint_matches[0])
            
            # Include primary method
            final_matches.append(primary_match)
            
            # Include other methods only if confidence is low
            if primary_match['auto_select_confidence'] < 0.8:
                for match in endpoint_matches:
                    if not match['is_primary_method']:
                        final_matches.append(match)
        
        # Final sort by score
        final_matches.sort(key=lambda x: x['score'], reverse=True)
        return final_matches[:10]  # Return top 10 matches
        
    except Exception as e:
        return []


# HTTP Endpoints
@app.get("/health")
async def health_check():
    """Enhanced health check with detailed status"""
    status = {
        "status": "healthy",
        "server_type": "TFNR MCP Server",
        "version": "2.0.0",
        "features": {
            "tfnr_api_operations": True,
            "document_management": db is not None,
            "enhanced_validation": True,
            "debugging_tools": True,
            "smart_api_calls": True
        },
        "tfnr_spec_loaded": TFNR_SPEC is not None,
        "available_endpoints": 13,
        "enhanced_capabilities": [
            "Advanced parameter validation",
            "Comprehensive debugging information", 
            "Smart type conversion",
            "Enhanced error messages",
            "Request construction analysis"
        ]
    }
    return status

# ============================================================================
# REMOVED REST ENDPOINTS - Enhanced Server now uses Pure MCP Protocol only
# ============================================================================
# The following REST endpoints have been removed in favor of Pure MCP:
# - POST /tfnr_api_discover (use MCP tools/call instead)
# - POST /tfnr_api_details (use MCP tools/call instead)
# - POST /tfnr_api_call_enhanced (use execute_api_call via MCP)
# - POST /tfnr_api_call (use execute_api_call via MCP)
# - POST /debug_api_call (use generate_api_request via MCP)
# - GET /server_capabilities (use tools/list via MCP)
#
# All functionality is now available through the MCP endpoint: POST /mcp
# ============================================================================

# Keep core helper functions as regular Python functions (not REST endpoints)

async def tfnr_api_discover_tool(query: str):
    """Discover TFNR APIs using semantic search - Pure function for MCP"""
    if not db:
        return {"error": "Database client not available"}
    
    if not model:
        return {"error": "Sentence transformer model not loaded"}
    
    try:
        # Generate query embedding
        query_embedding = model.encode([query])
        
        # Search in ChromaDB using semantic similarity
        results = db.query(
            query_embeddings=query_embedding.tolist(),
            n_results=20  # Get more results
        )
        
        if not results or 'documents' not in results or not results['documents']:
            return {"error": "No API specifications found in database"}
        
        # Format results
        matching_apis = []
        documents = results.get('documents', [[]])[0]
        metadatas = results.get('metadatas', [[]])[0] if results.get('metadatas') else [{}] * len(documents)
        distances = results.get('distances', [[]])[0] if results.get('distances') else [0] * len(documents)
        
        for i in range(len(documents)):
            metadata = metadatas[i] if i < len(metadatas) else {}
            distance = distances[i] if i < len(distances) else 0
            
            # Extract API info from metadata or document text
            api_info = {
                "endpoint": metadata.get('endpoint', 'Unknown'),
                "method": metadata.get('method', 'Unknown'),
                "summary": metadata.get('summary', documents[i][:100] if i < len(documents) else 'No summary'),
                "similarity": 1 - distance  # Convert distance to similarity
            }
            matching_apis.append(api_info)
        
        return {
            "query": query,
            "results": matching_apis,
            "total_results": len(matching_apis)
        }
        
    except Exception as e:
        import traceback
        return {"error": f"Search failed: {str(e)}", "traceback": traceback.format_exc()}

async def tfnr_api_call_tool(
    endpoint: str,
    method: str,
    auth_token: str,
    path_params: Optional[Dict] = None,
    query_params: Optional[Dict] = None,
    headers: Optional[Dict] = None,
    body: Optional[Dict] = None,
    roid: Optional[str] = None,
    accept_version: str = "3.10"
):
    """Make a direct TFNR API call - Pure function for MCP"""
    try:
        # Build request URL
        host = TFNR_SPEC.get('host', 'e2e1-admin-api-tfnregistry.tfnregistrypoc.com')
        base_path = TFNR_SPEC.get('basePath', '/v3/ip/admin')
        base_url = f"https://{host}{base_path}"
        
        # Replace path parameters in endpoint
        final_endpoint = endpoint
        if path_params:
            for param_name, param_value in path_params.items():
                placeholder = f"{{{param_name}}}"
                final_endpoint = final_endpoint.replace(placeholder, str(param_value))
        
        full_url = f"{base_url}{final_endpoint}"
        
        # Prepare headers
        request_headers = {
            'Authorization': f'Bearer {auth_token}',
            'Accept-Version': accept_version,
            'Content-Type': 'application/json'
        }
        
        if roid:
            request_headers['ROID'] = roid
        
        if headers:
            request_headers.update(headers)
        
        # Make API call
        response = requests.request(
            method=method,
            url=full_url,
            headers=request_headers,
            params=query_params,
            json=body if body else None,
            timeout=30
        )
        
        # Parse response
        try:
            response_json = response.json()
        except:
            response_json = response.text
        
        return {
            "success": response.status_code < 400,
            "status_code": response.status_code,
            "response": response_json,
            "request_details": {
                "url": full_url,
                "method": method,
                "endpoint": endpoint,
                "path_params": path_params,
                "query_params": query_params
            }
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"API call failed: {str(e)}",
            "request_details": {
                "endpoint": endpoint,
                "method": method
            }
        }

async def tfnr_api_details_tool(endpoint: str, method: str = "GET"):
    """Enhanced API details with comprehensive information - Pure function for MCP"""
    if not TFNR_SPEC:
        return {"error": "TFNR API specification not loaded"}
    
    api_info, error = extract_api_info(TFNR_SPEC, endpoint, method)
    if error:
        return {"error": error}
    
    # Enhanced response with additional metadata
    return {
        "api_info": api_info,
        "usage_examples": {
            "curl_example": f"curl -X {method} '{TFNR_BASE_URL}{endpoint}'",
            "parameter_count": {
                "path": len(api_info.get('path_params', [])),
                "query": len(api_info.get('query_params', [])),
                "header": len(api_info.get('header_params', [])),
                "body_properties": 1 if api_info.get('body_schema') else 0
            }
        },
        "implementation_notes": {
            "requires_auth": True,
            "supports_roid": any(p.get('name', '').lower() == 'roid' 
                               for p in api_info.get('header_params', [])),
            "method_category": "read" if method == "GET" else "write"
        }
    }

async def tfnr_api_call_enhanced_tool(request: EnhancedTFNRAPICallRequest):
    """Enhanced smart API call with advanced validation and debugging - Pure function for MCP"""
    if not TFNR_SPEC:
        return {"success": False, "error": "TFNR API specification not loaded"}
    
    try:
        # Find matching API
        matching_apis = find_matching_apis(TFNR_SPEC, request.query)
        if not matching_apis:
            return {
                "success": False,
                "error": "No matching APIs found for your query",
                "suggestions": [
                    "Try different keywords",
                    "Be more specific about the operation you want to perform",
                    "Check the API documentation for available endpoints"
                ]
            }
        
        # Use best match with automatic method selection
        best_match = matching_apis[0]
        endpoint = best_match['endpoint']
        method = best_match['method']
        
        # Method selection intelligence info
        method_selection_info = {
            "auto_selected": best_match.get('is_primary_method', False),
            "confidence": best_match.get('auto_select_confidence', 0),
            "reasoning": best_match.get('method_selection', {}).get('reasoning', 'Standard selection'),
            "available_methods": best_match.get('method_selection', {}).get('available_methods', [method])
        }
        
        # Get detailed API information
        api_info, error = extract_api_info(TFNR_SPEC, endpoint, method)
        if error:
            return {"success": False, "error": error}
        
        # Enhanced parameter processing
        organized_params = EnhancedTFNRParameterProcessor.validate_and_organize_parameters(
            request.user_inputs, api_info
        )
        
        # Check for validation errors
        if organized_params['validation_errors']:
            response = {
                "success": False,
                "error": "Parameter validation failed",
                "validation_errors": organized_params['validation_errors'],
                "api_discovered": {
                    "endpoint": endpoint,
                    "method": method,
                    "summary": best_match['summary']
                }
            }
            
            if request.debug_mode:
                response["debug_info"] = EnhancedTFNRDebugger.generate_debug_info(
                    endpoint, method, api_info, organized_params, request.user_inputs
                )
            
            return response
        
        # Build request URL
        host = TFNR_SPEC.get('host', 'e2e1-admin-api-tfnregistry.tfnregistrypoc.com')
        base_path = TFNR_SPEC.get('basePath', '/v3/ip/admin')
        base_url = f"https://{host}{base_path}"
        
        # Replace path parameters
        final_endpoint = endpoint
        for param_name, param_value in organized_params['path_params'].items():
            placeholder = f"{{{param_name}}}"
            final_endpoint = final_endpoint.replace(placeholder, str(param_value))
        
        full_url = f"{base_url}{final_endpoint}"
        
        # Prepare headers
        request_headers = {
            'Authorization': f'Bearer {request.auth_token}',
            'Accept-Version': request.accept_version,
            'Content-Type': 'application/json'
        }
        
        if request.roid:
            request_headers['ROID'] = request.roid
        
        # Add custom headers
        request_headers.update(organized_params['headers'])
        
        # Check if this is a dry run (return request JSON without making actual call)
        if request.dry_run:
            return {
                "success": True,
                "dry_run": True,
                "request_details": {
                    "method": method,
                    "url": full_url,
                    "headers": dict(request_headers),
                    "query_params": organized_params['query_params'],
                    "body": organized_params['body'],
                    "endpoint": endpoint,
                    "selected_method": method
                },
                "message": "Request JSON generated (no API call made)",
                "method_selection_info": {
                    "auto_selected": True,
                    "confidence": 1.0,
                    "reasoning": "Dry run mode - no actual API call made"
                }
            }
        
        # Make API call
        response = requests.request(
            method=method,
            url=full_url,
            headers=request_headers,
            params=organized_params['query_params'],
            json=organized_params['body'] if organized_params['body'] else None,
            timeout=30
        )
        
        # Parse response
        try:
            response_json = response.json()
        except:
            response_json = response.text
        
        result = {
            "success": response.status_code < 400,
            "status_code": response.status_code,
            "response": response_json,
            "api_discovered": {
                "endpoint": endpoint,
                "method": method,
                "summary": best_match['summary'],
                "similarity_score": best_match.get('similarity', 0)
            },
            "request_details": {
                "url": full_url,
                "method": method,
                "headers": {k: v for k, v in request_headers.items() if k != 'Authorization'},
                "params": organized_params['query_params'],
                "body": organized_params['body']
            },
            "parameter_processing": {
                "path_params_used": organized_params['path_params'],
                "query_params_used": organized_params['query_params'],
                "headers_used": organized_params['headers'],
                "body_generated": organized_params['body']
            },
            "enhancement_info": {
                "smart_method_selection": method_selection_info,
                "advanced_validation": True,
                "auto_parameter_processing": True
            }
        }
        
        if request.debug_mode:
            result["debug_info"] = EnhancedTFNRDebugger.generate_debug_info(
                endpoint, method, api_info, organized_params, request.user_inputs
            )
        
        return result
        
    except requests.RequestException as e:
        return {
            "success": False,
            "error": f"API call failed: {str(e)}",
            "error_type": "network_error"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}",
            "error_type": "internal_error"
        }

# ============================================================================
# REMOVED: Original backwards compatibility endpoints
# These have been removed - all functionality available via MCP /mcp endpoint
# - /tfnr_api_call (use execute_api_call via MCP)
# - /debug_api_call (use generate_api_request via MCP)
# - /server_capabilities (use tools/list via MCP)
# - /search, /add_file (not implemented in Pure MCP version)
# ============================================================================

# ============================================================================
# MCP Protocol Endpoint (JSON-RPC 2.0 over HTTP)
# ============================================================================

@app.post("/mcp")
async def mcp_endpoint(request: MCPRequest) -> MCPResponse:
    """MCP protocol endpoint - implements JSON-RPC 2.0 over HTTP"""
    
    try:
        # Handle initialize method
        if request.method == "initialize":
            return MCPResponse(
                jsonrpc="2.0",
                id=request.id,
                result={
                    "protocolVersion": "2024-11-05",
                    "serverInfo": {
                        "name": "TFNR MCP Server - HTTP",
                        "version": "2.0.0"
                    },
                    "capabilities": {
                        "tools": {}
                    }
                }
            )
        
        # Handle tools/list method
        elif request.method == "tools/list":
            tools = [
                {
                    "name": "tfnr_api_discover",
                    "description": "Discover TFNR APIs using semantic search - Find APIs by natural language description",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "query": {"type": "string", "description": "Natural language description of what you want to do (e.g., 'get session details', 'create user')"}
                        },
                        "required": ["query"]
                    }
                },
                {
                    "name": "tfnr_api_details",
                    "description": "Get detailed information about a specific TFNR API endpoint",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "endpoint": {"type": "string", "description": "API endpoint path (e.g., '/sessions/{sessionId}')"},
                            "method": {"type": "string", "description": "HTTP method (GET, POST, PUT, DELETE)", "default": "GET"}
                        },
                        "required": ["endpoint"]
                    }
                },
                {
                    "name": "tfnr_api_call",
                    "description": "Make a direct TFNR API call with specific endpoint and parameters",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "endpoint": {"type": "string", "description": "API endpoint path"},
                            "method": {"type": "string", "description": "HTTP method", "default": "GET"},
                            "auth_token": {"type": "string", "description": "Authentication token"},
                            "path_params": {"type": "object", "description": "Path parameters"},
                            "query_params": {"type": "object", "description": "Query parameters"},
                            "headers": {"type": "object", "description": "Additional headers"},
                            "body": {"type": "object", "description": "Request body"},
                            "roid": {"type": "string", "description": "ROID header (optional)"},
                            "accept_version": {"type": "string", "description": "API version", "default": "3.10"}
                        },
                        "required": ["endpoint", "method", "auth_token"]
                    }
                },
                {
                    "name": "generate_api_request",
                    "description": "Generate JSON request for TFNR API call (without executing) - Use this to build and validate API requests",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "query": {"type": "string", "description": "Natural language query to find the API (e.g., 'get session details', 'create user')"},
                            "user_inputs": {"type": "object", "description": "Parameters for the API call (e.g., {\"sessionId\": \"123\", \"username\": \"john\"})"},
                            "auth_token": {"type": "string", "description": "Authentication token for the API"},
                            "roid": {"type": "string", "description": "ROID header (optional)"},
                            "accept_version": {"type": "string", "description": "API version", "default": "3.10"}
                        },
                        "required": ["query", "user_inputs", "auth_token"]
                    }
                },
                {
                    "name": "execute_api_call",
                    "description": "Execute TFNR API call - Finds API by natural language query, builds request, and makes the actual HTTP call",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "query": {"type": "string", "description": "Natural language query to find the API (e.g., 'get session details', 'list users')"},
                            "user_inputs": {"type": "object", "description": "Parameters for the API call"},
                            "auth_token": {"type": "string", "description": "Authentication token for the API"},
                            "roid": {"type": "string", "description": "ROID header (optional)"},
                            "accept_version": {"type": "string", "description": "API version", "default": "3.10"},
                            "debug_mode": {"type": "boolean", "description": "Enable detailed debug output", "default": False}
                        },
                        "required": ["query", "user_inputs", "auth_token"]
                    }
                }
            ]
            
            return MCPResponse(
                jsonrpc="2.0",
                id=request.id,
                result={"tools": tools}
            )
        
        # Handle tools/call method
        elif request.method == "tools/call":
            tool_name = request.params.get("name")
            arguments = request.params.get("arguments", {})
            
            # Route to appropriate tool function
            result = None
            
            if tool_name == "tfnr_api_discover":
                # Discover APIs using semantic search
                result = await tfnr_api_discover_tool(arguments.get("query"))
            
            elif tool_name == "tfnr_api_details":
                # Get API details
                result = await tfnr_api_details_tool(
                    arguments.get("endpoint"),
                    arguments.get("method", "GET")
                )
            
            elif tool_name == "tfnr_api_call":
                # Make direct API call
                result = await tfnr_api_call_tool(
                    endpoint=arguments.get("endpoint"),
                    method=arguments.get("method", "GET"),
                    auth_token=arguments.get("auth_token"),
                    path_params=arguments.get("path_params"),
                    query_params=arguments.get("query_params"),
                    headers=arguments.get("headers"),
                    body=arguments.get("body"),
                    roid=arguments.get("roid"),
                    accept_version=arguments.get("accept_version", "3.10")
                )
            
            elif tool_name == "generate_api_request":
                # Generate API request without executing (dry run)
                req = EnhancedTFNRAPICallRequest(
                    query=arguments.get("query"),
                    user_inputs=arguments.get("user_inputs"),
                    auth_token=arguments.get("auth_token"),
                    roid=arguments.get("roid"),
                    accept_version=arguments.get("accept_version", "3.10"),
                    debug_mode=True,  # Always enable debug for request generation
                    dry_run=True  # Never execute, just generate
                )
                result = await tfnr_api_call_enhanced_tool(req)
            
            elif tool_name == "execute_api_call":
                # Execute the API call
                req = EnhancedTFNRAPICallRequest(
                    query=arguments.get("query"),
                    user_inputs=arguments.get("user_inputs"),
                    auth_token=arguments.get("auth_token"),
                    roid=arguments.get("roid"),
                    accept_version=arguments.get("accept_version", "3.10"),
                    debug_mode=arguments.get("debug_mode", False),
                    dry_run=False  # Actually execute the API call
                )
                result = await tfnr_api_call_enhanced_tool(req)
            
            else:
                return MCPResponse(
                    jsonrpc="2.0",
                    id=request.id,
                    error={
                        "code": -32601,
                        "message": f"Tool not found: {tool_name}"
                    }
                )
            
            # Return result in MCP format
            return MCPResponse(
                jsonrpc="2.0",
                id=request.id,
                result={
                    "content": [
                        {
                            "type": "text",
                            "text": str(result)
                        }
                    ]
                }
            )
        
        else:
            return MCPResponse(
                jsonrpc="2.0",
                id=request.id,
                error={
                    "code": -32601,
                    "message": f"Method not found: {request.method}"
                }
            )
    
    except Exception as e:
        return MCPResponse(
            jsonrpc="2.0",
            id=request.id,
            error={
                "code": -32603,
                "message": f"Internal error: {str(e)}"
            }
        )

@app.get("/")
async def root():
    """Server information"""
    return {
        "name": "TFNR MCP Server - HTTP Transport",
        "version": "2.0.0",
        "mcp_endpoint": "/mcp",
        "health_endpoint": "/health",
        "description": "Pure MCP TFNR server - 2 focused tools only",
        "transport": "HTTP (JSON-RPC 2.0)",
        "tools": 2,
        "tool_list": [
            "generate_api_request - Generate JSON for TFNR API call (dry run)",
            "execute_api_call - Execute TFNR API call with HTTP request"
        ],
        "features": [
            "MCP Protocol (2024-11-05)",
            "Smart API discovery",
            "Request generation (dry run)",
            "API execution (actual HTTP calls)"
        ]
    }

if __name__ == "__main__":
    print("=" * 80)
    print("🚀 TFNR MCP Server - HTTP Transport")
    print("=" * 80)
    print("📦 Server: TFNR MCP Server")
    print("🌐 Transport: HTTP (MCP over JSON-RPC 2.0)")
    print("🔗 MCP Endpoint: http://localhost:8003/mcp")
    print("💊 Health Check: http://localhost:8003/health")
    print("📋 Server Info: http://localhost:8003/")
    print("🛠️  Tools: 2 MCP tools only")
    print("   1. generate_api_request - Generate JSON for API (dry run)")
    print("   2. execute_api_call - Execute API with HTTP request")
    print("✨ Pure MCP Protocol: JSON-RPC 2.0 over HTTP")
    print("📜 MCP Version: 2024-11-05")
    print("=" * 80)
    print("✅ Starting server on port 8003...")
    print()
    
    uvicorn.run(app, host="0.0.0.0", port=8003, log_level="info")