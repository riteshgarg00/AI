"""
TFNR Server - MCP Version  
Combines all TFNR functionality with enhanced client features
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import json
import os
import requests
import numpy as np
from typing import Dict, Any, Optional, List, Tuple
from fastmcp import FastMCP
from sentence_transformers import SentenceTransformer

# Import database client
try:
    from core.db_client import DatabaseClient
    db = DatabaseClient()
except ImportError:
    print("Warning: db_client not found, some features may not work")
    db = None

# Load sentence transformer model for semantic search
try:
    model = SentenceTransformer("/home/rgarg.ctr/MCPClientServer/MCPClientServer/all-MiniLM-L6-v2-main")
except Exception as e:
    print(f"Warning: Could not load sentence transformer model: {e}")
    model = None

# Initialize MCP server
mcp = FastMCP("TFNR MCP Server")

# Configuration
TFNR_BASE_URL = "https://e2e1-admin-api-tfnregistry.tfnregistrypoc.com/v3/ip/admin"

# TFNR Parameter Processing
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


# TFNR Debugger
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
        # Search endpoints typically use PUT for new searches
        return 'PUT' if 'PUT' in available_methods else available_methods[0]
    
    if '/session' in endpoint:
        # Session endpoints typically use POST for opening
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
    
    # Check if there's only one meaningful method (exclude GET for polling)
    meaningful_methods = [m for m in methods.keys() 
                         if isinstance(methods[m], dict) and 
                         not (m.upper() == 'GET' and 'polling' in methods[m].get('description', '').lower())]
    
    if len(meaningful_methods) == 1:
        confidence = 0.98  # Very high confidence for single method endpoints
    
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

# Include all helper functions (same as query_mcp_server.py)
def extract_api_info_enhanced(swagger_spec, endpoint, method):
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

def find_matching_apis_enhanced(swagger_spec, query_text):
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
                            'similarity': score / max(len(query_words), 1),  # Normalize score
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


# Enhanced MCP Tools

# Helper function used by wrapper tools (not exposed as MCP tool)
def tfnr_api_call_enhanced(query: str, user_inputs: dict, auth_token: str, 
                          roid: str = None, accept_version: str = "3.10", 
                          debug_mode: bool = False, dry_run: bool = False) -> dict[str, Any]:
    """Enhanced smart API call with advanced validation, debugging, and comprehensive error handling"""
    if not TFNR_SPEC:
        return {"error": "TFNR API specification not loaded"}
    
    try:
        # Find matching API with smart method selection
        matching_apis = find_matching_apis_enhanced(TFNR_SPEC, query)
        if not matching_apis:
            return {
                "success": False,
                "error": "No matching APIs found for your query",
                "suggestions": [
                    "Try different keywords",
                    "Be more specific about the operation you want to perform",
                    "Check the API documentation for available endpoints"
                ],
                "search_tips": [
                    "Use action words: 'search random numbers', 'create session', 'reserve numbers'",
                    "Be specific about intent: 'new search' vs 'get results'", 
                    "Try combinations: 'search random 833 numbers', 'open new session'"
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
        api_info, error = extract_api_info_enhanced(TFNR_SPEC, endpoint, method)
        if error:
            return {"success": False, "error": error}
        
        # Enhanced parameter processing
        organized_params = EnhancedTFNRParameterProcessor.validate_and_organize_parameters(
            user_inputs, api_info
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
                    "summary": best_match['summary'],
                    "similarity_score": best_match.get('similarity', 0)
                },
                "enhancement_info": {
                    "validation_performed": True,
                    "type_conversion_attempted": True,
                    "parameter_organization": "Enhanced processing used"
                }
            }
            
            if debug_mode:
                response["debug_info"] = EnhancedTFNRDebugger.generate_debug_info(
                    endpoint, method, api_info, organized_params, user_inputs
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
            'Authorization': f'Bearer {auth_token}',
            'Accept-Version': accept_version,
            'Content-Type': 'application/json'
        }
        
        if roid:
            request_headers['ROID'] = roid
        
        # Add custom headers
        request_headers.update(organized_params['headers'])
        
        # Check if this is a dry run (return request JSON without making actual call)
        if dry_run:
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
                "body_generated": organized_params['body'],
                "validation_passed": True,
                "enhancement_applied": True
            },
            "enhancement_info": {
                "advanced_validation": True,
                "smart_type_conversion": True,
                "comprehensive_error_handling": True,
                "parameter_organization": "Enhanced processing",
                "smart_method_selection": method_selection_info
            }
        }
        
        if debug_mode:
            result["debug_info"] = EnhancedTFNRDebugger.generate_debug_info(
                endpoint, method, api_info, organized_params, user_inputs
            )
        
        return result
        
    except requests.RequestException as e:
        return {
            "success": False,
            "error": f"API call failed: {str(e)}",
            "error_type": "network_error",
            "troubleshooting": [
                "Check your internet connection",
                "Verify TFNR API server is accessible",
                "Check if the auth token is valid",
                "Try again in a few moments"
            ]
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}",
            "error_type": "internal_error",
            "troubleshooting": [
                "Check the input parameters format",
                "Verify API specification is loaded",
                "Try with debug_mode=True for more details"
            ]
        }

# ============================================================================
# REMOVED TOOLS - Not needed in TFNR server (available in other servers)
# ============================================================================
# debug_api_call - Removed (debugging should use generate_api_request with dry_run)
# semantic_search - Removed (belongs to Query Server)
# add_file - Removed (belongs to Embed Server)
# ============================================================================

# ============================================================================
# TFNR API DISCOVERY & INTERACTION TOOLS
# Moved from Query Server for independent TFNR functionality
# ============================================================================

@mcp.tool()
def tfnr_api_discover(query: str) -> dict[str, Any]:
    """Discover TFNR APIs based on user query using semantic search"""
    try:
        if not db:
            return {"error": "Database client not available"}
        
        if not model:
            return {"error": "Semantic search model not available"}
        
        # Generate query embedding
        query_embedding = model.encode([query])
        
        # Search in ChromaDB using semantic similarity
        results = db.query(
            query_embeddings=query_embedding.tolist(),
            n_results=20  # Get more results
        )
        
        if not results or 'documents' not in results or not results['documents']:
            return {"error": "No API specifications found in database"}
        
        # Format results - FIXED: Safe handling of metadatas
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
            "matching_apis": matching_apis,
            "total_found": len(matching_apis)
        }
        
    except Exception as e:
        import traceback
        return {"error": f"Error discovering APIs: {str(e)}", "traceback": traceback.format_exc()}

@mcp.tool()
def tfnr_api_details(endpoint: str, method: str = "GET") -> dict[str, Any]:
    """Get detailed information about a specific TFNR API endpoint"""
    try:
        if not db:
            return {"error": "Database client not available"}
        
        # Load TFNR API spec from database
        data = db.get_all()
        if not data or 'metadatas' not in data:
            return {"error": "No TFNR API specification found"}
        
        # Find and reconstruct TFNR_APIs_Admin.json from chunks
        tfnr_chunks = []
        tfnr_path = None
        for i, meta in enumerate(data['metadatas']):
            if 'TFNR_APIs_Admin.json' in meta.get('path', ''):
                tfnr_chunks.append(data['documents'][i])
                tfnr_path = meta.get('path', '')
        
        if not tfnr_chunks:
            return {"error": "TFNR_APIs_Admin.json not found"}
        
        # Read the full file directly instead of relying on chunks
        if tfnr_path and os.path.exists(tfnr_path):
            try:
                with open(tfnr_path, 'r', encoding='utf-8') as f:
                    tfnr_spec_text = f.read()
            except Exception as e:
                return {"error": f"Could not read TFNR spec file: {str(e)}"}
        else:
            # Fallback to reconstructing from chunks (may be incomplete)
            tfnr_spec_text = ''.join(tfnr_chunks)
        
        # Parse and extract API details
        try:
            swagger_spec = json.loads(tfnr_spec_text)
        except json.JSONDecodeError as e:
            return {"error": f"Invalid JSON in TFNR spec: {str(e)}"}
        
        paths = swagger_spec.get('paths', {})
        if endpoint not in paths:
            return {"error": f"Endpoint {endpoint} not found"}
        
        method_lower = method.lower()
        if method_lower not in paths[endpoint]:
            return {"error": f"Method {method} not found for endpoint {endpoint}"}
        
        api_details = paths[endpoint][method_lower]
        
        # Extract parameters
        parameters = api_details.get('parameters', [])
        path_params = [p for p in parameters if p.get('in') == 'path']
        query_params = [p for p in parameters if p.get('in') == 'query']
        header_params = [p for p in parameters if p.get('in') == 'header']
        
        # Extract request body schema
        request_body = api_details.get('requestBody', {})
        body_schema = None
        if request_body:
            content = request_body.get('content', {})
            json_content = content.get('application/json', {})
            if json_content:
                body_schema = json_content.get('schema', {})
        
        return {
            "endpoint": endpoint,
            "method": method.upper(),
            "summary": api_details.get('summary', ''),
            "description": api_details.get('description', ''),
            "parameters": parameters,
            "path_params": path_params,
            "query_params": query_params,
            "header_params": header_params,
            "body_schema": body_schema,
            "responses": api_details.get('responses', {}),
            "tags": api_details.get('tags', [])
        }
        
    except Exception as e:
        return {"error": f"Error getting API details: {str(e)}"}

@mcp.tool()
def tfnr_api_call(endpoint: str, method: str, auth_token: str, path_params: dict = None, 
                 query_params: dict = None, headers: dict = None, body: dict = None, 
                 roid: str = None, accept_version: str = "3.10") -> dict[str, Any]:
    """Execute a TFNR API call with the provided parameters (direct call, not smart/enhanced)"""
    try:
        if not db:
            return {"error": "Database client not available"}
        
        # Load TFNR API spec to get base URL
        data = db.get_all()
        if not data or 'metadatas' not in data:
            return {"error": "No TFNR API specification found"}
        
        # Find TFNR_APIs_Admin.json
        tfnr_path = None
        for i, meta in enumerate(data['metadatas']):
            if 'TFNR_APIs_Admin.json' in meta.get('path', ''):
                tfnr_path = meta.get('path', '')
                break
        
        if not tfnr_path or not os.path.exists(tfnr_path):
            return {"error": "TFNR_APIs_Admin.json not found"}
        
        # Read and parse the specification for base URL
        with open(tfnr_path, 'r', encoding='utf-8') as f:
            swagger_spec = json.loads(f.read())
        
        # Build request URL
        host = swagger_spec.get('host', 'e2e1-admin-api-tfnregistry.tfnregistrypoc.com')
        base_path = swagger_spec.get('basePath', '/v3/ip/admin')
        base_url = f"https://{host}{base_path}"
        
        # Replace path parameters in endpoint
        final_endpoint = endpoint
        if path_params:
            for param_name, param_value in path_params.items():
                placeholder = f"{{{param_name}}}"
                final_endpoint = final_endpoint.replace(placeholder, str(param_value))
        
        # Build full URL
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
        
        # Make the API call
        response = requests.request(
            method=method.upper(),
            url=full_url,
            headers=request_headers,
            params=query_params or {},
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
                "method": method.upper(),
                "headers": {k: v for k, v in request_headers.items() if k != 'Authorization'},
                "params": query_params or {},
                "body": body
            }
        }
        
    except requests.RequestException as e:
        return {
            "error": f"API call failed: {str(e)}",
            "success": False
        }
    except Exception as e:
        return {"error": f"Error executing API call: {str(e)}"}

# ============================================================================
# ALIGNED MCP TOOLS - Match HTTP version (tfnr_mcp_http.py)
# Enhanced tools: generate_api_request and execute_api_call
# ============================================================================

@mcp.tool()
def generate_api_request(query: str, user_inputs: dict, auth_token: str,
                        roid: str = None, accept_version: str = "3.10") -> dict[str, Any]:
    """Generate JSON request for TFNR API call (without executing) - Use this to build and validate API requests
    
    Args:
        query: Natural language query to find the API (e.g., 'get session details', 'create user')
        user_inputs: Parameters for the API call (e.g., {"sessionId": "123", "username": "john"})
        auth_token: Authentication token for the API
        roid: ROID header (optional)
        accept_version: API version (default: "3.10")
    
    Returns:
        dict: Generated request details with validation info (dry run - no actual API call made)
    """
    # Call the core function with dry_run=True and debug_mode=True
    return tfnr_api_call_enhanced(
        query=query,
        user_inputs=user_inputs,
        auth_token=auth_token,
        roid=roid,
        accept_version=accept_version,
        debug_mode=True,  # Always show debug info for request generation
        dry_run=True  # Never execute, just generate request
    )

@mcp.tool()
def execute_api_call(query: str, user_inputs: dict, auth_token: str,
                    roid: str = None, accept_version: str = "3.10", 
                    debug_mode: bool = False) -> dict[str, Any]:
    """Execute TFNR API call - Finds API by natural language query, builds request, and makes the actual HTTP call
    
    Args:
        query: Natural language query to find the API (e.g., 'get session details', 'list users')
        user_inputs: Parameters for the API call
        auth_token: Authentication token for the API
        roid: ROID header (optional)
        accept_version: API version (default: "3.10")
        debug_mode: Enable detailed debug output (default: False)
    
    Returns:
        dict: API response with request details and debugging information if enabled
    """
    # Call the core function with dry_run=False to execute the actual API call
    return tfnr_api_call_enhanced(
        query=query,
        user_inputs=user_inputs,
        auth_token=auth_token,
        roid=roid,
        accept_version=accept_version,
        debug_mode=debug_mode,
        dry_run=False  # Actually execute the API call
    )

if __name__ == "__main__":
    print("=" * 80)
    print("🚀 TFNR MCP Server - stdio Transport")
    print("=" * 80)
    print("📦 Server: TFNR MCP Server")
    print("🌐 Transport: stdio (MCP over JSON-RPC 2.0)")
    print("🛠️  Tools: 2 MCP tools (aligned with HTTP version)")
    print("   1. generate_api_request - Generate JSON for API (dry run)")
    print("   2. execute_api_call - Execute API with HTTP request")
    print("✨ Pure MCP Protocol: JSON-RPC 2.0 over stdio")
    print("📜 MCP Version: 2024-11-05")
    print("=" * 80)
    print("✅ Starting server...")
    print()
    mcp.run()

