# TFNR Authentication System

**Complete guide to TFNR OAuth2 authentication implementation**

---

## Overview

The TFNR Authentication system (`tfnr_authenticator.py`) provides enterprise-grade OAuth2 authentication for accessing Toll-Free Number Registry APIs. It includes session management, credential persistence, and automatic token refresh.

## Architecture

### Components

```
┌────────────────────────────────────────────────────────┐
│          TFNR Authenticator Module                      │
│                                                          │
│  ┌─────────────────┐    ┌──────────────────┐          │
│  │ Login Methods   │    │ Session Manager  │          │
│  │ - Username/Pass │    │ - Auto Override  │          │
│  │ - Saved Creds   │    │ - Token Refresh  │          │
│  │ - Auto Refresh  │    │ - Expiry Monitor │          │
│  └─────────────────┘    └──────────────────┘          │
│                                                          │
│  ┌─────────────────────────────────────────┐           │
│  │ Credential Store (api_key.env)          │           │
│  │ - Username, Password                    │           │
│  │ - Client Key, Client Secret             │           │
│  │ - Refresh Token                         │           │
│  └─────────────────────────────────────────┘           │
└────────────────────────────────────────────────────────┘
                         │
                         ▼
        ┌────────────────────────────────┐
        │ TFNR E2E1 Environment          │
        │ OAuth2 + Session Endpoints     │
        └────────────────────────────────┘
```

## Environment Configuration

### E2E1 Testing Environment

```python
BASE_URL = "https://e2e1-admin-api-tfnregistry.tfnregistrypoc.com/v3/ip/admin"
OAUTH_BASE_URL = "https://e2e1-admin-api-tfnregistry.tfnregistrypoc.com"
```

### Endpoints

| Endpoint | URL | Method | Purpose |
|----------|-----|--------|---------|
| **Session Open** | `/sec/session/open` | POST | Username/Password login |
| **Session Close** | `/sec/session/close` | PUT | Logout |
| **OAuth Token** | `/oauth2/token` | POST | Token refresh |

## Authentication Methods

### 1. Username/Password Login

**Flow:**
```
User Input
  ↓
Validate Credentials (6+ chars username, 6+ chars password)
  ↓
POST /sec/session/open
  ↓
Handle Session Override (if needed)
  ↓
Receive OAuth Token + Refresh Token
  ↓
Optional: Save Credentials
```

**Implementation:**
```python
def login_with_username_password(username: str, password: str) -> Tuple[bool, str]:
    # Validate inputs
    # POST to /sec/session/open
    # Handle 701003 (session override)
    # Store tokens
    # Optionally save credentials to api_key.env
```

**Session Override:**
```
Error Code: 701003
Message: "Session already opened for the user"
Action: Auto-override with overrideKey
```

### 2. Saved Credentials (OAuth Refresh Token)

**Flow:**
```
Load Credentials from api_key.env
  ↓
Check has_saved_credentials()
  ↓
Try OAuth Refresh Token
  ↓
If 400/401: Fallback to Username/Password
  ↓
Success: Update tokens
```

**Implementation:**
```python
def login_with_saved_credentials() -> Tuple[bool, str]:
    # Try refresh token first
    # If fails (400/expired), use password fallback
    # Update tokens
```

**Fallback Logic:**
- Refresh token valid → Fast OAuth refresh
- Refresh token expired → Automatic password login
- No user intervention required

### 3. Auto Token Refresh

**Monitoring:**
```python
def has_valid_token() -> bool:
    if not self.oauth_token or not self.token_expiry:
        return False
    time_remaining = (self.token_expiry - datetime.now()).total_seconds()
    return time_remaining > 300  # 5 minutes buffer
```

**Refresh Trigger:**
- At 55 minutes (5-minute buffer before 60-minute expiry)
- Transparent background process
- User sees no interruption

## Credential Management

### Storage Format (api_key.env)

```ini
# TFNR Authentication Credentials (Auto-saved)
TFNR_BASE_URL=https://e2e1-admin-api-tfnregistry.tfnregistrypoc.com/v3/ip/admin
TFNR_USERNAME=BROPRRIT
TFNR_PASSWORD=Wipro@1132
TFNR_CLIENT_KEY=PCAfZ3tR_2jfzIC2aOhSF5_vtu8a
TFNR_CLIENT_SECRET=CCh2SAKmL5owjS7SVnqS3kDO1YYa
TFNR_REFRESH_TOKEN=d1dd7bf8-21a5-4a1b-b9b5-0f3ddfe1ec60
```

### Save/Load Operations

**Save:**
```python
def _save_credentials(username, password, client_key, client_secret, refresh_token):
    # Remove existing TFNR section
    # Append new credentials
    # Write to api_key.env
```

**Load:**
```python
def _load_saved_credentials():
    # Read api_key.env
    # Parse TFNR_* keys
    # Store in memory (username, password, tokens)
```

**Remove:**
```python
def _remove_saved_credentials():
    # Remove TFNR section from file
    # Clear in-memory variables
    # username, password, client_key, client_secret, refresh_token = None
```

### Credential Check

```python
def has_saved_credentials() -> bool:
    return bool(
        self.client_key and 
        self.client_secret and 
        self.refresh_token  # All 3 required
    )
```

## Integration with MCP Clients

### Auto-Detection in Tool Calls

```python
def call_tool(self, server_name: str, tool_name: str, args: Dict):
    # Check if TFNR tool
    if server_name == "tfnr":
        # Auto-authenticate if needed
        if not self.tfnr_auth.has_valid_token():
            print("\n🔐 TFNR Authentication Required")
            success, msg = self.tfnr_auth.login()
            if not success:
                return {"error": msg}
    
    # Execute tool
    return self._execute_tool(server_name, tool_name, args)
```

### Manual Authentication Commands

**In Interactive Mode:**
```
Option 6: TFNR Login
Option 7: TFNR Logout  
Option 8: TFNR Status
```

**Implementation:**
```python
if choice == '6':
    self.tfnr_auth.login()
elif choice == '7':
    self.tfnr_auth.logout()
elif choice == '8':
    self.tfnr_auth.print_status()
```

## Security Considerations

### 1. Credential Storage
- ✅ Stored in local `api_key.env` file
- ✅ Not committed to Git (in `.gitignore`)
- ⚠️  Plain text storage (acceptable for dev, encrypt for prod)

### 2. Token Expiry
- ✅ Access Token: 60 minutes
- ✅ Refresh Token: 24 hours
- ✅ Auto-refresh at 55 minutes

### 3. Session Management
- ✅ Auto session override (prevents lockouts)
- ✅ Proper logout clears server-side session
- ✅ Optional credential removal on logout

### 4. Production Recommendations
- 🔐 Encrypt `api_key.env` at rest
- 🔐 Use environment-specific credentials
- 🔐 Implement credential rotation policy
- 🔐 Add audit logging for authentication events
- 🔐 Use HTTPS for all API communications (already implemented)

## Bug Fixes History

### Issue 1: Credential Cleanup on Logout
**Problem:** After logout with "no" to save, next login still showed "use saved credentials" → 400 error

**Root Cause:** In-memory variables not cleared when removing from file

**Fix:**
```python
def _remove_saved_credentials(self):
    # Remove from file
    # Added: Clear in-memory variables
    self.username = None
    self.password = None  # Added
    self.client_key = None
    self.client_secret = None
    self.refresh_token = None
```

### Issue 2: Password Not Loaded
**Problem:** Saved credentials couldn't fall back to password login

**Root Cause:** Password not loaded from `api_key.env`

**Fix:**
```python
def _load_saved_credentials(self):
    # Added password loading
    elif key == 'TFNR_PASSWORD' and value:
        self.password = value
```

### Issue 3: Refresh Token 400 Error After Logout
**Problem:** Logout invalidates refresh token, next login fails with 400

**Root Cause:** No fallback from expired refresh token

**Fix:**
```python
def login_with_saved_credentials(self):
    # Try refresh token
    if response.status_code != 200:
        # Fallback to password
        if self.username and self.password:
            return self.login_with_username_password(username, password)
```

### Issue 4: Token Expiry Type Error
**Problem:** `TypeError: unsupported type for timedelta seconds component: str`

**Root Cause:** TFNR API returns `expiresIn` as string "3600", not int 3600

**Fix:**
```python
expires_in = data.get('expires_in', 3600)
if isinstance(expires_in, str):
    expires_in = int(expires_in)
self.token_expiry = datetime.now() + timedelta(seconds=expires_in)
```

## Usage Examples

### Example 1: First-Time Login

```python
from tfnr_authenticator import TFNRAuthenticator

auth = TFNRAuthenticator()

# Login with credentials
success, message = auth.login_with_username_password("BROPRRIT", "Wipro@1132")

if success:
    print("✅ Authenticated!")
    print(f"Token expires at: {auth.token_expiry}")
    
    # Save for future use
    save = input("Save credentials? (yes/no): ")
    if save.lower() == 'yes':
        auth._save_credentials(
            "BROPRRIT", "Wipro@1132",
            auth.client_key, auth.client_secret, auth.refresh_token
        )
```

### Example 2: Login with Saved Credentials

```python
auth = TFNRAuthenticator()  # Auto-loads from api_key.env

if auth.has_saved_credentials():
    success, message = auth.login_with_saved_credentials()
    if success:
        print("✅ Logged in with saved credentials!")
```

### Example 3: Check and Refresh Token

```python
auth = TFNRAuthenticator()

# Before making API call
if not auth.has_valid_token():
    print("Token expired or missing, refreshing...")
    success, msg = auth.refresh_access_token()
    
if auth.has_valid_token():
    # Make TFNR API call
    headers = {"Authorization": f"Bearer {auth.oauth_token}"}
    # ... API request
```

### Example 4: Logout with Options

```python
auth = TFNRAuthenticator()

# Logout
success, message = auth.logout()

# Prompts user: "Remove saved credentials? (yes/no)"
# - yes: Clears api_key.env and memory
# - no: Keeps credentials for next login
```

## Testing

### Unit Tests

```python
def test_credential_save_load():
    auth = TFNRAuthenticator()
    
    # Save test credentials
    auth._save_credentials("test_user", "test_pass", "key", "secret", "refresh")
    
    # Create new instance to load
    auth2 = TFNRAuthenticator()
    assert auth2.username == "test_user"
    assert auth2.password == "test_pass"
    
    # Cleanup
    auth2._remove_saved_credentials()
    
    # Verify removal
    auth3 = TFNRAuthenticator()
    assert not auth3.has_saved_credentials()
```

### Integration Tests

```bash
# Test with real credentials
python unified_http_client.py

# Choose option 6: TFNR Login
# Enter: BROPRRIT / Wipro@1132
# Verify: ✅ Authentication successful

# Choose option 8: TFNR Status
# Verify: Shows token expiry, time remaining

# Choose option 5: Call a tool
# Select: tfnr_api_discover
# Verify: Auto-authenticated if needed
```

## Troubleshooting

### Issue: 404 Not Found on Login

**Symptom:** `HTTP 404` when calling `/sec/session/open`

**Solution:** Verify BASE_URL includes `/v3/ip/admin` path
```python
# Correct
BASE_URL = "https://e2e1-admin-api-tfnregistry.tfnregistrypoc.com/v3/ip/admin"

# Wrong
BASE_URL = "https://e2e1-admin-api-tfnregistry.tfnregistrypoc.com"
```

### Issue: 400 Bad Request on Saved Credentials

**Symptom:** Login with saved credentials fails with `HTTP 400`

**Solution:** Refresh token likely expired, will auto-fallback to password. Ensure password is saved in api_key.env.

### Issue: 701003 Session Override Loop

**Symptom:** Keeps asking for session override

**Solution:** System now auto-overrides. If looping, check that override key is being sent in second request.

### Issue: Credentials Not Persisting

**Symptom:** After saving, next login doesn't show saved credentials

**Solution:** Check `api_key.env` file permissions and that TFNR section is present. Verify `has_saved_credentials()` returns True.

## Future Enhancements

### Planned Features
1. **Encrypted Credential Storage**: Use keyring or encryption at rest
2. **Multi-Environment Support**: Switch between E2E1, UAT, Production
3. **Token Refresh Background Thread**: Completely transparent refresh
4. **Audit Logging**: Track all authentication events
5. **Credential Rotation**: Automatic password change reminders
6. **2FA Support**: If TFNR adds two-factor authentication

### Production Readiness
- [ ] Implement encryption for api_key.env
- [ ] Add comprehensive error logging
- [ ] Set up monitoring for auth failures
- [ ] Implement rate limiting for login attempts
- [ ] Add session timeout warnings
- [ ] Document disaster recovery procedures

---

## References

- **TFNR API Documentation**: `docs/TFNR_APIs_Admin.json`
- **OAuth2 RFC**: https://tools.ietf.org/html/rfc6749
- **Implementation**: `tfnr_authenticator.py`
- **Integration Examples**: `unified_http_client.py`, `unified_stdio_client.py`

---

*Last Updated: May 1, 2026*
