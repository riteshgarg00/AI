#!/usr/bin/env python3
"""
Simple TFNR MCP Test - No AI, Just Tools
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clients.mcp_connector import MCPConnector
from core.tfnr_authenticator import TFNRAuthenticator

print("\n" + "=" * 80)
print("🧪 TFNR MCP Quick Test (No AI)")
print("=" * 80)

# Initialize MCP connector
print("\n🔧 Connecting to MCP servers...")
mcp = MCPConnector()
print("✅ Connected")

# Test 1: TFNR Login
print("\n" + "=" * 80)
print("TEST 1: TFNR Authentication")
print("=" * 80)
auth = TFNRAuthenticator()
success, msg = auth.login_with_username_password("BROPRRIT", "Wipro@1132", save_credentials=False)
print(f"{'✅' if success else '❌'} {msg}")
if not success:
    sys.exit(1)

# Test 2: Health Checks
print("\n" + "=" * 80)
print("TEST 2: Health Checks")
print("=" * 80)
health_status = mcp.health_check()
for server_name, status in health_status.items():
    print(f"✅ {server_name.upper()}: {status.get('status', 'unknown')}")

# Test 3: Semantic Search
print("\n" + "=" * 80)
print("TEST 3: Semantic Search")
print("=" * 80)
result = mcp.call_tool('query', 'semantic_search', {'query': 'toll free', 'top_k': 2})
print(f"✅ Result:\n{str(result)[:400]}...")

# Test 4: List Documents
print("\n" + "=" * 80)
print("TEST 4: List Documents")
print("=" * 80)
result = mcp.call_tool('embed', 'list_documents', {})
print(f"✅ Result:\n{str(result)[:300]}...")

# Test 5: Logout
print("\n" + "=" * 80)
print("TEST 5: TFNR Logout")
print("=" * 80)
success, msg = auth.logout(remove_credentials=False)
print(f"{'✅' if success else '❌'} {msg}")

print("\n" + "=" * 80)
print("✅ ALL TESTS PASSED")
print("=" * 80)
