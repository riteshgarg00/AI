#!/usr/bin/env python3
"""
HTTP-to-stdio MCP Bridge
Allows GitHub Copilot (stdio client) to connect to HTTP MCP servers
"""

import sys
import json
import httpx
import asyncio

class HTTPMCPBridge:
    """Bridge between stdio (GitHub Copilot) and HTTP MCP server"""
    
    def __init__(self, http_url: str):
        self.http_url = http_url
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def forward_request(self, request: dict) -> dict:
        """Forward stdio request to HTTP server"""
        try:
            response = await self.client.post(
                f"{self.http_url}/mcp",
                json=request,
                headers={"Content-Type": "application/json"}
            )
            return response.json()
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "id": request.get("id"),
                "error": {
                    "code": -32603,
                    "message": f"HTTP server error: {str(e)}"
                }
            }
    
    async def run(self):
        """Main loop: read from stdin, forward to HTTP, write to stdout"""
        while True:
            try:
                # Read line from stdin (GitHub Copilot)
                line = sys.stdin.readline()
                if not line:
                    break
                
                # Parse JSON-RPC request
                request = json.loads(line.strip())
                
                # Forward to HTTP server
                response = await self.forward_request(request)
                
                # Write response to stdout (back to GitHub Copilot)
                sys.stdout.write(json.dumps(response) + "\n")
                sys.stdout.flush()
                
            except json.JSONDecodeError:
                continue
            except Exception as e:
                sys.stderr.write(f"Bridge error: {e}\n")
                sys.stderr.flush()

async def main():
    """Entry point"""
    # Get HTTP server URL from environment or argument
    import os
    http_url = os.getenv("HTTP_MCP_URL", "http://localhost:8001")
    
    if len(sys.argv) > 1:
        http_url = sys.argv[1]
    
    bridge = HTTPMCPBridge(http_url)
    await bridge.run()

if __name__ == "__main__":
    asyncio.run(main())
