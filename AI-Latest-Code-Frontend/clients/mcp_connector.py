#!/usr/bin/env python3
"""
MCP Connector - Handles communication with MCP HTTP servers
"""

import requests
from typing import Dict, Any, Optional, List


class MCPConnector:
    """Manages connections to MCP HTTP servers"""
    
    def __init__(self, 
                 embed_url: str = "http://localhost:8001/mcp",
                 query_url: str = "http://localhost:8002/mcp", 
                 tfnr_url: str = "http://localhost:8003/mcp"):
        """
        Initialize MCP Connector
        
        Args:
            embed_url: URL of embed server
            query_url: URL of query server
            tfnr_url: URL of TFNR server
        """
        self.servers = {
            'embed': {'url': embed_url, 'name': 'Embed Server'},
            'query': {'url': query_url, 'name': 'Query Server'},
            'tfnr': {'url': tfnr_url, 'name': 'TFNR Server'}
        }
        self.request_id = 0
    
    def call_tool(self, server: str, tool_name: str, arguments: Dict[str, Any]) -> Any:
        """
        Call a tool on an MCP server
        
        Args:
            server: Server name (embed, query, tfnr)
            tool_name: Tool name
            arguments: Tool arguments
            
        Returns:
            Tool result
        """
        if server not in self.servers:
            raise ValueError(f"Unknown server: {server}")
        
        server_info = self.servers[server]
        url = server_info['url']
        
        # Build MCP request
        self.request_id += 1
        mcp_request = {
            "jsonrpc": "2.0",
            "id": self.request_id,
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments
            }
        }
        
        try:
            response = requests.post(url, json=mcp_request, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            
            if "error" in result and result["error"]:
                error_msg = result["error"].get("message", "Unknown error")
                raise Exception(f"{server_info['name']} error: {error_msg}")
            
            # Extract result from MCP response
            if "result" not in result or result["result"] is None:
                return "No result"
            
            result_data = result["result"]
            
            # Handle different result formats
            if isinstance(result_data, dict):
                # MCP protocol: result.content[0].text
                if "content" in result_data and result_data["content"]:
                    content = result_data["content"]
                    if isinstance(content, list) and len(content) > 0:
                        first_item = content[0]
                        if isinstance(first_item, dict) and "text" in first_item:
                            return first_item["text"]
                # Direct result
                return result_data
            
            # Simple string or other type
            return result_data
        
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to connect to {server_info['name']}: {e}")
        except Exception as e:
            if "error" in str(e) and server_info['name'] in str(e):
                raise
            raise Exception(f"{server_info['name']} error: {str(e)}")
    
    def get_tools(self, server: str) -> List[Dict[str, Any]]:
        """
        Get available tools from a server
        
        Args:
            server: Server name
            
        Returns:
            List of tool definitions
        """
        if server not in self.servers:
            raise ValueError(f"Unknown server: {server}")
        
        server_info = self.servers[server]
        url = server_info['url']
        
        self.request_id += 1
        mcp_request = {
            "jsonrpc": "2.0",
            "id": self.request_id,
            "method": "tools/list"
        }
        
        try:
            response = requests.post(url, json=mcp_request, timeout=10)
            response.raise_for_status()
            
            result = response.json()
            return result.get("result", {}).get("tools", [])
        
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to get tools from {server_info['name']}: {e}")
    
    def health_check(self, server: Optional[str] = None) -> Dict[str, Any]:
        """
        Check health of MCP servers
        
        Args:
            server: Specific server to check, or None for all
            
        Returns:
            Health status dictionary
        """
        servers_to_check = [server] if server else list(self.servers.keys())
        health_status = {}
        
        for srv in servers_to_check:
            if srv not in self.servers:
                continue
            
            server_info = self.servers[srv]
            # Health endpoint is at root, not /mcp/health
            base_url = server_info['url'].replace('/mcp', '')
            url = f"{base_url}/health"
            
            try:
                response = requests.get(url, timeout=5)
                response.raise_for_status()
                health_status[srv] = {
                    'status': 'healthy',
                    'details': response.json()
                }
            except Exception as e:
                health_status[srv] = {
                    'status': 'unhealthy',
                    'error': str(e)
                }
        
        return health_status
    
    def get_all_tools(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get all available tools from all servers
        
        Returns:
            Dictionary mapping server names to tool lists
        """
        all_tools = {}
        
        for server in self.servers.keys():
            try:
                all_tools[server] = self.get_tools(server)
            except Exception as e:
                all_tools[server] = {'error': str(e)}
        
        return all_tools
