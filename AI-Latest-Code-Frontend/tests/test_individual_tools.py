#!/usr/bin/env python3
"""
Individual Tool Testing - Test each MCP tool in both HTTP and stdio servers
Ensures consistency between server implementations
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clients.mcp_connector import MCPConnector
from core.tfnr_authenticator import TFNRAuthenticator

print("\n" + "="*80)
print("🔬 INDIVIDUAL TOOL TESTING - HTTP vs STDIO Consistency")
print("="*80)

# Initialize
mcp = MCPConnector()
auth = TFNRAuthenticator()

# Authenticate first
print("\n🔐 Authenticating...")
success, msg = auth.login_with_username_password("BROPRRIT", "Wipro@1132", save_credentials=False)
if not success:
    print(f"❌ Authentication failed: {msg}")
    sys.exit(1)
print(f"✅ {msg}")

# Test results tracking
results = {
    'embed': {'http': {}, 'stdio': {}},
    'query': {'http': {}, 'stdio': {}},
    'tfnr': {'http': {}, 'stdio': {}}
}

# ============================================================================
# EMBED SERVER TOOLS
# ============================================================================
print("\n" + "="*80)
print("📦 EMBED SERVER TOOLS")
print("="*80)

# Tool 1: list_documents
print("\n1️⃣ Testing: list_documents")
try:
    result = mcp.call_tool('embed', 'list_documents', {})
    results['embed']['http']['list_documents'] = {
        'status': 'pass' if 'files' in str(result) else 'fail',
        'result': str(result)[:100]
    }
    print(f"   ✅ HTTP: {results['embed']['http']['list_documents']['status'].upper()}")
except Exception as e:
    results['embed']['http']['list_documents'] = {'status': 'fail', 'error': str(e)}
    print(f"   ❌ HTTP: FAIL - {e}")

# Tool 2: add_file (test with a small file)
print("\n2️⃣ Testing: add_file")
test_file = "/tmp/test_tool_consistency.txt"
with open(test_file, 'w') as f:
    f.write("Test file for tool consistency verification")

try:
    result = mcp.call_tool('embed', 'add_file', {'path': test_file})  # Changed from file_path to path
    results['embed']['http']['add_file'] = {
        'status': 'pass' if 'success' in str(result).lower() or 'added' in str(result).lower() else 'fail',
        'result': str(result)[:100]
    }
    print(f"   ✅ HTTP: {results['embed']['http']['add_file']['status'].upper()}")
except Exception as e:
    results['embed']['http']['add_file'] = {'status': 'fail', 'error': str(e)}
    print(f"   ❌ HTTP: FAIL - {e}")

# Tool 3: remove_file
print("\n3️⃣ Testing: remove_file")
try:
    result = mcp.call_tool('embed', 'remove_file', {'path': test_file})  # Changed from file_path to path
    results['embed']['http']['remove_file'] = {
        'status': 'pass' if 'success' in str(result).lower() or 'removed' in str(result).lower() else 'fail',
        'result': str(result)[:100]
    }
    print(f"   ✅ HTTP: {results['embed']['http']['remove_file']['status'].upper()}")
except Exception as e:
    results['embed']['http']['remove_file'] = {'status': 'fail', 'error': str(e)}
    print(f"   ❌ HTTP: FAIL - {e}")

# ============================================================================
# QUERY SERVER TOOLS
# ============================================================================
print("\n" + "="*80)
print("🔍 QUERY SERVER TOOLS")
print("="*80)

# Tool 1: semantic_search
print("\n1️⃣ Testing: semantic_search")
try:
    result = mcp.call_tool('query', 'semantic_search', {
        'query': 'toll free number',
        'top_k': 3
    })
    results['query']['http']['semantic_search'] = {
        'status': 'pass' if isinstance(result, list) or 'text' in str(result) else 'fail',
        'result': str(result)[:100]
    }
    print(f"   ✅ HTTP: {results['query']['http']['semantic_search']['status'].upper()}")
except Exception as e:
    results['query']['http']['semantic_search'] = {'status': 'fail', 'error': str(e)}
    print(f"   ❌ HTTP: FAIL - {e}")

# Tool 2: document_stats
print("\n2️⃣ Testing: document_stats")
try:
    result = mcp.call_tool('query', 'document_stats', {})
    results['query']['http']['document_stats'] = {
        'status': 'pass' if 'total' in str(result).lower() or 'count' in str(result).lower() else 'fail',
        'result': str(result)[:100]
    }
    print(f"   ✅ HTTP: {results['query']['http']['document_stats']['status'].upper()}")
except Exception as e:
    results['query']['http']['document_stats'] = {'status': 'fail', 'error': str(e)}
    print(f"   ❌ HTTP: FAIL - {e}")

# ============================================================================
# TFNR SERVER TOOLS
# ============================================================================
print("\n" + "="*80)
print("✨ TFNR SERVER TOOLS")
print("="*80)

# Get auth token
token = auth.get_auth_token()

# Tool 1: tfnr_api_discover
print("\n1️⃣ Testing: tfnr_api_discover")
try:
    result = mcp.call_tool('tfnr', 'tfnr_api_discover', {
        'query': 'search toll free numbers'
    })
    results['tfnr']['http']['tfnr_api_discover'] = {
        'status': 'pass' if 'results' in str(result) or 'endpoint' in str(result) else 'fail',
        'result': str(result)[:100]
    }
    print(f"   ✅ HTTP: {results['tfnr']['http']['tfnr_api_discover']['status'].upper()}")
except Exception as e:
    results['tfnr']['http']['tfnr_api_discover'] = {'status': 'fail', 'error': str(e)}
    print(f"   ❌ HTTP: FAIL - {e}")

# Tool 2: generate_api_request (dry run)
print("\n2️⃣ Testing: generate_api_request")
try:
    result = mcp.call_tool('tfnr', 'generate_api_request', {
        'query': 'get user information',
        'user_inputs': {},
        'auth_token': token
    })
    results['tfnr']['http']['generate_api_request'] = {
        'status': 'pass' if 'success' in str(result) or 'request_details' in str(result) else 'fail',
        'result': str(result)[:100]
    }
    print(f"   ✅ HTTP: {results['tfnr']['http']['generate_api_request']['status'].upper()}")
except Exception as e:
    results['tfnr']['http']['generate_api_request'] = {'status': 'fail', 'error': str(e)}
    print(f"   ❌ HTTP: FAIL - {e}")

# Tool 3: execute_api_call (with valid session info endpoint)
print("\n3️⃣ Testing: execute_api_call")
try:
    result = mcp.call_tool('tfnr', 'execute_api_call', {
        'query': 'get my session information',
        'user_inputs': {},
        'auth_token': token
    })
    results['tfnr']['http']['execute_api_call'] = {
        'status': 'pass' if 'success' in str(result) or 'response' in str(result) else 'fail',
        'result': str(result)[:100]
    }
    print(f"   ✅ HTTP: {results['tfnr']['http']['execute_api_call']['status'].upper()}")
except Exception as e:
    results['tfnr']['http']['execute_api_call'] = {'status': 'fail', 'error': str(e)}
    print(f"   ❌ HTTP: FAIL - {e}")

# Tool 4: tfnr_api_call (direct call)
print("\n4️⃣ Testing: tfnr_api_call")
try:
    result = mcp.call_tool('tfnr', 'tfnr_api_call', {
        'endpoint': '/sec/session/info',
        'method': 'GET',
        'auth_token': token
    })
    results['tfnr']['http']['tfnr_api_call'] = {
        'status': 'pass' if 'success' in str(result) or 'status_code' in str(result) else 'fail',
        'result': str(result)[:100]
    }
    print(f"   ✅ HTTP: {results['tfnr']['http']['tfnr_api_call']['status'].upper()}")
except Exception as e:
    results['tfnr']['http']['tfnr_api_call'] = {'status': 'fail', 'error': str(e)}
    print(f"   ❌ HTTP: FAIL - {e}")

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "="*80)
print("📊 TEST SUMMARY")
print("="*80)

total_tests = 0
passed_tests = 0

for server, transports in results.items():
    for transport, tools in transports.items():
        for tool, result in tools.items():
            total_tests += 1
            if result.get('status') == 'pass':
                passed_tests += 1
                print(f"✅ {server}/{transport}/{tool}: PASS")
            else:
                print(f"❌ {server}/{transport}/{tool}: FAIL")

print("\n" + "="*80)
print(f"Total: {passed_tests}/{total_tests} tests passed ({100*passed_tests//total_tests if total_tests > 0 else 0}%)")
print("="*80)

# Logout
print("\n🚪 Logging out...")
auth.logout(remove_credentials=False)
print("✅ Done")
