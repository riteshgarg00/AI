# 🔐 Security Manager

> **Authentication, authorization, and security wrapper for TFNR operations**

**File**: `clients/security_manager.py` (203 lines)

---

## 📋 Table of Contents
- [Overview](#overview)
- [Purpose](#purpose)
- [Architecture](#architecture)
- [Key Components](#key-components)
- [Usage Examples](#usage-examples)
- [Integration](#integration)

---

## 🎯 Overview

**Security Manager** is a wrapper around `TFNRAuthenticator` that provides additional security features like permission checking, tool access control, and rate limiting (placeholders for future implementation).

### What It Does
- ✅ Wraps TFNR authentication
- ✅ Provides permission management (placeholder)
- ✅ Tool access control (placeholder)
- ✅ Rate limiting (placeholder)
- ✅ Argument validation
- ✅ Session information

### What It Does NOT Do
- ❌ No direct API calls (handled by MCP Connector)
- ❌ No LLM interaction (handled by LLM Manager)
- ❌ No MCP protocol (handled by MCP Connector)

---

## 🏗️ Architecture

### Class Structure
```python
class SecurityManager:
    def __init__(self):
        self.tfnr_auth = TFNRAuthenticator()
    
    # Authentication (delegates to TFNRAuthenticator)
    def login(self, username, password, save_credentials=False)
    def logout(self, remove_credentials=None)
    def is_authenticated(self)
    def get_auth_token(self)
    def get_session_info(self)
    
    # Authorization (placeholders)
    def check_permission(self, user, permission)
    def has_tool_access(self, user, tool_name)
    def check_rate_limit(self, user, action)
    
    # Validation
    def validate_tool_arguments(self, tool_name, arguments)
```

### Design Pattern
**Facade Pattern**: Simplifies security operations by wrapping TFNRAuthenticator and providing a unified interface.

---

## 🔧 Key Components

### 1. Authentication (Delegates to TFNRAuthenticator)
```python
def login(self, username: str, password: str, save_credentials: bool = False):
    """Login with username/password"""
    return self.tfnr_auth.login_with_username_password(
        username, password, save_credentials
    )

def logout(self, remove_credentials: Optional[bool] = None):
    """Logout and optionally remove saved credentials"""
    return self.tfnr_auth.logout(remove_credentials)

def is_authenticated(self) -> bool:
    """Check if user is authenticated"""
    return self.tfnr_auth.has_valid_token()
```

### 2. Authorization (Placeholders for Future)
```python
def check_permission(self, user: str, permission: str) -> bool:
    """Check if user has permission (placeholder)"""
    # TODO: Implement permission checking
    return True  # Allow all for now

def has_tool_access(self, user: str, tool_name: str) -> bool:
    """Check if user can access tool (placeholder)"""
    # TODO: Implement tool access control
    return True  # Allow all for now
```

### 3. Rate Limiting (Placeholder)
```python
def check_rate_limit(self, user: str, action: str) -> bool:
    """Check if user is within rate limits (placeholder)"""
    # TODO: Implement rate limiting
    return True  # No limits for now
```

### 4. Validation
```python
def validate_tool_arguments(self, tool_name: str, arguments: Dict) -> bool:
    """Validate tool arguments"""
    # Basic validation - can be extended
    if not isinstance(arguments, dict):
        return False
    return True
```

---

## 💻 Usage Examples

### Basic Authentication
```python
from clients.security_manager import SecurityManager

security = SecurityManager()

# Login
success, msg = security.login("BROPRRIT", "password", save_credentials=True)
if success:
    print("✅ Logged in")
    
# Check if authenticated
if security.is_authenticated():
    token = security.get_auth_token()
    print(f"Token: {token}")

# Get session info
info = security.get_session_info()
print(info)

# Logout
security.logout(remove_credentials=False)
```

### In Unified Client
```python
from clients.unified_client import UnifiedMCPClient

client = UnifiedMCPClient()

# Security manager is automatically initialized
if not client.security.is_authenticated():
    success, msg = client.security.login("BROPRRIT", "password")

# Make authenticated call
result = client.call_tool('tfnr', 'execute_api_call', {
    'query': 'get sessions',
    'auth_token': client.security.get_auth_token()
})
```

### Permission Checking (Future)
```python
# When implemented:
if security.check_permission("BROPRRIT", "api.execute"):
    # Allow action
    pass

if security.has_tool_access("BROPRRIT", "execute_api_call"):
    # Allow tool usage
    pass

if security.check_rate_limit("BROPRRIT", "api_call"):
    # Within rate limit
    pass
```

---

## 🔗 Integration Points

### Used By
- **Unified Client** (`unified_client.py`): Main orchestrator
- **CLI Interface** (`cli_interface.py`): Command-line interface
- **Web Gateway** (`web_gateway.py`): REST API wrapper

### Uses
- **TFNR Authenticator** (`core/tfnr_authenticator.py`): Authentication backend

### Does NOT Use
- LLM Manager (independent)
- MCP Connector (independent)
- Database (independent)

---

## 📚 Related Documentation

- [TFNR Authenticator](../core/tfnr_authenticator.md) - Authentication backend
- [Unified Client](unified_client.md) - How Security Manager is used
- [CLI Usage](../usage/cli_usage.md) - Using security in CLI

---

**Status**: Basic authentication working ✅, Authorization features are placeholders for future implementation.
