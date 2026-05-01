#!/usr/bin/env python3
"""
Master Test Runner
Runs all tests: HTTP servers, stdio servers, and sync verification
"""

import sys
import os
import subprocess

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def print_header(title: str):
    """Print section header"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80 + "\n")


def run_test_file(test_file: str, description: str) -> bool:
    """Run a test file and return success status"""
    print_header(description)
    
    try:
        result = subprocess.run(
            [sys.executable, test_file],
            cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            capture_output=False
        )
        
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Error running {test_file}: {e}")
        return False


def main():
    """Run all tests"""
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    tests_dir = os.path.join(project_root, 'tests')
    
    print("\n" + "╔" + "="*78 + "╗")
    print("║" + " "*20 + "🧪 MASTER TEST SUITE" + " "*39 + "║")
    print("╚" + "="*78 + "╝")
    
    results = {}
    
    # Test 1: HTTP Servers
    http_test = os.path.join(tests_dir, 'test_http_servers.py')
    if os.path.exists(http_test):
        results['HTTP Servers'] = run_test_file(
            http_test,
            "🌐 HTTP SERVERS TEST"
        )
    
    # Test 2: stdio Servers  
    stdio_test = os.path.join(tests_dir, 'test_stdio_servers.py')
    if os.path.exists(stdio_test):
        results['stdio Servers'] = run_test_file(
            stdio_test,
            "🔌 STDIO SERVERS TEST"
        )
    
    # Test 3: Quick Test (if exists)
    quick_test = os.path.join(tests_dir, 'quick_test.py')
    if os.path.exists(quick_test):
        results['Quick Test'] = run_test_file(
            quick_test,
            "⚡ QUICK TEST"
        )
    
    # Final Summary
    print_header("📊 FINAL TEST SUMMARY")
    
    total = len(results)
    passed = sum(1 for success in results.values() if success)
    failed = total - passed
    
    print("Test Results:")
    print("-" * 40)
    for test_name, success in results.items():
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"  {status} - {test_name}")
    print("-" * 40)
    print(f"\nTotal: {total} | Passed: {passed} | Failed: {failed}")
    
    if failed == 0:
        print("\n🎉 ALL TESTS PASSED!")
        return 0
    else:
        print(f"\n⚠️  {failed} TEST(S) FAILED")
        return 1


if __name__ == "__main__":
    sys.exit(main())
