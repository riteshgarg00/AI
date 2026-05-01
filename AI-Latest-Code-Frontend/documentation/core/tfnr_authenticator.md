# 🔐 TFNR Authenticator

> **OAuth2 authentication system for TFNR Registry API**

**File**: `core/tfnr_authenticator.py` (695 lines)

---

## 📋 Table of Contents
- [Overview](#overview)
- [Purpose](#purpose)
- [Architecture](#architecture)
- [Authentication Flow](#authentication-flow)
- [Key Methods](#key-methods)
- [Session Management](#session-management)
- [Usage Examples](#usage-examples)
- [Configuration](#configuration)
- [Testing](#testing)

---

## 🎯 Overview

**TFNR Authenticator** manages OAuth2 authentication with the TFNR Registry API. It handles login, token refresh, session persistence, and automatic token renewal.

### What It Does
- ✅ Username/password authentication (OAuth2)
- ✅ Token management (access + refresh)
- ✅ Auto-refresh before expiry
- ✅ Session override handling
- ✅ Credential persistence (encrypted)
- ✅ Token validation

### What It Does NOT Do
- ❌ No API calls (only authentication)
- ❌ No business logic
- ❌ No user management

---

## 🏗️ Architecture

### Class Structure
```python
class TFNRAuthenticator:
    def __init__(self, config_file: str = "api_key.env")
    
    # Authentication
    def login_with_username_password(username, password, save_credentials)
    def login_with_saved_credentials()
    def interactive_login()
    
    # Token Management
    def refresh_access_token()
    def ensure_valid_token()
    def has_valid_token()
    def get_auth_token()
    def get_auth_header()
    
    # Session Management
    def logout(remove_credentials)
    def get_session_info()
    
    # Private Methods
    def _load_saved_credentials()
    def _save_credentials(username, password, client_key, client_secret)
    def _remove_saved_credentials()
    def _handle_session_override(error_response)
```

### State Management
```python
# Authentication State
self.oauth_token: Optional[str]      # Access token
self.refresh_token: Optional[str]    # Refresh token
self.client_key: Optional[str]       # Client key
self.client_secret: Optional[str]    # Client secret
self.token_expiry: Optional[datetime]  # Token expiration
self.username: Optional[str]         # Current user
```

---

## 🔑 Authentication Flow

### Initial Login
```
User Credentials (username + password)
    ↓
POST /sec/session/open
    ↓
[Success] → OAuth Token + Refresh Token
    ↓
Store in memory + (optionally) save to api_key.env
    ↓
Set token_expiry = now + 60 minutes
    ↓
Return success
```

### Session Override Flow
```
POST /sec/session/open
    ↓
[Error 701003] "User already logged on"
    ↓
Extract sessOverrideKey from response
    ↓
POST /sec/session/open with sessOverrideKey
    ↓
[Success] → New session created
    ↓
Old session terminated
```

### Token Refresh Flow
```
Check: token_expiry approaching?
    ↓
[Yes] → POST /sec/session/refresh
    ↓
Send: refresh_token
    ↓
Receive: new oauth_token (refreshToken stays same)
    ↓
Update: oauth_token + token_expiry
    ↓
Return success
```

---

## 🔧 Key Methods

### 1. Login with Username/Password
```python
def login_with_username_password(
    self, 
    username: Optional[str] = None,
    password: Optional[str] = None, 
    save_credentials: bool = False
) -> Tuple[bool, str]:
    """
    Authenticate with TFNR using username/password
    
    Args:
        username: TFNR username (prompts if None)
        password: TFNR password (prompts if None)
        save_credentials: Save to api_key.env for future use
    
    Returns:
        (success: bool, message: str)
    
    Example:
        success, msg = auth.login_with_username_password(
            "BROPRRIT", 
            "MyPassword123",
            save_credentials=True
        )
    """
```

**Two-Attempt Flow**:
1. **Attempt 1**: Try normal login
2. **If Error 701003**: Extract override key, retry with override
3. **Success**: Store tokens, return

**Debug Output**:
- Full URL
- Payload (password masked)
- Response status
- Response body
- Token expiry time

### 2. Login with Saved Credentials
```python
def login_with_saved_credentials(self) -> Tuple[bool, str]:
    """
    Login using credentials saved in api_key.env
    
    Returns:
        (success: bool, message: str)
    
    Raises:
        ValueError: If no saved credentials found
    
    Example:
        if auth.has_saved_credentials():
            success, msg = auth.login_with_saved_credentials()
    """
```

**Reads from api_key.env**:
```
TFNR_USERNAME=BROPRRIT
TFNR_PASSWORD=encrypted_password
TFNR_CLIENT_KEY=key123
TFNR_CLIENT_SECRET=secret456
```

### 3. Refresh Access Token
```python
def refresh_access_token(self) -> Tuple[bool, str]:
    """
    Refresh access token using refresh token
    
    Returns:
        (success: bool, message: str)
    
    Called by: ensure_valid_token() automatically
    
    Example:
        success, msg = auth.refresh_access_token()
    """
```

**Endpoint**: `POST /sec/session/refresh`  
**Payload**: `{"refreshToken": self.refresh_token}`  
**Response**: New `oauthToken`, same `refreshToken`

### 4. Ensure Valid Token
```python
def ensure_valid_token(self) -> Tuple[bool, str]:
    """
    Ensure token is valid, refresh if needed
    
    Checks if token expires in < 5 minutes, refreshes if needed
    
    Returns:
        (success: bool, message: str)
    
    Usage: Call before every API request
    
    Example:
        auth.ensure_valid_token()
        # Now safe to make API call
    """
```

**Smart Refresh**:
- If expiry > 5 minutes → OK, do nothing
- If expiry ≤ 5 minutes → Refresh automatically
- If no refresh token → Return error

### 5. Get Auth Token/Header
```python
def get_auth_token(self) -> Optional[str]:
    """Get current OAuth token"""
    return self.oauth_token

def get_auth_header(self) -> Optional[str]:
    """Get authorization header value"""
    if not self.oauth_token:
        return None
    return f"Bearer {self.oauth_token}"
```

**Usage**:
```python
headers = {
    "Authorization": auth.get_auth_header(),
    "Accept-Version": "3.10"
}
```

### 6. Logout
```python
def logout(self, remove_credentials: Optional[bool] = None) -> Tuple[bool, str]:
    """
    Close TFNR session and optionally remove saved credentials
    
    Args:
        remove_credentials: 
            - True: Remove api_key.env entries
            - False: Keep saved credentials
            - None: Prompt user
    
    Returns:
        (success: bool, message: str)
    """
```

**Endpoint**: `POST /sec/session/close`  
**Payload**: `{"oauthToken": self.oauth_token}`

### 7. Get Session Info
```python
def get_session_info(self) -> Dict:
    """
    Get current session information
    
    Returns:
        {
            "authenticated": bool,
            "username": str,
            "token_valid": bool,
            "token_expiry": str (ISO format),
            "has_saved_credentials": bool,
            "base_url": str
        }
    """
```

---

## 💾 Session Management

### Credential Storage
**File**: `api_key.env`

**Format**:
```ini
# TFNR Authentication
TFNR_USERNAME=BROPRRIT
TFNR_PASSWORD=MySecurePassword123
TFNR_CLIENT_KEY=optional_client_key
TFNR_CLIENT_SECRET=optional_client_secret

# LLM API Keys
OPENAI_API_KEY=sk-...
GROQ_API_KEY=gsk_...
```

**Security**: 
- ⚠️ Plain text (consider encrypting in production)
- ✅ Not committed to git (in `.gitignore`)
- ✅ File permissions: 600 (owner read/write only)

### Token Lifecycle
```
Login → Token Created (60 min expiry)
    ↓
After 55 min → Auto-refresh (ensure_valid_token)
    ↓
New Token → Another 60 min expiry
    ↓
Logout → Token invalidated
```

### Session Override
**Problem**: User already logged in  
**Error**: 701003 "User is already logged on"  
**Solution**: Automatic override

```python
# First attempt fails with 701003
response = {"errList": [{"errCode": "701003", ...}], 
            "sessOverrideKey": "abc123"}

# Second attempt with override
payload = {
    "usrName": username,
    "password": password,
    "sessOverrideKey": "abc123"  # ← Override
}
# Success! Old session terminated
```

---

## 💻 Usage Examples

### Basic Login
```python
from core.tfnr_authenticator import TFNRAuthenticator

auth = TFNRAuthenticator()

# Login with username/password
success, msg = auth.login_with_username_password(
    "BROPRRIT", 
    "MyPassword123",
    save_credentials=False
)

if success:
    print("✅ Logged in!")
    print(f"Token: {auth.get_auth_token()}")
else:
    print(f"❌ Login failed: {msg}")
```

### Save Credentials for Future
```python
# First time: save credentials
auth.login_with_username_password(
    "BROPRRIT",
    "MyPassword123",
    save_credentials=True  # ← Saves to api_key.env
)

# Future runs: auto-login
auth = TFNRAuthenticator()
if auth.has_saved_credentials():
    success, msg = auth.login_with_saved_credentials()
```

### Interactive Login
```python
# Prompts user for username/password
auth = TFNRAuthenticator()
success, msg = auth.interactive_login()
```

### Ensure Token Valid Before API Call
```python
# Before every TFNR API call
auth.ensure_valid_token()  # Auto-refreshes if needed

# Make API call
headers = {"Authorization": auth.get_auth_header()}
response = requests.get(tfnr_api_url, headers=headers)
```

### Logout
```python
# Logout and keep credentials
auth.logout(remove_credentials=False)

# Logout and remove credentials
auth.logout(remove_credentials=True)

# Logout with prompt
auth.logout()  # Asks user
```

### Check Session Status
```python
info = auth.get_session_info()
print(info)
# {
#   "authenticated": True,
#   "username": "BROPRRIT",
#   "token_valid": True,
#   "token_expiry": "2024-05-01T15:30:00",
#   "has_saved_credentials": True,
#   "base_url": "https://..."
# }
```

---

## ⚙️ Configuration

### Environment Variables
Not used directly (credentials in `api_key.env` file)

### TFNR API Endpoints
```python
BASE_URL = "https://e2e1-admin-api-tfnregistry.tfnregistrypoc.com/v3/ip/admin"

ENDPOINTS = {
    "login": f"{BASE_URL}/sec/session/open",
    "logout": f"{BASE_URL}/sec/session/close",
    "refresh": f"{BASE_URL}/sec/session/refresh"
}
```

### Token Expiry
```python
TOKEN_EXPIRY_MINUTES = 60  # TFNR default
REFRESH_THRESHOLD_MINUTES = 5  # Refresh if < 5 min remaining
```

---

## 🔗 Dependencies

### External Libraries
```python
import requests  # HTTP client
import json      # JSON parsing
from pathlib import Path  # File paths
from datetime import datetime, timedelta  # Token expiry
from typing import Tuple, Dict, Optional  # Type hints
```

### Python Packages
```
requests>=2.31.0    # HTTP client
```

### External Services
- **TFNR Registry API**: `https://e2e1-admin-api-tfnregistry.tfnregistrypoc.com`

---

## 🧪 Testing

### Test Login
```python
def test_login():
    auth = TFNRAuthenticator()
    success, msg = auth.login_with_username_password(
        "BROPRRIT",
        "Wipro@1132",
        save_credentials=False
    )
    assert success, msg
    assert auth.has_valid_token()
    assert auth.get_auth_token() is not None
```

### Test Token Refresh
```python
def test_token_refresh():
    auth = TFNRAuthenticator()
    auth.login_with_username_password("BROPRRIT", "Wipro@1132")
    
    old_token = auth.get_auth_token()
    
    # Force refresh
    success, msg = auth.refresh_access_token()
    assert success
    
    new_token = auth.get_auth_token()
    assert new_token != old_token
```

### Test Logout
```python
def test_logout():
    auth = TFNRAuthenticator()
    auth.login_with_username_password("BROPRRIT", "Wipro@1132")
    
    success, msg = auth.logout(remove_credentials=False)
    assert success
    assert not auth.has_valid_token()
```

---

## 🚨 Error Handling

### Common Errors

**1. Invalid Credentials**
```
Error 701001: Invalid username or password
Solution: Check credentials
```

**2. Session Already Active**
```
Error 701003: User already logged on
Solution: Automatic override (handled internally)
```

**3. Token Expired**
```
Error 701002: Token expired
Solution: Call refresh_access_token() or login again
```

**4. Network Error**
```
Error: Connection refused
Solution: Check internet, VPN, firewall
```

---

## 🔄 Data Flow

```
Client/Server
    ↓
TFNRAuthenticator.login_with_username_password()
    ↓
POST https://e2e1-admin-api-tfnregistry.tfnregistrypoc.com/v3/ip/admin/sec/session/open
    ↓
TFNR Registry (validates credentials)
    ↓
[Success] → {oauthToken, refreshToken, scope}
    ↓
Store tokens in memory
    ↓
(Optional) Save credentials to api_key.env
    ↓
Return (True, "Success message")
```

---

## 🎯 Best Practices

### 1. **Always Use ensure_valid_token()**
```python
# Before every API call
auth.ensure_valid_token()
headers = {"Authorization": auth.get_auth_header()}
```

### 2. **Save Credentials in Development**
```python
# First run
auth.login_with_username_password(username, password, save_credentials=True)

# Subsequent runs
if auth.has_saved_credentials():
    auth.login_with_saved_credentials()
```

### 3. **Handle Errors Gracefully**
```python
success, msg = auth.login_with_username_password(...)
if not success:
    logger.error(f"Auth failed: {msg}")
    sys.exit(1)
```

### 4. **Logout on Exit**
```python
try:
    # Do work
    pass
finally:
    auth.logout(remove_credentials=False)
```

---

## 🔗 Integration Points

### Used By
- **Security Manager** (`clients/security_manager.py`)
- **TFNR Servers** (`servers/tfnr_mcp_*.py`)
- **Tests** (`tests/test_*.py`)

### Uses
- **TFNR Registry API**: External authentication service
- **File System**: `api_key.env` for credential storage

### Does NOT Use
- Database (independent)
- MCP protocol (independent)
- LLMs (independent)

---

## 📚 Related Documentation

- [Security Manager](../clients/security_manager.md) - Wraps TFNR Authenticator
- [TFNR Server](../servers/tfnr_mcp_http.md) - Uses authenticator for API calls
- [API Testing](../usage/api_testing.md) - Testing with authentication

---

**Next**: See [mcp_servers.json](../config/mcp_servers_json.md) for server configuration.
