#!/usr/bin/env python3
"""
Security Manager - Handles authentication and authorization
Wraps tfnr_authenticator and provides security features
"""

from typing import Optional, Dict, Any, Tuple
from core.tfnr_authenticator import TFNRAuthenticator


class SecurityManager:
    """Manages authentication, authorization, and security policies"""
    
    def __init__(self):
        """Initialize Security Manager"""
        self.tfnr_auth = TFNRAuthenticator()
        self.current_user = None
        self.user_permissions = {}
        self.rate_limits = {}
    
    # ========================================================================
    # AUTHENTICATION
    # ========================================================================
    
    def login(self, username: str, password: str, save_credentials: bool = True) -> Tuple[bool, str]:
        """
        Authenticate user with TFNR
        
        Args:
            username: TFNR username
            password: TFNR password
            save_credentials: Whether to save credentials
            
        Returns:
            (success, message)
        """
        success, message = self.tfnr_auth.login_with_username_password(
            username, password, save_credentials=save_credentials
        )
        
        if success:
            self.current_user = username
            self._load_user_permissions(username)
        
        return success, message
    
    def logout(self, remove_credentials: bool = False) -> Tuple[bool, str]:
        """
        Logout from TFNR
        
        Args:
            remove_credentials: Whether to remove saved credentials
            
        Returns:
            (success, message)
        """
        success, message = self.tfnr_auth.logout(remove_credentials=remove_credentials)
        
        if success:
            self.current_user = None
            self.user_permissions = {}
        
        return success, message
    
    def is_authenticated(self) -> bool:
        """Check if user is authenticated"""
        return self.tfnr_auth.has_valid_token()
    
    def get_auth_token(self) -> Optional[str]:
        """Get current authentication token"""
        return self.tfnr_auth.get_auth_token()
    
    def get_session_info(self) -> Dict[str, Any]:
        """Get session information"""
        return self.tfnr_auth.get_session_info()
    
    # ========================================================================
    # AUTHORIZATION
    # ========================================================================
    
    def _load_user_permissions(self, username: str):
        """Load user permissions (placeholder for future implementation)"""
        # Default: all users can access all tools
        self.user_permissions = {
            'can_embed': True,
            'can_query': True,
            'can_tfnr_read': True,
            'can_tfnr_write': False,  # Restrict write operations
            'tools_allowed': ['*'],  # All tools allowed
            'tools_denied': []
        }
    
    def can_access_tool(self, tool_name: str) -> bool:
        """
        Check if current user can access a specific tool
        
        Args:
            tool_name: Name of the tool
            
        Returns:
            True if allowed, False otherwise
        """
        if not self.is_authenticated():
            return False
        
        # Check denied list
        if tool_name in self.user_permissions.get('tools_denied', []):
            return False
        
        # Check allowed list
        allowed = self.user_permissions.get('tools_allowed', [])
        if '*' in allowed or tool_name in allowed:
            return True
        
        return False
    
    def can_access_server(self, server_name: str) -> bool:
        """
        Check if current user can access a specific server
        
        Args:
            server_name: Name of the server (embed, query, tfnr)
            
        Returns:
            True if allowed, False otherwise
        """
        # ALL MCP servers require authentication
        # No tool access without login
        if not self.is_authenticated():
            return False
        
        permission_map = {
            'embed': 'can_embed',
            'query': 'can_query',
            'tfnr': 'can_tfnr_read'
        }
        
        permission = permission_map.get(server_name, 'can_query')
        return self.user_permissions.get(permission, False)
    
    # ========================================================================
    # RATE LIMITING (Placeholder for future)
    # ========================================================================
    
    def check_rate_limit(self, action: str) -> bool:
        """
        Check if action is within rate limits
        
        Args:
            action: Action name
            
        Returns:
            True if allowed, False if rate limited
        """
        # Placeholder - always allow for now
        return True
    
    def record_action(self, action: str, details: Optional[Dict] = None):
        """
        Record user action for audit/rate limiting
        
        Args:
            action: Action name
            details: Optional action details
        """
        # Placeholder for audit logging
        pass
    
    # ========================================================================
    # VALIDATION
    # ========================================================================
    
    def validate_tool_arguments(self, tool_name: str, arguments: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """
        Validate tool arguments
        
        Args:
            tool_name: Name of the tool
            arguments: Tool arguments
            
        Returns:
            (is_valid, error_message)
        """
        # Basic validation - can be extended
        if not isinstance(arguments, dict):
            return False, "Arguments must be a dictionary"
        
        # Tool-specific validation
        if tool_name == 'execute_api_call':
            required = ['query', 'user_inputs', 'auth_token']
            for field in required:
                if field not in arguments:
                    return False, f"Missing required field: {field}"
        
        return True, None
    
    def get_info(self) -> Dict[str, Any]:
        """Get security manager information"""
        return {
            'authenticated': self.is_authenticated(),
            'current_user': self.current_user,
            'has_token': bool(self.get_auth_token()),
            'session_info': self.get_session_info()
        }
