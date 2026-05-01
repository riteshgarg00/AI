#!/usr/bin/env python3
"""
stdio MCP Server Tests
Tests stdio protocol servers (for GitHub Copilot)

Note: This tests the stdio servers directly using subprocess
"""

import sys
import os
import json
import subprocess
import time
from typing import Dict, Any, Optional

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class StdioServerTester:
    """Test stdio MCP servers"""
    
    def __init__(self):
        self.python_exe = sys.executable
        self.project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.test_results = []
        self.passed = 0
        self.failed = 0
    
    def log_result(self, test_name: str, passed: bool, message: str):
        """Log test result"""
        status = "✅ PASS" if passed else "❌ FAIL"
        self.test_results.append({
            'test': test_name,
            'passed': passed,
            'message': message
        })
        if passed:
            self.passed += 1
        else:
            self.failed += 1
        print(f"{status}: {test_name}")
        print(f"   {message}\n")
    
    def call_stdio_tool(self, server_script: str, tool_name: str, arguments: Dict[str, Any]) -> Optional[Dict]:
        """
        Call a tool on a stdio server
        
        Args:
            server_script: Server script name (e.g., 'embed_mcp_server.py')
            tool_name: Tool name
            arguments: Tool arguments
            
        Returns:
            Tool result or None if error
        """
        server_path = os.path.join(self.project_root, 'servers', server_script)
        
        try:
            # Start server process
            proc = subprocess.Popen(
                [self.python_exe, server_path],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=self.project_root,
                bufsize=0
            )
            
            # Step 1: Send initialize request
            init_request = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {"name": "test", "version": "1.0"}
                }
            }
            proc.stdin.write((json.dumps(init_request) + "\n").encode())
            proc.stdin.flush()
            
            # Read initialize response (skip banner lines)
            init_response = None
            for _ in range(50):  # Try up to 50 lines
                line = proc.stdout.readline().decode().strip()
                if not line:
                    continue
                try:
                    resp = json.loads(line)
                    if resp.get('id') == 1 and 'result' in resp:
                        init_response = resp
                        break
                except json.JSONDecodeError:
                    continue
            
            if not init_response:
                proc.kill()
                return {"error": {"message": "Failed to initialize"}}
            
            # Step 2: Send tool call request
            tool_request = {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {
                    "name": tool_name,
                    "arguments": arguments
                }
            }
            proc.stdin.write((json.dumps(tool_request) + "\n").encode())
            proc.stdin.flush()
            
            # Read tool response
            tool_response = None
            for _ in range(100):  # Try up to 100 lines (tool might take time)
                line = proc.stdout.readline().decode().strip()
                if not line:
                    continue
                try:
                    resp = json.loads(line)
                    if resp.get('id') == 2:
                        tool_response = resp
                        break
                except json.JSONDecodeError:
                    continue
            
            proc.kill()
            return tool_response if tool_response else {"error": {"message": "No response"}}
        
        except subprocess.TimeoutExpired:
            proc.kill()
            return {"error": {"message": "Timeout"}}
        except Exception as e:
            return {"error": {"message": str(e)}}
    
    def test_embed_server(self):
        """Test embed stdio server"""
        print("\n" + "="*80)
        print("📦 EMBED STDIO SERVER TESTS")
        print("="*80 + "\n")
        
        # Test list_documents
        result = self.call_stdio_tool('embed_mcp_server.py', 'list_documents', {})
        
        if result and 'error' not in result:
            self.log_result(
                "Embed Server: list_documents",
                True,
                f"Result: {str(result.get('result', {}))[:200]}..."
            )
        else:
            error_msg = result.get('error', {}).get('message', 'Unknown error') if result else 'No response'
            self.log_result(
                "Embed Server: list_documents",
                False,
                f"Error: {error_msg}"
            )
    
    def test_query_server(self):
        """Test query stdio server"""
        print("\n" + "="*80)
        print("🔍 QUERY STDIO SERVER TESTS")
        print("="*80 + "\n")
        
        # Test semantic_search
        result = self.call_stdio_tool('query_mcp_server.py', 'semantic_search', {
            'query': 'toll free number',
            'top_k': 3
        })
        
        if result and 'error' not in result:
            self.log_result(
                "Query Server: semantic_search",
                True,
                f"Result: {str(result.get('result', {}))[:200]}..."
            )
        else:
            error_msg = result.get('error', {}).get('message', 'Unknown error') if result else 'No response'
            self.log_result(
                "Query Server: semantic_search",
                False,
                f"Error: {error_msg}"
            )
    
    def test_tfnr_server(self):
        """Test TFNR stdio server"""
        print("\n" + "="*80)
        print("✨ TFNR STDIO SERVER TESTS")
        print("="*80 + "\n")
        
        # Note: TFNR tools require authentication, so we test with generate_api_request
        # which can work without actual API execution
        result = self.call_stdio_tool('tfnr_mcp_server.py', 'generate_api_request', {
            'query': 'get session details',
            'user_inputs': {'sessionId': '123'},
            'auth_token': 'test_token'
        })
        
        if result and 'error' not in result:
            self.log_result(
                "TFNR Server: generate_api_request",
                True,
                f"Result: {str(result.get('result', {}))[:200]}..."
            )
        else:
            error_msg = result.get('error', {}).get('message', 'Unknown error') if result else 'No response'
            self.log_result(
                "TFNR Server: generate_api_request",
                False,
                f"Error: {error_msg}"
            )
    
    def test_server_initialization(self):
        """Test that all servers can initialize"""
        print("\n" + "="*80)
        print("🚀 SERVER INITIALIZATION TESTS")
        print("="*80 + "\n")
        
        servers = [
            ('embed_mcp_server.py', 'Embed Server'),
            ('query_mcp_server.py', 'Query Server'),
            ('tfnr_mcp_server.py', 'TFNR Server')
        ]
        
        for script, name in servers:
            server_path = os.path.join(self.project_root, 'servers', script)
            
            # Send initialize request
            init_request = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {
                        "name": "test-client",
                        "version": "1.0.0"
                    }
                }
            }
            
            try:
                proc = subprocess.Popen(
                    [self.python_exe, server_path],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    cwd=self.project_root,
                    bufsize=0
                )
                
                # Send init request
                proc.stdin.write((json.dumps(init_request) + "\n").encode())
                proc.stdin.flush()
                
                # Read response (skip banner lines)
                responded = False
                for _ in range(50):
                    line = proc.stdout.readline().decode().strip()
                    if not line:
                        continue
                    try:
                        response = json.loads(line)
                        if response.get('id') == 1 and 'result' in response:
                            responded = True
                            break
                    except json.JSONDecodeError:
                        continue
                
                proc.kill()
                
                self.log_result(
                    f"{name} initialization",
                    responded,
                    "Server initialized successfully" if responded else "No response"
                )
            
            except subprocess.TimeoutExpired:
                proc.kill()
                self.log_result(
                    f"{name} initialization",
                    False,
                    "Timeout"
                )
            except Exception as e:
                self.log_result(
                    f"{name} initialization",
                    False,
                    f"Error: {e}"
                )
    
    def run_all_tests(self):
        """Run all stdio server tests"""
        print("\n" + "="*80)
        print("🧪 STDIO SERVER COMPREHENSIVE TEST SUITE")
        print("="*80)
        print("\nNote: These tests verify stdio servers work with GitHub Copilot protocol")
        
        # Run tests
        self.test_server_initialization()
        self.test_embed_server()
        self.test_query_server()
        self.test_tfnr_server()
        
        # Summary
        print("\n" + "="*80)
        print("📊 TEST SUMMARY")
        print("="*80)
        print(f"Total Tests: {self.passed + self.failed}")
        print(f"✅ Passed: {self.passed}")
        print(f"❌ Failed: {self.failed}")
        if self.passed + self.failed > 0:
            print(f"Success Rate: {(self.passed/(self.passed + self.failed)*100):.1f}%")
        print("="*80 + "\n")
        
        return self.failed == 0


if __name__ == "__main__":
    print("\n⚠️  NOTE: Make sure ChromaDB and model files are available!")
    print("⚠️  stdio tests run servers as subprocesses\n")
    
    tester = StdioServerTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)
