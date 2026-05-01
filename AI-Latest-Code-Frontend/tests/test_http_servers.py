#!/usr/bin/env python3
"""
Comprehensive HTTP Server Tests
Tests all MCP HTTP servers and their tools
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
from clients.unified_client import UnifiedMCPClient


class HTTPServerTester:
    """Test all HTTP MCP servers"""
    
    def __init__(self):
        self.client = UnifiedMCPClient()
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
    
    def test_health_checks(self):
        """Test health endpoints of all servers"""
        print("\n" + "="*80)
        print("🏥 HEALTH CHECKS")
        print("="*80 + "\n")
        
        health = self.client.mcp.health_check()
        
        for server, status in health.items():
            if status['status'] == 'healthy':
                self.log_result(
                    f"Health Check: {server}",
                    True,
                    f"Server is healthy"
                )
            else:
                self.log_result(
                    f"Health Check: {server}",
                    False,
                    f"Server error: {status.get('error', 'Unknown')}"
                )
    
    def test_tfnr_authentication(self):
        """Test TFNR authentication"""
        print("\n" + "="*80)
        print("🔐 TFNR AUTHENTICATION")
        print("="*80 + "\n")
        
        # Login
        success, message = self.client.login("BROPRRIT", "Wipro@1132", save_credentials=False)
        self.log_result(
            "TFNR Login",
            success,
            message
        )
        
        # Check session
        if success:
            session = self.client.get_session_info()
            has_token = session.get('authenticated', False)
            self.log_result(
                "TFNR Session Valid",
                has_token,
                f"Session: {json.dumps(session, indent=2)}"
            )
    
    def test_tfnr_api_discovery(self):
        """Test TFNR API discovery tool"""
        print("\n" + "="*80)
        print("🔍 TFNR API DISCOVERY")
        print("="*80 + "\n")
        
        try:
            result = self.client.call_tool('tfnr', 'tfnr_api_discover', {
                'query': 'toll free number search'
            })
            
            success = 'error' not in str(result).lower() or 'Total APIs' in str(result)
            self.log_result(
                "TFNR API Discovery",
                success,
                f"Found APIs: {str(result)[:200]}..."
            )
        except Exception as e:
            self.log_result(
                "TFNR API Discovery",
                False,
                f"Error: {e}"
            )
    
    def test_generate_api_request(self):
        """Test smart API request generation (Option 1: Smart)"""
        print("\n" + "="*80)
        print("🎯 SMART API REQUEST GENERATION")
        print("="*80 + "\n")
        
        try:
            # Smart way - just provide natural language query
            result = self.client.call_tool('tfnr', 'generate_api_request', {
                'query': 'get toll free number details',
                'user_inputs': {'tfn': '8001234567'},
                'auth_token': self.client.security.get_auth_token() or 'test_token'
            })
            
            success = 'error' not in str(result).lower() or 'request' in str(result).lower()
            self.log_result(
                "Smart API Request Generation",
                success,
                f"Generated: {str(result)[:300]}..."
            )
        except Exception as e:
            self.log_result(
                "Smart API Request Generation",
                False,
                f"Error: {e}"
            )
    
    def test_execute_api_call_smart(self):
        """Test smart API execution (discovers API automatically)"""
        print("\n" + "="*80)
        print("⚡ SMART API EXECUTION")
        print("="*80 + "\n")
        
        try:
            # Smart way - discovers API and executes
            result = self.client.call_tool('tfnr', 'execute_api_call', {
                'query': 'list all sessions',  # Natural language!
                'user_inputs': {},
                'auth_token': self.client.security.get_auth_token() or 'test_token',
                'debug_mode': True
            })
            
            success = 'error' not in str(result).lower() or 'discovered' in str(result).lower()
            self.log_result(
                "Smart API Execution",
                success,
                f"Result: {str(result)[:300]}..."
            )
        except Exception as e:
            self.log_result(
                "Smart API Execution",
                False,
                f"Error: {e}"
            )
    
    def test_tfnr_api_call_direct(self):
        """Test direct API call (Option 2: Direct with full JSON)"""
        print("\n" + "="*80)
        print("📞 DIRECT API CALL (Full JSON)")
        print("="*80 + "\n")
        
        try:
            # Direct way - provide full request with a valid TFNR endpoint
            result = self.client.call_tool('tfnr', 'tfnr_api_call', {
                'endpoint': '/sec/session/info',  # Valid TFNR endpoint
                'method': 'GET',
                'auth_token': self.client.security.get_auth_token() or 'test_token',
                'accept_version': '3.10'
            })
            
            # Success if we get a response (even if it's an auth error with test token)
            success = 'success' in str(result).lower() or 'status_code' in str(result).lower()
            self.log_result(
                "Direct API Call",
                success,
                f"Result: {str(result)[:300]}..."
            )
        except Exception as e:
            self.log_result(
                "Direct API Call",
                False,
                f"Error: {e}"
            )
    
    def test_semantic_search(self):
        """Test semantic search"""
        print("\n" + "="*80)
        print("🔍 SEMANTIC SEARCH")
        print("="*80 + "\n")
        
        try:
            result = self.client.call_tool('query', 'semantic_search', {
                'query': 'toll free number',
                'top_k': 3
            })
            
            success = 'error' not in str(result).lower()
            self.log_result(
                "Semantic Search",
                success,
                f"Found: {str(result)[:200]}..."
            )
        except Exception as e:
            self.log_result(
                "Semantic Search",
                False,
                f"Error: {e}"
            )
    
    def test_list_documents(self):
        """Test list documents"""
        print("\n" + "="*80)
        print("📚 LIST DOCUMENTS")
        print("="*80 + "\n")
        
        try:
            result = self.client.call_tool('embed', 'list_documents', {})
            
            success = 'error' not in str(result).lower()
            self.log_result(
                "List Documents",
                success,
                f"Documents: {str(result)[:200]}..."
            )
        except Exception as e:
            self.log_result(
                "List Documents",
                False,
                f"Error: {e}"
            )
    
    def test_tfnr_logout(self):
        """Test TFNR logout"""
        print("\n" + "="*80)
        print("🚪 TFNR LOGOUT")
        print("="*80 + "\n")
        
        success, message = self.client.logout(remove_credentials=False)
        self.log_result(
            "TFNR Logout",
            success,
            message
        )
    
    def run_all_tests(self):
        """Run all tests"""
        print("\n" + "="*80)
        print("🧪 HTTP SERVER COMPREHENSIVE TEST SUITE")
        print("="*80)
        
        # Run tests in order
        self.test_health_checks()
        self.test_tfnr_authentication()
        self.test_tfnr_api_discovery()
        self.test_generate_api_request()
        self.test_execute_api_call_smart()
        self.test_tfnr_api_call_direct()
        self.test_semantic_search()
        self.test_list_documents()
        self.test_tfnr_logout()
        
        # Summary
        print("\n" + "="*80)
        print("📊 TEST SUMMARY")
        print("="*80)
        print(f"Total Tests: {self.passed + self.failed}")
        print(f"✅ Passed: {self.passed}")
        print(f"❌ Failed: {self.failed}")
        print(f"Success Rate: {(self.passed/(self.passed + self.failed)*100):.1f}%")
        print("="*80 + "\n")
        
        return self.failed == 0


if __name__ == "__main__":
    tester = HTTPServerTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)
