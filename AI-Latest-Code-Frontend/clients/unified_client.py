#!/usr/bin/env python3
"""
Unified MCP Client - Main Orchestrator
Combines LLM, Security, and MCP connectivity
"""

import sys
import os

# Add parent directory to path for imports when running as script
if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import Dict, Any, Optional, List, Tuple
import json

from clients.llm_manager import LLMManager
from clients.security_manager import SecurityManager
from clients.mcp_connector import MCPConnector
from clients.ai_agent import AIAgent


class UnifiedMCPClient:
    """
    Unified MCP Client - orchestrates all components
    
    Architecture:
        - LLM Manager: Handles AI provider selection & chat
        - Security Manager: Handles auth & authorization
        - MCP Connector: Handles MCP server communication
    """
    
    def __init__(self, llm_provider: str = 'phi3mini', llm_api_key: Optional[str] = None):
        """
        Initialize Unified MCP Client
        
        Args:
            llm_provider: LLM provider to use
            llm_api_key: API key for LLM provider
        """
        print("\n" + "="*80)
        print("🚀 Initializing Unified MCP Client")
        print("="*80)
        
        # Initialize components
        self.llm = LLMManager(provider=llm_provider, api_key=llm_api_key)
        self.security = SecurityManager()
        self.mcp = MCPConnector()
        
        # Conversation context management
        self.conversation_history = []  # Store last 10 messages
        self.MAX_HISTORY = 10
        
        # AI Agent (optional - for AI-powered mode)
        self.ai_agent = None
        self._ai_agent_provider = llm_provider
        self._ai_agent_api_key = llm_api_key
        
        print(f"✅ LLM: {self.llm.provider} ({self.llm.model})")
        print(f"✅ Security: Initialized")
        print(f"✅ MCP Servers: Connected")
        print(f"✅ AI Agent: Available (use enable_ai_agent() to activate)")
        print("="*80)
    
    # ========================================================================
    # AUTHENTICATION
    # ========================================================================
    
    def login(self, username: str, password: str, save_credentials: bool = True) -> Tuple[bool, str]:
        """Login to TFNR"""
        return self.security.login(username, password, save_credentials)
    
    def logout(self, remove_credentials: bool = False) -> Tuple[bool, str]:
        """Logout from TFNR"""
        return self.security.logout(remove_credentials)
    
    def is_authenticated(self) -> bool:
        """Check if authenticated"""
        return self.security.is_authenticated()
    
    def get_session_info(self) -> Dict[str, Any]:
        """Get session information"""
        return self.security.get_session_info()
    
    # ========================================================================
    # TOOL EXECUTION
    # ========================================================================
    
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
        # Security checks
        if not self.security.can_access_server(server):
            return {'error': f'Access denied to server: {server}'}
        
        if not self.security.can_access_tool(tool_name):
            return {'error': f'Access denied to tool: {tool_name}'}
        
        # Validate arguments
        is_valid, error_msg = self.security.validate_tool_arguments(tool_name, arguments)
        if not is_valid:
            return {'error': f'Invalid arguments: {error_msg}'}
        
        # Rate limiting check
        if not self.security.check_rate_limit(f"{server}.{tool_name}"):
            return {'error': 'Rate limit exceeded'}
        
        # Record action for audit
        self.security.record_action(f"call_tool.{server}.{tool_name}", arguments)
        
        # Execute tool
        try:
            result = self.mcp.call_tool(server, tool_name, arguments)
            return result
        except Exception as e:
            return {'error': str(e)}
    
    def call_tool_smart(self, server: str, tool_name: str, user_input: Any = None) -> Any:
        """
        Smart tool calling that handles both simple queries and JSON arguments
        
        For TFNR API tools:
        - If user_input is a string: treats it as a natural language query
        - If user_input is a dict: uses it as direct arguments
        - Auto-injects auth_token for TFNR tools
        
        Args:
            server: Server name (embed, query, tfnr)
            tool_name: Tool name
            user_input: String query, dict arguments, or None
            
        Returns:
            Tool result
        """
        # Build arguments based on tool and input type
        arguments = self._build_smart_arguments(server, tool_name, user_input)
        
        # Call the tool
        return self.call_tool(server, tool_name, arguments)
    
    def _build_smart_arguments(self, server: str, tool_name: str, user_input: Any) -> Dict[str, Any]:
        """
        Build arguments intelligently based on tool and user input
        
        Args:
            server: Server name
            tool_name: Tool name
            user_input: User's input (string, dict, or None)
            
        Returns:
            Dictionary of arguments ready for the tool
        """
        # If user_input is already a dict, use it
        if isinstance(user_input, dict):
            args = user_input.copy()
        elif user_input is None:
            args = {}
        else:
            args = {}
        
        # Handle TFNR server tools specially
        if server == 'tfnr':
            # Auto-inject auth token
            if 'auth_token' not in args:
                token = self.security.get_auth_token()
                if token:
                    args['auth_token'] = token
            
            # Handle natural language query for TFNR API tools
            if tool_name in ['tfnr_api_discover', 'generate_api_request', 'execute_api_call']:
                if isinstance(user_input, str):
                    # User provided a query string
                    args['query'] = user_input
                    # Add empty user_inputs if needed
                    if tool_name in ['generate_api_request', 'execute_api_call']:
                        if 'user_inputs' not in args:
                            args['user_inputs'] = {}
                elif 'query' not in args and isinstance(user_input, dict):
                    # User provided dict but no query - may be direct call
                    pass
        
        # Handle query server tools
        if server == 'query':
            if tool_name == 'semantic_search' and isinstance(user_input, str):
                args['query'] = user_input
                if 'top_k' not in args:
                    args['top_k'] = 5
        
        # Handle embed server tools
        if server == 'embed':
            if tool_name in ['add_file', 'remove_file', 'reembed_file'] and isinstance(user_input, str):
                args['path'] = user_input
        
        return args
    
    def get_tools(self, server: Optional[str] = None) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get available tools
        
        Args:
            server: Specific server or None for all
            
        Returns:
            Dictionary of tools
        """
        if server:
            if not self.security.can_access_server(server):
                return {server: {'error': 'Access denied'}}
            return {server: self.mcp.get_tools(server)}
        else:
            return self.mcp.get_all_tools()
    
    def get_documents(self) -> List[Dict[str, Any]]:
        """
        Get list of embedded documents from embed server
        
        Returns:
            List of document metadata
        """
        try:
            result = self.call_tool('embed', 'list_documents', {})
            
            # Parse the result
            if isinstance(result, dict):
                if 'documents' in result:
                    return result['documents']
                elif 'error' in result:
                    return []
            elif isinstance(result, list):
                return result
            
            return []
        except Exception as e:
            print(f"Error getting documents: {e}")
            return []
    
    # ========================================================================
    # AI FEATURES
    # ========================================================================
    
    def chat(self, message: str, context: Optional[str] = None) -> str:
        """
        Chat with AI using conversation history
        
        Args:
            message: User message
            context: Optional additional context (deprecated - use conversation history)
            
        Returns:
            AI response
        """
        # Add user message to history
        self.conversation_history.append({"role": "user", "content": message})
        
        # Keep only last MAX_HISTORY messages
        if len(self.conversation_history) > self.MAX_HISTORY:
            self.conversation_history = self.conversation_history[-self.MAX_HISTORY:]
        
        # Build context from conversation history
        history_context = "\n".join([
            f"{msg['role'].upper()}: {msg['content']}" 
            for msg in self.conversation_history[:-1]  # Exclude current message
        ]) if len(self.conversation_history) > 1 else None
        
        # Combine with any additional context
        full_context = context
        if history_context:
            full_context = f"{history_context}\n\n{context}" if context else history_context
        
        # Get AI response
        response = self.llm.chat(message, full_context)
        
        # Add assistant response to history
        self.conversation_history.append({"role": "assistant", "content": response})
        
        # Keep only last MAX_HISTORY messages
        if len(self.conversation_history) > self.MAX_HISTORY:
            self.conversation_history = self.conversation_history[-self.MAX_HISTORY:]
        
        return response
    
    def clear_conversation_context(self) -> Dict[str, Any]:
        """
        Clear conversation history and start fresh
        
        Returns:
            Status message
        """
        messages_count = len(self.conversation_history)
        self.conversation_history = []
        
        return {
            'success': True,
            'message': f'Conversation cleared. Removed {messages_count} messages.',
            'previous_count': messages_count
        }
    
    def get_conversation_context(self) -> List[Dict[str, str]]:
        """
        Get current conversation history
        
        Returns:
            List of conversation messages
        """
        return self.conversation_history.copy()
    
    def ai_search(self, query: str, top_k: int = 3) -> str:
        """
        AI-powered semantic search with explanation
        
        Args:
            query: Search query
            top_k: Number of results
            
        Returns:
            AI-generated response with search results
        """
        # Get search results
        results = self.call_tool('query', 'semantic_search', {
            'query': query,
            'top_k': top_k
        })
        
        # Generate AI explanation
        context = f"Search Results:\n{json.dumps(results, indent=2)}"
        response = self.llm.chat(
            f"Explain these search results for the query: '{query}'",
            context
        )
        
        return response
    
    # ========================================================================
    # HEALTH & STATUS
    # ========================================================================
    
    def health_check(self) -> Dict[str, Any]:
        """Check health of all components"""
        return {
            'llm': self.llm.get_info(),
            'security': self.security.get_info(),
            'mcp_servers': self.mcp.health_check()
        }
    
    def get_status(self) -> Dict[str, Any]:
        """Get detailed status"""
        return {
            'authenticated': self.is_authenticated(),
            'session': self.get_session_info(),
            'llm_provider': self.llm.provider,
            'llm_model': self.llm.model,
            'available_tools': self.get_tools()
        }
    
    # ========================================================================
    # AI AGENT MODE (AI-Powered Tool Calling)
    # ========================================================================
    
    def enable_ai_agent(self, provider: Optional[str] = None, api_key: Optional[str] = None):
        """
        Enable AI Agent mode for automatic tool calling
        
        Supported providers: openai, groq, claude, copilot
        NOT supported: phi3mini, gemini (no function calling)
        
        Args:
            provider: LLM provider for AI agent (default: use client's provider)
            api_key: API key (default: use client's API key)
        
        Returns:
            success: bool, message: str
        """
        try:
            provider = provider or self._ai_agent_provider
            api_key = api_key or self._ai_agent_api_key
            
            # Check if provider supports function calling
            if provider not in AIAgent.FUNCTION_CALLING_SUPPORTED:
                return False, f"Provider '{provider}' does not support function calling. Supported: {', '.join(AIAgent.FUNCTION_CALLING_SUPPORTED)}"
            
            self.ai_agent = AIAgent(self, provider, api_key)
            return True, f"AI Agent enabled with {provider}"
        
        except Exception as e:
            return False, f"Failed to enable AI Agent: {str(e)}"
    
    def disable_ai_agent(self):
        """Disable AI Agent mode"""
        self.ai_agent = None
        return True, "AI Agent disabled"
    
    def is_ai_agent_enabled(self) -> bool:
        """Check if AI Agent is enabled"""
        return self.ai_agent is not None
    
    def chat_with_ai_agent(self, message: str) -> str:
        """
        Chat with AI Agent (AI automatically calls tools)
        
        Args:
            message: User message
        
        Returns:
            AI response with tool execution results
        """
        if not self.ai_agent:
            return "AI Agent not enabled. Call enable_ai_agent() first."
        
        return self.ai_agent.chat(message)
    
    def chat_with_tools(self, message: str) -> str:
        """
        AI-powered chat that works with ANY LLM (including phi3mini)
        Uses prompt engineering to let AI decide which tools to call
        
        Args:
            message: User message
        
        Returns:
            AI response with tool execution results
        """
        import json
        import re
        
        # Get available tools (returns dict like {'embed': [...], 'query': [...], 'tfnr': [...]})
        tools_dict = self.get_tools()
        
        # Flatten tools into a single list with server info
        tools_list = []
        for server, tool_list in tools_dict.items():
            if isinstance(tool_list, list):
                for tool in tool_list:
                    tools_list.append({
                        'server': server,
                        'name': tool.get('name', ''),
                        'description': tool.get('description', ''),
                        'parameters': tool.get('inputSchema', {}).get('properties', {})
                    })
        
        # Create tools description
        tools_desc = "\n".join([
            f"- {t['server']}.{t['name']}: {t['description']}" 
            for t in tools_list
        ])
        
        # Create prompt that teaches AI how to use tools
        system_prompt = f"""You are an AI assistant with access to MCP tools. 

Available tools:
{tools_desc}

When the user asks for something that requires a tool, respond with a JSON block like this:
{{
    "tool_needed": true,
    "server": "embed|query|tfnr",
    "tool": "tool_name",
    "arguments": {{"param": "value"}},
    "reasoning": "why you need this tool"
}}

If no tool is needed, just respond normally with:
{{
    "tool_needed": false,
    "response": "your answer here"
}}

Important rules:
1. ONLY use TFNR tools (tfnr_api_discover, generate_api_request, execute_api_call, get_session_info, direct_api_call) if user is authenticated
2. For questions about searching, finding, or discovering TFNR APIs, use: tfnr_api_discover
3. For executing TFNR API calls, use: execute_api_call or generate_api_request
4. For semantic search in documents, use: semantic_search
5. Always provide the JSON response"""

        # Combine with user message
        full_prompt = f"{system_prompt}\n\nUser: {message}\n\nAssistant:"
        
        # Get AI response
        ai_response = self.llm.chat(full_prompt)
        
        # Try to parse JSON from response
        try:
            # Extract JSON from response (it might be in code blocks)
            json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', ai_response, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                # Try to find JSON directly
                json_match = re.search(r'\{.*"tool_needed".*\}', ai_response, re.DOTALL)
                if json_match:
                    json_str = json_match.group(0)
                else:
                    # No JSON found, return as-is
                    return ai_response
            
            decision = json.loads(json_str)
            
            if not decision.get('tool_needed', False):
                return decision.get('response', ai_response)
            
            # Tool is needed - check if it requires authentication
            server = decision.get('server', '')
            tool_name = decision.get('tool', '')
            arguments = decision.get('arguments', {})
            reasoning = decision.get('reasoning', '')
            
            # Check if TFNR tool requires authentication
            if server == 'tfnr' and not self.is_authenticated():
                return f"⚠️ Authentication required to use TFNR tools. Please login first.\n\nThe AI wanted to use: {tool_name}\nReasoning: {reasoning}"
            
            # Execute the tool
            print(f"\n🔧 AI is calling tool: {server}.{tool_name}")
            print(f"💭 Reasoning: {reasoning}")
            print(f"📝 Arguments: {json.dumps(arguments, indent=2)}")
            
            result = self.call_tool(server, tool_name, arguments)
            
            # Format the response
            final_response = f"""✅ Tool executed successfully!

Tool: {server}.{tool_name}
Reasoning: {reasoning}

Result:
{json.dumps(result, indent=2)}"""
            
            return final_response
            
        except json.JSONDecodeError as e:
            # Failed to parse JSON, return AI response as-is
            print(f"⚠️ Could not parse AI decision as JSON: {e}")
            return ai_response
        except Exception as e:
            return f"❌ Error executing tool: {str(e)}\n\nAI Response:\n{ai_response}"


# ============================================================================
# CLI INTERFACE (For command-line usage)
# ============================================================================

def interactive_cli():
    """Interactive CLI mode with numbered menu and AI Agent support"""
    import argparse
    import getpass
    
    parser = argparse.ArgumentParser(description="Unified MCP Client")
    parser.add_argument('--llm', default='phi3mini', help='LLM provider')
    parser.add_argument('--api-key', help='API key for LLM')
    args = parser.parse_args()
    
    # Initialize client
    client = UnifiedMCPClient(llm_provider=args.llm, llm_api_key=args.api_key)
    
    print("\n" + "="*80)
    print("🚀 MCP UNIFIED CLIENT - Interactive CLI")
    print("="*80)
    print("\n📋 MENU:")
    print("  1. Login to TFNR")
    print("  2. Logout from TFNR")
    print("  3. Check Status")
    print("  4. List Tools")
    print("  5. List Documents")
    print("  6. Semantic Search")
    print("  7. Chat (Normal Mode)")
    print("  8. Enable AI Agent Mode")
    print("  9. Chat with AI Agent (Auto Tool Calling)")
    print("  10. Disable AI Agent Mode")
    print("  11. Execute Tool")
    print("  0. Quit")
    print("="*80)
    
    while True:
        try:
            choice = input("\n📌 Enter choice (0-11): ").strip()
            
            if choice == '0' or choice.lower() == 'quit':
                print("\n👋 Goodbye!")
                break
            
            elif choice == '1':
                print("\n🔐 TFNR Login")
                username = input("Username: ")
                password = getpass.getpass("Password: ")
                success, msg = client.login(username, password)
                print(f"{'✅' if success else '❌'} {msg}")
            
            elif choice == '2':
                print("\n🚪 TFNR Logout")
                success, msg = client.logout()
                print(f"{'✅' if success else '❌'} {msg}")
            
            elif choice == '3':
                print("\n📊 System Status")
                status = client.get_status()
                print(json.dumps(status, indent=2))
            
            elif choice == '4':
                print("\n🛠️  Available Tools")
                tools = client.get_tools()
                total = 0
                for server, tool_list in tools.items():
                    if isinstance(tool_list, dict) and 'error' in tool_list:
                        print(f"  ❌ {server}: {tool_list['error']}")
                    elif isinstance(tool_list, list):
                        print(f"  ✅ {server}: {len(tool_list)} tools")
                        for tool in tool_list:
                            if isinstance(tool, dict):
                                print(f"     - {tool.get('name', 'unknown')}: {tool.get('description', '')[:60]}")
                            else:
                                print(f"     - {tool}")
                        total += len(tool_list)
                print(f"\n  📊 Total: {total} tools")
            
            elif choice == '5':
                print("\n📄 Documents")
                docs = client.get_documents()
                if docs:
                    for i, doc in enumerate(docs, 1):
                        print(f"  {i}. {doc}")
                else:
                    print("  No documents found")
            
            elif choice == '6':
                print("\n🔍 Semantic Search")
                query = input("Search query: ")
                top_k = input("Number of results (default 5): ").strip()
                top_k = int(top_k) if top_k else 5
                
                result = client.call_tool('query', 'semantic_search', {
                    'query': query,
                    'top_k': top_k
                })
                print("\n📋 Results:")
                print(json.dumps(result, indent=2))
            
            elif choice == '7':
                print("\n💬 Normal Chat (No Tool Calling)")
                message = input("Message: ")
                response = client.chat(message)
                print(f"\n🤖 Response:\n{response}")
            
            elif choice == '8':
                print("\n🧠 Enable AI Agent Mode")
                print("\n  Supported LLMs:")
                print("  1. OpenAI (gpt-4, gpt-3.5-turbo)")
                print("  2. Groq (llama3-70b, mixtral-8x7b)")
                print("  3. Claude (claude-3-opus, claude-3-sonnet)")
                print("  4. Copilot (gpt-4)")
                
                llm_choice = input("\n  Choose LLM (1-4): ").strip()
                provider_map = {'1': 'openai', '2': 'groq', '3': 'claude', '4': 'copilot'}
                provider = provider_map.get(llm_choice, 'openai')
                
                success, msg = client.enable_ai_agent(provider=provider)
                print(f"  {'✅' if success else '❌'} {msg}")
            
            elif choice == '9':
                print("\n🤖 AI Agent Chat (Automatic Tool Calling)")
                if not client.is_ai_agent_enabled():
                    print("  ⚠️  AI Agent not enabled. Enable it first (option 8)")
                    continue
                
                message = input("Message: ")
                print("\n🧠 AI Agent working...")
                response = client.chat_with_ai_agent(message)
                print(f"\n🤖 Response:\n{response}")
            
            elif choice == '10':
                print("\n❌ Disable AI Agent Mode")
                success, msg = client.disable_ai_agent()
                print(f"  {'✅' if success else '❌'} {msg}")
            
            elif choice == '11':
                print("\n⚙️  Execute Tool")
                print("\n  Available Servers:")
                print("  1. embed")
                print("  2. query")
                print("  3. tfnr")
                
                server_choice = input("\n  Choose server (1-3): ").strip()
                server_map = {'1': 'embed', '2': 'query', '3': 'tfnr'}
                server = server_map.get(server_choice, 'query')
                
                # Show tools for selected server
                tools_dict = client.get_tools(server)
                tools_list = tools_dict.get(server, [])
                
                if isinstance(tools_list, dict) and 'error' in tools_list:
                    print(f"  ❌ {tools_list['error']}")
                    continue
                
                print(f"\n  Tools in {server}:")
                for i, tool in enumerate(tools_list, 1):
                    name = tool.get('name', tool) if isinstance(tool, dict) else tool
                    print(f"  {i}. {name}")
                
                tool_idx = input("\n  Choose tool number: ").strip()
                if not tool_idx.isdigit() or int(tool_idx) < 1 or int(tool_idx) > len(tools_list):
                    print("  ❌ Invalid tool number")
                    continue
                
                selected_tool = tools_list[int(tool_idx) - 1]
                tool_name = selected_tool.get('name', selected_tool) if isinstance(selected_tool, dict) else selected_tool
                
                print(f"\n  Executing: {tool_name}")
                args_str = input("  Arguments (JSON format, or empty for {}): ").strip()
                
                try:
                    args = json.loads(args_str) if args_str else {}
                    result = client.call_tool(server, tool_name, args)
                    print("\n  📋 Result:")
                    print(json.dumps(result, indent=2))
                except json.JSONDecodeError:
                    print("  ❌ Invalid JSON format")
                except Exception as e:
                    print(f"  ❌ Error: {e}")
            
            else:
                print("❌ Invalid choice. Please enter 0-11")
        
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


if __name__ == "__main__":
    interactive_cli()
