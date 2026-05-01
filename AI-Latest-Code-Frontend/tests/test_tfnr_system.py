#!/usr/bin/env python3
"""
Comprehensive Test Suite for MCP System
Tests all servers, all tools, with real TFNR credentials
NO GIT OPERATIONS - Testing only
"""

import sys
import os
import json
import time

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from clients.unified_http_client import UnifiedMCPClient
from core.tfnr_authenticator import TFNRAuthenticator

class MCPTester:
    def __init__(self):
        self.client = None
        self.auth = None
        self.test_results = []
    
    def log_test(self, test_name, success, message="", data=None):
        """Log test result"""
        status = "✅ PASS" if success else "❌ FAIL"
        result = {
            'test': test_name,
            'success': success,
            'message': message,
            'data': data
        }
        self.test_results.append(result)
        print(f"{status} | {test_name}")
        if message:
            print(f"       {message}")
        if data and not success:
            print(f"       Data: {str(data)[:200]}")
    
    def test_1_mcp_servers_health(self):
        """Test if all MCP servers are running"""
        print("\n" + "=" * 80)
        print("TEST 1: MCP Servers Health Check")
        print("=" * 80)
        
        try:
            self.client = UnifiedMCPClient(llm_provider="phi3mini")
            self.client.initialize_all()
            self.log_test("MCP Servers Initialization", True, "All 3 servers running")
        except Exception as e:
            self.log_test("MCP Servers Initialization", False, str(e))
            return False
        return True
    
    def test_2_tfnr_authentication(self):
        """Test TFNR login with real credentials"""
        print("\n" + "=" * 80)
        print("TEST 2: TFNR Authentication")
        print("=" * 80)
        
        try:
            self.auth = TFNRAuthenticator()
            success, message = self.auth.login_with_username_password(
                username="BROPRRIT",
                password="Wipro@1132",
                save_credentials=False
            )
            
            if success:
                self.client.tfnr_auth = self.auth
                self.log_test("TFNR Login", True, message)
                self.log_test("TFNR Token Valid", self.auth.has_valid_token())
                return True
            else:
                self.log_test("TFNR Login", False, message)
                return False
        except Exception as e:
            self.log_test("TFNR Login", False, str(e))
            return False
    
    def test_3_embed_server_tools(self):
        """Test all Embed Server tools"""
        print("\n" + "=" * 80)
        print("TEST 3: Embed Server Tools")
        print("=" * 80)
        
        try:
            # Test list_documents
            result = self.client.call_tool('embed', 'list_documents', {})
            self.log_test("embed/list_documents", True, f"Found documents: {str(result)[:100]}")
            
            # Test get_document (if we have documents)
            if "ID:" in str(result):
                try:
                    doc_lines = str(result).split('\n')
                    first_doc_id = None
                    for line in doc_lines:
                        if 'ID:' in line:
                            first_doc_id = line.split('ID:')[1].strip().split()[0]
                            break
                    
                    if first_doc_id:
                        doc_result = self.client.call_tool('embed', 'get_document', {'doc_id': first_doc_id})
                        self.log_test("embed/get_document", True, f"Retrieved doc: {first_doc_id}")
                except Exception as e:
                    self.log_test("embed/get_document", False, str(e))
            
            return True
        except Exception as e:
            self.log_test("Embed Server Tools", False, str(e))
            return False
    
    def test_4_query_server_tools(self):
        """Test all Query Server tools"""
        print("\n" + "=" * 80)
        print("TEST 4: Query Server Tools")
        print("=" * 80)
        
        try:
            # Test semantic_search with different queries
            queries = [
                "toll free number",
                "API endpoint",
                "TFNR documentation"
            ]
            
            for query in queries:
                result = self.client.call_tool('query', 'semantic_search', {
                    'query': query,
                    'top_k': 3
                })
                self.log_test(f"query/semantic_search('{query}')", True, f"Found {len(result) if isinstance(result, list) else 'N/A'} results")
            
            return True
        except Exception as e:
            self.log_test("Query Server Tools", False, str(e))
            return False
    
    def test_5_tfnr_server_tools(self):
        """Test all TFNR Server tools (safe operations only)"""
        print("\n" + "=" * 80)
        print("TEST 5: TFNR Server Tools (Safe GET Operations)")
        print("=" * 80)
        
        if not self.auth or not self.auth.has_valid_token():
            self.log_test("TFNR Server Tools", False, "No valid TFNR authentication")
            return False
        
        try:
            # Test 1: API Discovery
            result = self.client.call_tool('tfnr', 'tfnr_api_discover', {})
            api_count = str(result).count('\n')
            self.log_test("tfnr/tfnr_api_discover", True, f"Discovered {api_count} APIs")
            
            # Test 2: API Details for safe endpoint
            safe_endpoints = ['/tfn', '/resporg', '/cprSec']
            for endpoint in safe_endpoints:
                try:
                    result = self.client.call_tool('tfnr', 'tfnr_api_details', {
                        'endpoint': endpoint,
                        'method': 'GET'
                    })
                    self.log_test(f"tfnr/tfnr_api_details({endpoint})", True, "Got API details")
                except Exception as e:
                    self.log_test(f"tfnr/tfnr_api_details({endpoint})", False, str(e))
            
            return True
        except Exception as e:
            self.log_test("TFNR Server Tools", False, str(e))
            return False
    
    def test_6_chat_functionality(self):
        """Test AI chat functionality"""
        print("\n" + "=" * 80)
        print("TEST 6: AI Chat Functionality")
        print("=" * 80)
        
        try:
            # Test basic chat
            response = self.client.ai_client.chat("What is a toll free number?")
            self.log_test("AI Chat", len(response) > 10, f"Response length: {len(response)} chars")
            
            # Test chat with context
            response = self.client.ai_assisted_query("How do I search for toll free numbers?")
            self.log_test("AI Assisted Query", len(response) > 10, f"Response length: {len(response)} chars")
            
            return True
        except Exception as e:
            self.log_test("Chat Functionality", False, str(e))
            return False
    
    def test_7_frontend_integration(self):
        """Test if backend Flask API is accessible"""
        print("\n" + "=" * 80)
        print("TEST 7: Frontend Integration (Flask API)")
        print("=" * 80)
        
        try:
            import requests
            
            # Test health endpoint
            response = requests.get('http://localhost:5000/api/health', timeout=5)
            if response.status_code == 200:
                data = response.json()
                self.log_test("Flask /api/health", True, f"Status: {data.get('status')}")
            else:
                self.log_test("Flask /api/health", False, f"Status code: {response.status_code}")
            
            # Test tools endpoint
            response = requests.get('http://localhost:5000/api/tools', timeout=5)
            if response.status_code == 200:
                data = response.json()
                tool_count = len(data.get('tools', []))
                self.log_test("Flask /api/tools", True, f"Found {tool_count} tools")
            else:
                self.log_test("Flask /api/tools", False, f"Status code: {response.status_code}")
            
        except requests.exceptions.ConnectionError:
            self.log_test("Flask API", False, "Flask not running on localhost:5000")
        except Exception as e:
            self.log_test("Flask API", False, str(e))
    
    def test_8_tfnr_logout(self):
        """Test TFNR logout"""
        print("\n" + "=" * 80)
        print("TEST 8: TFNR Logout")
        print("=" * 80)
        
        if not self.auth:
            self.log_test("TFNR Logout", False, "No auth session")
            return False
        
        try:
            success, message = self.auth.logout(remove_credentials=False)
            self.log_test("TFNR Logout", success, message)
            self.log_test("Token Cleared", not self.auth.has_valid_token())
            return success
        except Exception as e:
            self.log_test("TFNR Logout", False, str(e))
            return False
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 80)
        print("📊 TEST SUMMARY")
        print("=" * 80)
        
        total = len(self.test_results)
        passed = sum(1 for r in self.test_results if r['success'])
        failed = total - passed
        pass_rate = (passed / total * 100) if total > 0 else 0
        
        print(f"Total Tests:  {total}")
        print(f"✅ Passed:    {passed}")
        print(f"❌ Failed:    {failed}")
        print(f"Pass Rate:    {pass_rate:.1f}%")
        print("=" * 80)
        
        if failed > 0:
            print("\n❌ FAILED TESTS:")
            for result in self.test_results:
                if not result['success']:
                    print(f"   - {result['test']}: {result['message']}")
        
        print("\n" + "=" * 80)
        if failed == 0:
            print("✅ ALL TESTS PASSED - SYSTEM READY")
        else:
            print(f"⚠️  {failed} TESTS FAILED - REVIEW REQUIRED")
        print("=" * 80)

def main():
    """Run comprehensive test suite"""
    print("\n" + "=" * 80)
    print("🧪 MCP SYSTEM - COMPREHENSIVE TEST SUITE")
    print("=" * 80)
    print("Testing: All Servers | All Tools | TFNR Auth | Flask API")
    print("Credentials: BROPRRIT / Wipro@1132")
    print("=" * 80)
    
    tester = MCPTester()
    
    # Run all tests
    if not tester.test_1_mcp_servers_health():
        print("\n❌ MCP Servers not running. Start servers first!")
        return
    
    if not tester.test_2_tfnr_authentication():
        print("\n⚠️  TFNR Authentication failed. Some tests will be skipped.")
    
    tester.test_3_embed_server_tools()
    tester.test_4_query_server_tools()
    tester.test_5_tfnr_server_tools()
    tester.test_6_chat_functionality()
    tester.test_7_frontend_integration()
    tester.test_8_tfnr_logout()
    
    # Print summary
    tester.print_summary()

if __name__ == "__main__":
    main()
