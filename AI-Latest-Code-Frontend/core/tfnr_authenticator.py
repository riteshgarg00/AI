"""
TFNR Authenticator Module
Handles TFNR authentication with multiple methods:
1. Username + Password (via /sec/session/open)
2. Saved Credentials (clientKey + clientSecret)
3. Automatic Token Refresh (refreshToken)

Features:
- Interactive credential collection
- Optional credential saving to api_key.env
- Automatic token refresh (60-minute expiry)
- Session management and logout
- Session override handling
"""

import os
import json
import base64
import requests
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, Tuple
import getpass


class TFNRAuthenticator:
    """
    TFNR Authentication Manager
    
    Handles all TFNR authentication flows including:
    - Username/Password login
    - OAuth token management
    - Automatic token refresh
    - Credential persistence
    """
    
    # E2E Environment URL (as used in current implementation)
    BASE_URL = "https://e2e1-admin-api-tfnregistry.tfnregistrypoc.com/v3/ip/admin"
    OAUTH_BASE_URL = "https://e2e1-admin-api-tfnregistry.tfnregistrypoc.com"  # OAuth token endpoint uses different base
    SESSION_OPEN_ENDPOINT = "/sec/session/open"
    SESSION_CLOSE_ENDPOINT = "/sec/session/close"
    TOKEN_ENDPOINT = "/token"
    
    def __init__(self, config_file: str = "api_key.env"):
        """
        Initialize TFNR Authenticator
        
        Args:
            config_file: Path to configuration file for saving credentials
        """
        self.config_file = config_file
        self.config_path = Path(config_file)
        
        # Authentication state
        self.oauth_token: Optional[str] = None
        self.refresh_token: Optional[str] = None
        self.client_key: Optional[str] = None
        self.client_secret: Optional[str] = None
        self.token_expiry: Optional[datetime] = None
        self.username: Optional[str] = None
        
        # Load saved credentials if available
        self._load_saved_credentials()
    
    def _load_saved_credentials(self) -> None:
        """Load saved credentials from api_key.env file"""
        if not self.config_path.exists():
            return
        
        try:
            with open(self.config_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    
                    if '=' in line:
                        key, value = line.split('=', 1)
                        key = key.strip()
                        value = value.strip().strip('"\'')
                        
                        if key == 'TFNR_USERNAME' and value:
                            self.username = value
                        elif key == 'TFNR_PASSWORD' and value:
                            self.password = value
                        elif key == 'TFNR_CLIENT_KEY' and value:
                            self.client_key = value
                        elif key == 'TFNR_CLIENT_SECRET' and value:
                            self.client_secret = value
                        elif key == 'TFNR_REFRESH_TOKEN' and value:
                            self.refresh_token = value
        except Exception as e:
            print(f"⚠️  Warning: Could not load saved credentials: {e}")
    
    def _save_credentials(self, username: str, password: str, 
                         client_key: str, client_secret: str, 
                         refresh_token: str) -> None:
        """
        Save credentials to api_key.env file
        
        Args:
            username: TFNR username
            password: TFNR password
            client_key: OAuth client key
            client_secret: OAuth client secret
            refresh_token: OAuth refresh token
        """
        # Read existing config
        config_lines = []
        tfnr_keys = {
            'TFNR_BASE_URL', 'TFNR_USERNAME', 'TFNR_PASSWORD',
            'TFNR_CLIENT_KEY', 'TFNR_CLIENT_SECRET', 'TFNR_REFRESH_TOKEN'
        }
        
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                for line in f:
                    # Skip existing TFNR credential lines
                    if not any(line.strip().startswith(key) for key in tfnr_keys):
                        config_lines.append(line.rstrip())
        
        # Add TFNR credentials section
        config_lines.append("")
        config_lines.append("# TFNR Authentication Credentials (Auto-saved)")
        config_lines.append(f"TFNR_BASE_URL={self.BASE_URL}")
        config_lines.append(f"TFNR_USERNAME={username}")
        config_lines.append(f"TFNR_PASSWORD={password}")
        config_lines.append(f"TFNR_CLIENT_KEY={client_key}")
        config_lines.append(f"TFNR_CLIENT_SECRET={client_secret}")
        config_lines.append(f"TFNR_REFRESH_TOKEN={refresh_token}")
        
        # Write back
        with open(self.config_path, 'w') as f:
            f.write('\n'.join(config_lines) + '\n')
        
        print(f"✅ Credentials saved to {self.config_file}")
    
    def _remove_saved_credentials(self) -> None:
        """Remove TFNR credentials from api_key.env file"""
        if not self.config_path.exists():
            return
        
        config_lines = []
        tfnr_keys = {
            'TFNR_BASE_URL', 'TFNR_USERNAME', 'TFNR_PASSWORD',
            'TFNR_CLIENT_KEY', 'TFNR_CLIENT_SECRET', 'TFNR_REFRESH_TOKEN'
        }
        
        with open(self.config_path, 'r') as f:
            skip_section = False
            for line in f:
                stripped = line.strip()
                
                # Check if this is the start of TFNR Auto-saved section
                if "TFNR Authentication Credentials (Auto-saved)" in stripped:
                    skip_section = True
                    continue
                
                # If we're in skip mode, skip all TFNR-related lines
                if skip_section:
                    if any(stripped.startswith(key) for key in tfnr_keys):
                        continue
                    elif stripped == '':
                        # Skip empty lines in the TFNR section
                        continue
                    else:
                        # We've hit a non-TFNR line, stop skipping
                        skip_section = False
                
                # Keep all other lines
                config_lines.append(line.rstrip())
        
        with open(self.config_path, 'w') as f:
            f.write('\n'.join(config_lines) + '\n')
        
        # Clear in-memory credentials
        self.username = None
        self.password = None
        self.client_key = None
        self.client_secret = None
        self.refresh_token = None
        
        print("✅ Credentials removed from file and memory")
    
    def has_saved_credentials(self) -> bool:
        """Check if saved credentials are available"""
        return bool(self.client_key and self.client_secret and self.refresh_token)
    
    def has_valid_token(self) -> bool:
        """Check if current token is valid and not expired"""
        if not self.oauth_token:
            return False
        
        if not self.token_expiry:
            return False
        
        # Add 5-minute buffer before expiry
        return datetime.now() < self.token_expiry - timedelta(minutes=5)
    
    def _handle_session_override(self, error_response: Dict) -> Optional[str]:
        """
        Handle session override scenario
        
        Args:
            error_response: Error response from /session/open
        
        Returns:
            Session override key if user wants to override, None otherwise
        """
        sess_override_key = error_response.get('sessOverrideKey')
        if not sess_override_key:
            return None
        
        print("\n⚠️  Active Session Detected!")
        print("You already have an active session for this user.")
        print("Automatically overriding the existing session...")
        
        return sess_override_key
    
    def login_with_username_password(self, username: Optional[str] = None, 
                                     password: Optional[str] = None,
                                     save_credentials: Optional[bool] = None) -> Tuple[bool, str]:
        """
        Login using username and password
        
        Args:
            username: TFNR username (will prompt if not provided)
            password: TFNR password (will prompt if not provided)
            save_credentials: Whether to save credentials (will prompt if not provided)
        
        Returns:
            (success: bool, message: str)
        """
        print("\n" + "="*60)
        print("TFNR Authentication - Username/Password Login")
        print("="*60)
        
        # Collect credentials
        if not username:
            username = input("Enter TFNR Username (6-8 characters): ").strip()
        
        if not password:
            password = getpass.getpass("Enter TFNR Password: ").strip()
        
        # Validate input
        if not (6 <= len(username) <= 8):
            return False, "❌ Username must be 6-8 characters"
        
        if not password or len(password) < 6:
            return False, "❌ Password must be at least 6 characters"
        
        # Prepare request
        url = f"{self.BASE_URL}{self.SESSION_OPEN_ENDPOINT}"
        payload = {
            "usrName": username,
            "password": password,
            "withPerm": False
        }
        
        # DEBUG: Show what we're sending
        print(f"\n{'='*70}")
        print("DEBUG: TFNR Authentication Request")
        print(f"{'='*70}")
        print(f"🌐 Full URL: {url}")
        print(f"📦 Payload: {{'usrName': '{username}', 'password': '***', 'withPerm': False}}")
        print(f"🔧 Method: POST")
        print(f"{'='*70}")
        
        sess_override_key = None
        max_retries = 2
        
        for attempt in range(max_retries):
            if sess_override_key:
                payload["sessOverrideKey"] = sess_override_key
            
            try:
                print(f"\n🔄 Authenticating with TFNR server (Attempt {attempt + 1}/{max_retries})...")
                response = requests.post(url, json=payload, timeout=30)
                
                # DEBUG: Show response details
                print(f"\n{'='*70}")
                print("DEBUG: TFNR Response")
                print(f"{'='*70}")
                print(f"📊 Status Code: {response.status_code}")
                print(f"📋 Response Headers: {dict(response.headers)}")
                print(f"📄 Response Body (first 500 chars):")
                print(response.text[:500])
                print(f"{'='*70}")
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # Check for error in response
                    if 'errList' in data and data['errList']:
                        error = data['errList'][0]
                        
                        print(f"⚠️  API returned error in 200 response:")
                        print(f"   Error Code: {error.get('errCode')}")
                        print(f"   Error Message: {error.get('errMsg')}")
                        
                        # Handle session override
                        if error.get('errCode') == '701003':
                            sess_override_key = self._handle_session_override(data)
                            if not sess_override_key:
                                return False, "Login cancelled"
                            continue  # Retry with override key
                        else:
                            return False, f"❌ Authentication failed: {error.get('errMsg', 'Unknown error')}"
                    
                    # Extract tokens
                    self.oauth_token = data.get('oauthToken')
                    self.refresh_token = data.get('refreshToken')
                    self.client_key = data.get('clientKey')
                    self.client_secret = data.get('clientSecret')
                    self.username = username
                    
                    # Calculate expiry (60 minutes) - convert to int if string
                    expires_in = data.get('expiresIn', 3600)
                    if isinstance(expires_in, str):
                        expires_in = int(expires_in)
                    self.token_expiry = datetime.now() + timedelta(seconds=expires_in)
                    
                    print(f"✅ Authentication successful!")
                    print(f"   Token expires in: {expires_in // 60} minutes")
                    
                    # Ask to save credentials
                    if save_credentials is None:
                        save_input = input("\n💾 Do you want to save credentials for future use? (yes/no): ").strip().lower()
                        save_credentials = save_input in ['yes', 'y']
                    
                    if save_credentials:
                        self._save_credentials(username, password, self.client_key, 
                                              self.client_secret, self.refresh_token)
                    else:
                        print("ℹ️  Credentials will not be saved (session only)")
                    
                    return True, "Authentication successful"
                
                elif response.status_code == 401:
                    print(f"\n❌ HTTP 401 Unauthorized")
                    print(f"   This usually means invalid credentials")
                    return False, "❌ Invalid username or password (401)"
                
                elif response.status_code == 404:
                    print(f"\n❌ HTTP 404 Not Found")
                    print(f"   The endpoint does not exist at this URL")
                    print(f"   URL tried: {url}")
                    return False, f"❌ Authentication endpoint not found (404). Check URL: {url}"
                
                else:
                    print(f"\n❌ HTTP {response.status_code} Error")
                    print(f"   Unexpected status code")
                    try:
                        error_body = response.json()
                        print(f"   Error body: {error_body}")
                    except:
                        print(f"   Response text: {response.text[:200]}")
                    return False, f"❌ Authentication failed: HTTP {response.status_code}"
            
            except requests.exceptions.Timeout:
                print(f"\n❌ Connection Timeout")
                print(f"   Server did not respond within 30 seconds")
                return False, "❌ Connection timeout - TFNR server not responding"
            
            except requests.exceptions.ConnectionError as e:
                print(f"\n❌ Connection Error")
                print(f"   Could not connect to: {self.BASE_URL}")
                print(f"   Error: {str(e)}")
                return False, f"❌ Cannot connect to TFNR server at {self.BASE_URL}"
            
            except Exception as e:
                print(f"\n❌ Unexpected Exception")
                print(f"   Error: {str(e)}")
                import traceback
                traceback.print_exc()
                return False, f"❌ Authentication error: {str(e)}"
        
        return False, "❌ Authentication failed after retries"
    
    def login_with_saved_credentials(self) -> Tuple[bool, str]:
        """
        Login using saved client key and secret (OAuth password grant)
        Falls back to username/password if refresh token is invalid
        
        Returns:
            (success: bool, message: str)
        """
        if not self.has_saved_credentials():
            return False, "❌ No saved credentials found"
        
        print("\n" + "="*60)
        print("TFNR Authentication - Using Saved Credentials")
        print("="*60)
        print(f"Username: {self.username or 'Unknown'}")
        
        # First, try using refresh token
        if self.refresh_token:
            # Use OAuth token endpoint with refresh token grant
            url = f"{self.OAUTH_BASE_URL}{self.TOKEN_ENDPOINT}"
            
            # Create Basic Auth header
            credentials = f"{self.client_key}:{self.client_secret}"
            encoded_credentials = base64.b64encode(credentials.encode()).decode()
            
            headers = {
                "Authorization": f"Basic {encoded_credentials}",
                "Content-Type": "application/x-www-form-urlencoded"
            }
            
            # Use refresh token grant
            payload = {
                "grant_type": "refresh_token",
                "refresh_token": self.refresh_token
            }
            
            try:
                print(f"\n🔄 Attempting login with refresh token...")
                response = requests.post(url, data=payload, headers=headers, timeout=30)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    self.oauth_token = data.get('access_token')
                    self.refresh_token = data.get('refresh_token', self.refresh_token)
                    
                    # Calculate expiry - convert to int if string
                    expires_in = data.get('expires_in', 3600)
                    if isinstance(expires_in, str):
                        expires_in = int(expires_in)
                    self.token_expiry = datetime.now() + timedelta(seconds=expires_in)
                    
                    print(f"✅ Authentication successful with refresh token!")
                    print(f"   Token expires in: {expires_in // 60} minutes")
                    
                    return True, "Authentication successful"
                
                else:
                    print(f"⚠️  Refresh token invalid (HTTP {response.status_code})")
                    print(f"   Falling back to username/password login...")
                    
            except Exception as e:
                print(f"⚠️  Refresh token login failed: {e}")
                print(f"   Falling back to username/password login...")
        
        # Fallback: Use username/password if we have them saved
        if self.username and hasattr(self, 'password') and self.password:
            print(f"\n🔄 Attempting login with username/password...")
            return self.login_with_username_password(self.username, self.password)
        
        return False, "❌ Cannot login - refresh token expired and no password saved"
    
    def refresh_access_token(self) -> Tuple[bool, str]:
        """
        Refresh access token using refresh token
        
        Returns:
            (success: bool, message: str)
        """
        if not self.refresh_token or not self.client_key or not self.client_secret:
            return False, "Missing refresh credentials"
        
        url = f"{self.OAUTH_BASE_URL}{self.TOKEN_ENDPOINT}"
        
        # Create Basic Auth header
        credentials = f"{self.client_key}:{self.client_secret}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        
        headers = {
            "Authorization": f"Basic {encoded_credentials}",
            "Content-Type": "application/x-www-form-urlencoded"
        }
        
        payload = {
            "grant_type": "refresh_token",
            "refresh_token": self.refresh_token
        }
        
        try:
            print(f"\n🔄 Refreshing access token...")
            response = requests.post(url, data=payload, headers=headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                
                self.oauth_token = data.get('access_token')
                # Update refresh token if provided
                if 'refresh_token' in data:
                    self.refresh_token = data['refresh_token']
                
                # Calculate expiry - convert to int if string
                expires_in = data.get('expires_in', 3600)
                if isinstance(expires_in, str):
                    expires_in = int(expires_in)
                self.token_expiry = datetime.now() + timedelta(seconds=expires_in)
                
                print(f"✅ Token refreshed successfully!")
                print(f"   New token expires in: {expires_in // 60} minutes")
                
                return True, "Token refreshed"
            
            else:
                return False, f"Token refresh failed: HTTP {response.status_code}"
        
        except Exception as e:
            return False, f"Token refresh error: {str(e)}"
    
    def ensure_valid_token(self) -> Tuple[bool, str]:
        """
        Ensure we have a valid access token (refresh if needed)
        
        Returns:
            (success: bool, message: str)
        """
        # Check if token is valid
        if self.has_valid_token():
            return True, "Token is valid"
        
        # Try to refresh token
        if self.refresh_token:
            print("⏰ Access token expired, refreshing automatically...")
            return self.refresh_access_token()
        
        return False, "No valid token and cannot refresh"
    
    def logout(self, remove_credentials: Optional[bool] = None) -> Tuple[bool, str]:
        """
        Logout and close TFNR session
        
        Args:
            remove_credentials: Whether to remove saved credentials (will prompt if None)
        
        Returns:
            (success: bool, message: str)
        """
        if not self.oauth_token:
            return False, "No active session to logout"
        
        print("\n" + "="*60)
        print("TFNR Logout - Closing Session")
        print("="*60)
        
        url = f"{self.BASE_URL}{self.SESSION_CLOSE_ENDPOINT}"
        headers = {
            "Authorization": f"Bearer {self.oauth_token}",
            "Content-Type": "application/json"
        }
        payload = {}
        
        try:
            print("🔄 Closing TFNR session...")
            response = requests.put(url, json=payload, headers=headers, timeout=30)
            
            if response.status_code == 200:
                print("✅ Session closed successfully!")
                
                # Handle credential removal
                if self.has_saved_credentials():
                    if remove_credentials is None:
                        # Prompt user
                        remove = input("\n🗑️  Do you want to remove saved credentials? (yes/no): ").strip().lower()
                        remove_credentials = remove in ['yes', 'y']
                    
                    if remove_credentials:
                        self._remove_saved_credentials()
                        print("✅ Saved credentials removed")
                    else:
                        print("ℹ️  Saved credentials kept for future use")
                
                # Clear session state
                self.oauth_token = None
                self.token_expiry = None
                
                return True, "Logout successful"
            
            else:
                print(f"⚠️  Session close returned HTTP {response.status_code}")
                # Clear session state anyway
                self.oauth_token = None
                self.token_expiry = None
                return True, "Logout completed (with warnings)"
        
        except Exception as e:
            print(f"⚠️  Error closing session: {e}")
            # Clear session state anyway
            self.oauth_token = None
            self.token_expiry = None
            return True, "Logout completed (with errors)"
    
    def get_auth_header(self) -> Optional[str]:
        """
        Get authorization header value for API calls
        
        Returns:
            Authorization header value or None if not authenticated
        """
        if not self.oauth_token:
            return None
        
        return f"Bearer {self.oauth_token}"
    
    def get_auth_token(self) -> Optional[str]:
        """
        Get the current authentication token
        
        Returns:
            OAuth token or None if not authenticated
        """
        return self.oauth_token
    
    def interactive_login(self) -> Tuple[bool, str]:
        """
        Interactive login flow - prompts user for login method
        
        Returns:
            (success: bool, message: str)
        """
        print("\n" + "="*60)
        print("TFNR AUTHENTICATION REQUIRED")
        print("="*60)
        
        # Check for saved credentials
        if self.has_saved_credentials():
            print("\n📌 Saved credentials detected")
            print(f"   Username: {self.username or 'Unknown'}")
            print("\nLogin Options:")
            print("  1) Use saved credentials (recommended)")
            print("  2) Login with username/password")
            print("  3) Cancel")
            
            choice = input("\nSelect option (1-3): ").strip()
            
            if choice == '1':
                return self.login_with_saved_credentials()
            elif choice == '2':
                return self.login_with_username_password()
            else:
                return False, "Login cancelled"
        
        else:
            print("\nℹ️  No saved credentials found")
            print("\nLogin Options:")
            print("  1) Login with username/password")
            print("  2) Cancel")
            
            choice = input("\nSelect option (1-2): ").strip()
            
            if choice == '1':
                return self.login_with_username_password()
            else:
                return False, "Login cancelled"
    
    def get_session_info(self) -> Dict:
        """
        Get current session information
        
        Returns:
            Dictionary with session details
        """
        return {
            "authenticated": bool(self.oauth_token),
            "username": self.username,
            "token_valid": self.has_valid_token(),
            "token_expiry": self.token_expiry.isoformat() if self.token_expiry else None,
            "has_saved_credentials": self.has_saved_credentials(),
            "base_url": self.BASE_URL
        }


# Example usage
if __name__ == "__main__":
    print("TFNR Authenticator - Standalone Test")
    print("="*60)
    
    auth = TFNRAuthenticator()
    
    # Interactive login
    success, message = auth.interactive_login()
    
    if success:
        print(f"\n✅ {message}")
        print("\nSession Info:")
        info = auth.get_session_info()
        for key, value in info.items():
            print(f"  {key}: {value}")
        
        # Test auth header
        print(f"\nAuth Header: {auth.get_auth_header()}")
        
        # Ask for logout
        logout_choice = input("\nDo you want to logout? (yes/no): ").strip().lower()
        if logout_choice in ['yes', 'y']:
            auth.logout()
    else:
        print(f"\n❌ {message}")
