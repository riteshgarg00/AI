#!/usr/bin/env python3
"""
Web Gateway - Optional Flask wrapper for web frontend
Only import this if you need web interface
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from typing import Optional

from clients.unified_client import UnifiedMCPClient


class WebGateway:
    """
    Flask wrapper for UnifiedMCPClient
    Provides REST API for web frontend
    """
    
    def __init__(self, client: Optional[UnifiedMCPClient] = None, port: int = 5000):
        """
        Initialize Web Gateway
        
        Args:
            client: Existing UnifiedMCPClient instance or None to create new
            port: Port to run Flask on
        """
        self.app = Flask(__name__)
        CORS(self.app)  # Enable CORS for browser access
        
        self.client = client or UnifiedMCPClient()
        self.port = port
        
        # Register routes
        self._register_routes()
    
    def _register_routes(self):
        """Register Flask routes"""
        
        # Health check
        @self.app.route('/api/health', methods=['GET'])
        def health():
            return jsonify(self.client.health_check())
        
        # Authentication
        @self.app.route('/api/auth/login', methods=['POST'])
        def login():
            data = request.json
            username = data.get('username')
            password = data.get('password')
            save_creds = data.get('save_credentials', True)
            
            success, message = self.client.login(username, password, save_creds)
            
            return jsonify({
                'success': success,
                'message': message,
                'session': self.client.get_session_info() if success else None
            })
        
        @self.app.route('/api/auth/logout', methods=['POST'])
        def logout():
            data = request.json or {}
            remove_creds = data.get('remove_credentials', False)
            
            success, message = self.client.logout(remove_creds)
            
            return jsonify({
                'success': success,
                'message': message
            })
        
        @self.app.route('/api/auth/status', methods=['GET'])
        def auth_status():
            return jsonify({
                'authenticated': self.client.is_authenticated(),
                'session': self.client.get_session_info()
            })
        
        # Tool execution
        @self.app.route('/api/tools/call', methods=['POST'])
        def call_tool():
            data = request.json
            server = data.get('server')
            tool_name = data.get('tool')
            arguments = data.get('arguments', {})
            
            if not server or not tool_name:
                return jsonify({'error': 'Missing server or tool name'}), 400
            
            result = self.client.call_tool(server, tool_name, arguments)
            
            return jsonify({
                'success': 'error' not in result,
                'result': result
            })
        
        @self.app.route('/api/tools/list', methods=['GET'])
        def list_tools():
            server = request.args.get('server')
            tools = self.client.get_tools(server)
            
            return jsonify({
                'success': True,
                'tools': tools
            })
        
        # AI chat
        @self.app.route('/api/chat', methods=['POST'])
        def chat():
            data = request.json
            message = data.get('message')
            context = data.get('context')
            
            if not message:
                return jsonify({'error': 'Missing message'}), 400
            
            response = self.client.chat(message, context)
            
            return jsonify({
                'success': True,
                'response': response
            })
        
        # AI-powered search
        @self.app.route('/api/search', methods=['POST'])
        def ai_search():
            data = request.json
            query = data.get('query')
            top_k = data.get('top_k', 3)
            
            if not query:
                return jsonify({'error': 'Missing query'}), 400
            
            response = self.client.ai_search(query, top_k)
            
            return jsonify({
                'success': True,
                'response': response
            })
        
        # Status
        @self.app.route('/api/status', methods=['GET'])
        def status():
            return jsonify(self.client.get_status())
    
    def run(self, debug: bool = False):
        """
        Run the Flask app
        
        Args:
            debug: Enable debug mode
        """
        print(f"\n🌐 Starting Web Gateway on http://localhost:{self.port}")
        print("="*80)
        print(f"📡 API Base URL: http://localhost:{self.port}/api")
        print(f"🔍 Health Check: http://localhost:{self.port}/api/health")
        print("="*80)
        
        self.app.run(host='0.0.0.0', port=self.port, debug=debug)


# ============================================================================
# STANDALONE MODE (Can run this file directly)
# ============================================================================

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Web Gateway for MCP Client")
    parser.add_argument('--port', type=int, default=5000, help='Port to run on')
    parser.add_argument('--llm', default='phi3mini', help='LLM provider')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    args = parser.parse_args()
    
    # Create unified client
    client = UnifiedMCPClient(llm_provider=args.llm)
    
    # Create and run web gateway
    gateway = WebGateway(client=client, port=args.port)
    gateway.run(debug=args.debug)
