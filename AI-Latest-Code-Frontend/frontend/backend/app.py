#!/usr/bin/env python3
"""
Flask API Backend for MCP Frontend
Provides REST endpoints for React frontend to communicate with MCP servers
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os

# Add parent directory to import existing code
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from clients.unified_client import UnifiedMCPClient
from core.tfnr_authenticator import TFNRAuthenticator

app = Flask(__name__)
CORS(app)  # Allow React to connect from localhost:3000

# Global instances
mcp_client = None
tfnr_auth = TFNRAuthenticator()
current_llm = "phi3mini"

def get_mcp_client():
    """Get or initialize MCP client"""
    global mcp_client
    if mcp_client is None:
        print("\n" + "="*80)
        print("🚀 Initializing MCP Client for Flask API...")
        print("="*80)
        
        try:
            mcp_client = UnifiedMCPClient(llm_provider=current_llm)
            # Share the same security manager instance
            # This ensures both tfnr_auth and mcp_client.security use the same tokens
            mcp_client.security_manager = mcp_client.security  # Use the client's security manager
            print("✅ MCP Client ready!")
        except Exception as e:
            print(f"❌ Failed to initialize MCP Client: {e}")
            raise
    
    # Sync token from tfnr_auth to mcp_client.security
    # This ensures MCP tools can access TFNR when user logs in via web UI
    if tfnr_auth.has_valid_token() and tfnr_auth.get_auth_token():
        mcp_client.security.token = tfnr_auth.get_auth_token()
        mcp_client.security.username = tfnr_auth.username
    
    return mcp_client

# ============================================================================
# CHAT ENDPOINTS
# ============================================================================

@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Handle chat messages - uses unified client's conversation context
    Body: {"message": "How do I search for toll free numbers?"}
    """
    try:
        data = request.json
        message = data.get('message', '')
        
        if not message:
            return jsonify({
                'success': False,
                'error': 'Message is required'
            }), 400
        
        print(f"\n💬 Chat request: {message[:100]}...")
        
        # Use unified client's chat (manages conversation history automatically)
        client = get_mcp_client()
        response = client.chat(message)
        
        # Get conversation context size
        context_size = len(client.get_conversation_context())
        
        return jsonify({
            'success': True,
            'response': response,
            'context_size': context_size
        })
    except Exception as e:
        print(f"❌ Chat error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/chat/ai-powered', methods=['POST'])
def chat_ai_powered():
    """
    AI-Powered chat with automatic tool calling
    Works with ANY LLM (phi3mini, openai, groq, etc.)
    Uses prompt engineering to let AI decide which tools to call
    
    Body: {
        "message": "Get toll free number 8001234567",
        "provider": "phi3mini"  # any provider works
    }
    """
    try:
        data = request.json
        message = data.get('message', '')
        provider = data.get('provider', current_llm)
        
        if not message:
            return jsonify({
                'success': False,
                'error': 'Message is required'
            }), 400
        
        print(f"\n🤖 AI-Powered Chat request: {message[:100]}...")
        print(f"🔧 Using provider: {provider}")
        
        client = get_mcp_client()
        
        # Use the new chat_with_tools method (works with all LLMs)
        response = client.chat_with_tools(message)
        
        return jsonify({
            'success': True,
            'response': response,
            'mode': 'ai-powered',
            'provider': provider
        })
    except Exception as e:
        print(f"❌ AI-Powered Chat error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/chat/mode', methods=['GET'])
def get_chat_mode():
    """Get current chat mode (normal or ai-powered)"""
    try:
        client = get_mcp_client()
        is_ai = client.is_ai_agent_enabled()
        
        return jsonify({
            'success': True,
            'mode': 'ai-powered' if is_ai else 'normal',
            'ai_agent_enabled': is_ai
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/chat/clear', methods=['POST'])
def clear_chat():
    """
    Clear conversation history and start a new chat
    Returns: {"success": true, "message": "Conversation cleared"}
    """
    try:
        # Use unified client's clear method
        client = get_mcp_client()
        result = client.clear_conversation_context()
        
        print(f"\n🔄 {result['message']}")
        
        return jsonify(result)
    except Exception as e:
        print(f"❌ Clear chat error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
                # Removed the /api/help endpoint and its related code
        }), 500

@app.route('/api/api-discovery', methods=['POST'])
def api_discovery():
    """
    Smart API discovery endpoint
    Body: {"query": "toll free number search", "auto_select": false}
    """
    try:
        data = request.json
        query = data.get('query', '')
        auto_select = data.get('auto_select', True)  # Auto-select for web UI
        
        if not query:
            return jsonify({
                'success': False,
                'error': 'Query is required'
            }), 400
        
        print(f"\n🎯 API Discovery request: {query}")
        
        client = get_mcp_client()
        # Call TFNR API discovery tool directly (server-side intelligence)
        result = client.call_tool('tfnr', 'tfnr_api_discover', {})
        
        return jsonify({
            'success': True,
            'result': result
        })
    except Exception as e:
        print(f"❌ API Discovery error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# DOCUMENT ENDPOINTS
# ============================================================================

@app.route('/api/documents', methods=['GET'])
def list_documents():
    """Get list of all embedded documents"""
    try:
        print("\n📚 Documents list request")
        
        client = get_mcp_client()
        result = client.call_tool('embed', 'list_documents', {})
        
        return jsonify({
            'success': True,
            'documents': result
        })
    except Exception as e:
        print(f"❌ Documents error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# TFNR AUTHENTICATION ENDPOINTS
# ============================================================================

@app.route('/api/tfnr/login', methods=['POST'])
def tfnr_login():
    """
    TFNR login endpoint - delegates to unified client
    Body: {"username": "BROPRRIT", "password": "Wipro@1132"}
    """
    try:
        data = request.json
        username = data.get('username', '')
        password = data.get('password', '')
        
        if not username or not password:
            return jsonify({
                'success': False,
                'error': 'Username and password are required'
            }), 400
        
        print(f"\n🔐 TFNR login request: {username}")
        
        # Use unified client for login (business logic in client, not frontend)
        client = get_mcp_client()
        success, message = client.login(username, password, save_credentials=True)
        
        return jsonify({
            'success': success,
            'message': message,
            'username': username if success else None
        })
    except Exception as e:
        print(f"❌ Login error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/tfnr/status', methods=['GET'])
def tfnr_status():
    """Get TFNR authentication status - uses unified client"""
    try:
        client = get_mcp_client()
        authenticated = client.security.is_authenticated()
        username = client.security.current_user if authenticated else None
        
        return jsonify({
            'authenticated': authenticated,
            'username': username
        })
    except Exception as e:
        print(f"❌ Status error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/tfnr/logout', methods=['POST'])
def tfnr_logout():
    """TFNR logout endpoint"""
    try:
        print(f"\n🚪 TFNR logout request")
        
        # Use unified client for logout (business logic in client)
        client = get_mcp_client()
        success, message = client.logout(remove_credentials=False)
        
        return jsonify({
            'success': success,
            'message': message
        })
    except Exception as e:
        print(f"❌ Logout error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# LLM ENDPOINTS
# ============================================================================

@app.route('/api/llm/switch', methods=['POST'])
def switch_llm():
    """
    Switch LLM provider
    Body: {"llm": "groq"}
    """
    global mcp_client, current_llm
    
    try:
        data = request.json
        new_llm = data.get('llm', 'phi3mini')
        
        valid_llms = ['phi3mini', 'groq', 'openai', 'claude', 'gemini', 'copilot']
        if new_llm not in valid_llms:
            return jsonify({
                'success': False,
                'error': f'Invalid LLM. Must be one of: {", ".join(valid_llms)}'
            }), 400
        
        print(f"\n🔄 Switching LLM: {current_llm} → {new_llm}")
        
        # Reinitialize with new LLM
        mcp_client = UnifiedMCPClient(llm_provider=new_llm)
        # UnifiedMCPClient auto-initializes, no need for initialize_all()
        current_llm = new_llm
        
        print(f"✅ Switched to {new_llm}")
        
        return jsonify({
            'success': True,
            'llm': new_llm
        })
    except Exception as e:
        print(f"❌ LLM switch error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/llm/list', methods=['GET'])
def list_llms():
    """Get available LLM providers"""
    return jsonify({
        'llms': ['phi3mini', 'groq', 'openai', 'claude', 'gemini', 'copilot'],
        'current': current_llm
    })

# ============================================================================
# TOOLS ENDPOINTS
# ============================================================================

@app.route('/api/tools', methods=['GET'])
def list_tools():
    """Get all available tools"""
    try:
        print("\n🛠️  Tools list request")
        
        client = get_mcp_client()
        tools_dict = client.get_tools()  # Returns dict of {server: [tools]}
        
        # Flatten to list format for frontend
        tools_list = []
        for server, tool_list in tools_dict.items():
            # Handle both list and dict formats
            if isinstance(tool_list, list):
                for tool in tool_list:
                    if isinstance(tool, dict):
                        tools_list.append({
                            'server': server,
                            'name': tool.get('name', 'unknown'),
                            'description': tool.get('description', ''),
                            'inputSchema': tool.get('inputSchema', {})
                        })
                    elif isinstance(tool, str):
                        # Tool is just a name string
                        tools_list.append({
                            'server': server,
                            'name': tool,
                            'description': '',
                            'inputSchema': {}
                        })
            elif isinstance(tool_list, dict) and 'error' in tool_list:
                # Server returned an error
                print(f"⚠️  {server}: {tool_list['error']}")
        
        return jsonify({
            'success': True,
            'tools': tools_list,
            'count': len(tools_list)
        })
    except Exception as e:
        print(f"❌ Tools error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/tools/execute', methods=['POST'])
def execute_tool():
    """
    Execute a tool with smart argument handling
    Body: {"server": "tfnr", "tool": "tfnr_api_discover", "args": {...}}
    
    The 'args' can be:
    - A dict with full parameters
    - A dict with just "query" for natural language tools
    - Empty dict for tools that don't need args
    
    For TFNR tools, auth_token will be auto-injected by the smart caller
    """
    try:
        data = request.json
        server = data.get('server', '')
        tool = data.get('tool', '')
        args = data.get('args', {})
        
        if not server or not tool:
            return jsonify({
                'success': False,
                'error': 'Server and tool name are required'
            }), 400
        
        print(f"\n⚙️  Execute tool: [{server}] {tool}")
        print(f"   Args: {args}")
        
        client = get_mcp_client()
        
        # Use smart tool calling for better UX
        # If args contain only simple values, treat intelligently
        if isinstance(args, dict) and len(args) <= 2:
            # Check if it looks like a simple query-based call
            if 'query' in args and server == 'tfnr':
                # TFNR tools with natural language query
                result = client.call_tool_smart(server, tool, args)
            elif len(args) == 1 and list(args.keys())[0] in ['query', 'path']:
                # Single-param tools like semantic_search or file operations
                single_value = list(args.values())[0]
                result = client.call_tool_smart(server, tool, single_value)
            else:
                # Use regular call with full args
                result = client.call_tool(server, tool, args)
        else:
            # Complex args, use regular call
            result = client.call_tool(server, tool, args)
        
        return jsonify({
            'success': True,
            'result': result
        })
    except Exception as e:
        print(f"❌ Tool execution error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/help', methods=['GET'])
def get_help():
    """
    Get comprehensive help information about all available tools and usage
    Returns: Tool descriptions, example queries, and how to use MCP tools
    """
    try:
        client = get_mcp_client()
        
        # Get all tools
        all_tools = client.get_tools()
        
        # Build help documentation
        help_info = {
            'title': 'TFNR AI Assistant - Help & Documentation',
            'description': 'Learn how to use MCP tools and interact with the AI assistant',
            'sections': []
        }
        
        # General usage section
        help_info['sections'].append({
            'title': 'Getting Started',
            'content': [
                '1. Login using your TFNR credentials to access all MCP tools',
                '2. After login, MCP tools are automatically enabled',
                '3. Type natural language queries and the AI will call appropriate tools',
                '4. Use "New Chat" to start fresh conversations',
                '5. Click on tools in the sidebar to execute them manually'
            ]
        })
        
        # Example queries section
        help_info['sections'].append({
            'title': 'Example Queries',
            'content': [
                'Search: "Find documents about toll-free numbers"',
                'Embed: "Add the TFNR API documentation to the database"',
                'TFNR Query: "Get details for toll-free number 8001234567"',
                'List: "Show me all embedded documents"',
                'Discovery: "What APIs are available for session management?"'
            ]
        })
        
        # Tools documentation
        tools_section = {
            'title': 'Available Tools',
            'tools': []
        }
        
        for server_name, tools in all_tools.items():
            if isinstance(tools, list):
                for tool in tools:
                    tool_info = {
                        'name': tool.get('name', 'Unknown'),
                        'server': server_name,
                        'description': tool.get('description', 'No description available'),
                        'usage': f"Click the tool in sidebar or ask: 'Use {tool.get('name', '')} tool to...'"
                    }
                    tools_section['tools'].append(tool_info)
        
        help_info['sections'].append(tools_section)
        
        # Tips section
        help_info['sections'].append({
            'title': 'Pro Tips',
            'content': [
                '💡 Be specific in your queries for better results',
                '💡 You can switch LLM models from the dropdown',
                '💡 Phi-3 Mini is free but slower; cloud LLMs are faster',
                '💡 Conversation context remembers last 10 messages',
                '💡 Use "New Chat" to clear context and start fresh'
            ]
        })
        
        return jsonify({
            'success': True,
            'help': help_info
        })
    except Exception as e:
        print(f"❌ Help endpoint error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'mcp_initialized': mcp_client is not None,
        'current_llm': current_llm,
        'tfnr_authenticated': tfnr_auth.has_valid_token() if tfnr_auth else False
    })

@app.route('/', methods=['GET'])
def index():
    """Root endpoint"""
    return jsonify({
        'name': 'MCP Flask API',
        'version': '1.0',
        'endpoints': [
            'POST /api/chat',
            'POST /api/search',
            'GET  /api/documents',
            'POST /api/tfnr/login',
            'GET  /api/tfnr/status',
            'POST /api/tfnr/logout',
            'POST /api/llm/switch',
            'GET  /api/llm/list',
            'GET  /api/tools',
            'POST /api/tools/execute',
            'GET  /api/health'
        ]
    })

# ============================================================================
# RUN SERVER
# ============================================================================

if __name__ == '__main__':
    print("\n" + "="*80)
    print("🌐 Starting Flask API Server")
    print("="*80)
    print("📍 URL: http://localhost:5000")
    print("📡 CORS: Enabled for http://localhost:3000")
    print("🔧 Endpoints: /api/chat, /api/search, /api/tfnr/*, /api/llm/*")
    print("="*80 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
