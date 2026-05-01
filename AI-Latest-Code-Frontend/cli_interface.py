#!/usr/bin/env python3
"""
CLI Interface - Standalone command-line chatbot interface
Can be removed without affecting web/API functionality

This module provides:
- Interactive chatbot
- Command-line tool execution
- TFNR authentication from terminal
- Document search and management
- Completely independent from web gateway
"""

import sys
import os
import json
import argparse
from typing import Optional

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clients.unified_client import UnifiedMCPClient


class CLIInterface:
    """
    Command-line interface for MCP Client
    
    Features:
    - Interactive chatbot mode
    - Tool execution
    - TFNR authentication
    - Document management
    - Search capabilities
    """
    
    def __init__(self, llm_provider: str = 'phi3mini', api_key: Optional[str] = None):
        """
        Initialize CLI Interface
        
        Args:
            llm_provider: LLM provider to use
            api_key: API key for LLM provider
        """
        self.client = UnifiedMCPClient(llm_provider=llm_provider, llm_api_key=api_key)
        self.running = True
    
    def show_banner(self):
        """Display welcome banner"""
        print("\n" + "="*80)
        print("🤖 MCP Client - Interactive CLI")
        print("="*80)
        print("Type 'help' for available commands")
        print("Type 'quit' or 'exit' to quit")
        print("="*80 + "\n")
    
    def show_help(self):
        """Display help message"""
        print("\n📖 Available Commands:")
        print("="*80)
        print("  chat                - Interactive chat mode (normal)")
        print("  ai_chat             - AI-powered chat with automatic tool calling")
        print("  ask <question>      - Ask a single question")
        print("  login               - Login to TFNR")
        print("  logout              - Logout from TFNR")
        print("  status              - Show authentication status")
        print("  tools               - List available MCP tools")
        print("  call_tool           - Execute a specific tool")
        print("  search <query>      - Semantic search in documents")
        print("  docs                - List embedded documents")
        print("  help                - Show this help message")
        print("  quit/exit           - Exit the CLI")
        print("="*80 + "\n")
    
    def cmd_login(self):
        """Handle login command"""
        print("\n🔐 TFNR Login")
        print("-" * 40)
        
        username = input("Username: ").strip()
        password = input("Password: ").strip()
        save = input("Save credentials? (y/n) [y]: ").strip().lower() or 'y'
        
        save_creds = save == 'y'
        
        print("\n⏳ Authenticating...")
        success, message = self.client.login(username, password, save_creds)
        
        if success:
            print(f"✅ {message}")
        else:
            print(f"❌ {message}")
    
    def cmd_logout(self):
        """Handle logout command"""
        remove = input("Remove saved credentials? (y/n) [n]: ").strip().lower() or 'n'
        remove_creds = remove == 'y'
        
        success, message = self.client.logout(remove_creds)
        
        if success:
            print(f"✅ {message}")
        else:
            print(f"❌ {message}")
    
    def cmd_status(self):
        """Handle status command"""
        info = self.client.get_session_info()
        
        print("\n📊 Session Status")
        print("-" * 40)
        for key, value in info.items():
            print(f"  {key:20} : {value}")
        print("-" * 40)
    
    def cmd_chat(self):
        """Handle interactive chat mode"""
        print("\n💬 Chat Mode (type 'back' to exit)")
        print("="*80)
        
        while True:
            try:
                user_input = input("\nYou: ").strip()
                
                if user_input.lower() in ['back', 'exit', 'quit']:
                    break
                
                if not user_input:
                    continue
                
                print("\n🤖 AI: ", end='', flush=True)
                response = self.client.chat(user_input)
                print(response)
            
            except KeyboardInterrupt:
                print("\n")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")
        
        print("\n✅ Exited chat mode")
    
    def cmd_ai_chat(self):
        """Handle AI-powered chat mode with automatic tool calling"""
        print("\n🤖 AI-Powered Chat Mode (automatic tool calling)")
        print("="*80)
        print("The AI will automatically decide which tools to use based on your questions.")
        print("TFNR tools require authentication - login first if needed.")
        print("Type 'back' to exit")
        print("="*80)
        
        while True:
            try:
                user_input = input("\nYou: ").strip()
                
                if user_input.lower() in ['back', 'exit', 'quit']:
                    break
                
                if not user_input:
                    continue
                
                print("\n🤖 AI (with tools): ")
                print("-" * 80)
                response = self.client.chat_with_tools(user_input)
                print(response)
                print("-" * 80)
            
            except KeyboardInterrupt:
                print("\n")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")
        
        print("\n✅ Exited AI-powered chat mode")
    
    def cmd_ask(self, question: str):
        """Handle single question"""
        if not question:
            print("❌ Usage: ask <your question>")
            return
        
        print(f"\n🤖 AI: ", end='', flush=True)
        response = self.client.chat(question)
        print(response)
    
    def cmd_search(self, query: str):
        """Handle AI-powered search"""
        if not query:
            print("❌ Usage: search <your query>")
            return
        
        print(f"\n🔍 Searching for: '{query}'")
        print("="*80)
        
        response = self.client.ai_search(query)
        print(response)
    
    def cmd_tools(self):
        """List available tools"""
        tools = self.client.get_tools()
        
        print("\n🛠️  Available Tools")
        print("="*80)
        
        for server, tool_list in tools.items():
            if isinstance(tool_list, dict) and 'error' in tool_list:
                print(f"\n❌ {server}: {tool_list['error']}")
                continue
            
            print(f"\n📦 {server.upper()} Server ({len(tool_list)} tools):")
            print("-" * 40)
            
            for tool in tool_list:
                name = tool.get('name', 'Unknown')
                desc = tool.get('description', 'No description')
                print(f"  • {name}")
                print(f"    {desc}")
        
        print("="*80)
    
    def cmd_call_tool(self):
        """Interactive tool calling with smart prompts"""
        print("\n⚙️  Call Tool")
        print("-" * 40)
        
        server = input("Server (embed/query/tfnr): ").strip().lower()
        tool_name = input("Tool name: ").strip()
        
        if not server or not tool_name:
            print("❌ Server and tool name required")
            return
        
        # Smart argument prompting based on tool
        arguments = self._get_tool_arguments_interactive(server, tool_name)
        
        if arguments is None:
            print("❌ Tool execution cancelled")
            return
        
        print("\n⏳ Executing...")
        result = self.client.call_tool(server, tool_name, arguments)
        
        # Display status code if available
        print("\n📊 Result:")
        print("="*80)
        
        # Show status code/success indicator
        if isinstance(result, dict):
            if 'status_code' in result:
                status_code = result['status_code']
                if 200 <= status_code < 300:
                    print(f"✅ HTTP Status: {status_code} (Success)")
                else:
                    print(f"❌ HTTP Status: {status_code} (Failed)")
                print("-" * 80)
            elif 'success' in result:
                if result['success']:
                    print("✅ Status: SUCCESS")
                else:
                    print("❌ Status: FAILED")
                print("-" * 80)
        
        # Pretty print JSON
        print(json.dumps(result, indent=2, sort_keys=False))
        print("="*80)
    
    def _get_tool_arguments_interactive(self, server: str, tool_name: str) -> Optional[dict]:
        """Get tool arguments with smart prompting based on tool type"""
        
        # Semantic search
        if tool_name == 'semantic_search':
            query = input("Enter search query: ").strip()
            if not query:
                return None
            top_k = input("Number of results (default 5): ").strip() or "5"
            return {'query': query, 'top_k': int(top_k)}
        
        # Document management
        elif tool_name in ['add_file', 'remove_file', 'reembed_file']:
            path = input("Enter file path: ").strip()
            return {'path': path} if path else None
        
        elif tool_name in ['list_documents', 'document_stats', 'clear_database']:
            return {}
        
        # TFNR API Discovery
        elif tool_name == 'tfnr_api_discover':
            query = input("What API do you want to find?\n(e.g., 'search toll free numbers', 'get user info')\n> ").strip()
            return {'query': query} if query else None
        
        # TFNR API Details
        elif tool_name == 'tfnr_api_details':
            endpoint = input("Enter API endpoint (e.g., /sec/session/info): ").strip()
            if not endpoint:
                return None
            method = input("HTTP method (default GET): ").strip() or "GET"
            return {'endpoint': endpoint, 'method': method}
        
        # Generate API Request
        elif tool_name == 'generate_api_request':
            query = input("What API operation do you want to perform?\n(e.g., 'get my session info', 'search for number 8001234567')\n> ").strip()
            if not query:
                return None
            
            has_params = input("Do you need to provide additional parameters? (yes/no) [no]: ").strip().lower()
            user_inputs = {}
            
            if has_params in ['yes', 'y']:
                print("Enter parameters as JSON (e.g., {\"tfn\": \"8001234567\"}):")
                params_str = input("> ").strip() or "{}"
                try:
                    user_inputs = json.loads(params_str)
                except json.JSONDecodeError:
                    print("⚠️  Invalid JSON. Using empty parameters.")
                    user_inputs = {}
            
            return {'query': query, 'user_inputs': user_inputs}
        
        # Execute API Call
        elif tool_name == 'execute_api_call':
            query = input("What API operation do you want to execute?\n(e.g., 'get my session info', 'list all users')\n> ").strip()
            if not query:
                return None
            
            has_params = input("Do you need to provide additional parameters? (yes/no) [no]: ").strip().lower()
            user_inputs = {}
            
            if has_params in ['yes', 'y']:
                print("Enter parameters as JSON (e.g., {\"username\": \"john\"}):")
                params_str = input("> ").strip() or "{}"
                try:
                    user_inputs = json.loads(params_str)
                except json.JSONDecodeError:
                    print("⚠️  Invalid JSON. Using empty parameters.")
                    user_inputs = {}
            
            return {'query': query, 'user_inputs': user_inputs}
        
        # Direct API Call
        elif tool_name == 'tfnr_api_call':
            endpoint = input("Enter API endpoint (e.g., /sec/session/info): ").strip()
            if not endpoint:
                return None
            method = input("HTTP method (default GET): ").strip() or "GET"
            
            args = {'endpoint': endpoint, 'method': method}
            
            has_params = input("Do you need query parameters? (yes/no) [no]: ").strip().lower()
            if has_params in ['yes', 'y']:
                print("Enter query parameters as JSON:")
                params_str = input("> ").strip() or "{}"
                try:
                    args['query_params'] = json.loads(params_str)
                except json.JSONDecodeError:
                    print("⚠️  Invalid JSON. Skipping query parameters.")
            
            has_body = input("Do you need a request body? (yes/no) [no]: ").strip().lower()
            if has_body in ['yes', 'y']:
                print("Enter request body as JSON:")
                body_str = input("> ").strip() or "{}"
                try:
                    args['body'] = json.loads(body_str)
                except json.JSONDecodeError:
                    print("⚠️  Invalid JSON. Skipping request body.")
            
            return args
        
        # Default: ask for JSON
        else:
            print("Enter arguments as JSON (or press Enter for {}): ")
            args_str = input("> ").strip() or "{}"
            try:
                return json.loads(args_str)
            except json.JSONDecodeError:
                print("❌ Invalid JSON")
                return None
    
    def cmd_embed(self, filepath: str):
        """Embed a file"""
        if not filepath:
            print("❌ Usage: embed <filepath>")
            return
        
        if not os.path.exists(filepath):
            print(f"❌ File not found: {filepath}")
            return
        
        print(f"\n📄 Embedding file: {filepath}")
        
        result = self.client.call_tool('embed', 'add_file', {'path': filepath})
        
        print("📊 Result:")
        print(json.dumps(result, indent=2))
        print(f"✅ Done")
    
    def cmd_list_docs(self):
        """List embedded documents"""
        print("\n📚 Embedded Documents")
        print("="*80)
        
        result = self.client.call_tool('embed', 'list_documents', {})
        
        print(json.dumps(result, indent=2))
    
    def cmd_health(self):
        """Check system health"""
        print("\n🏥 System Health Check")
        print("="*80)
        
        health = self.client.health_check()
        
        print(json.dumps(health, indent=2))
        print("="*80)
    
    def cmd_info(self):
        """Show detailed info"""
        print("\n📊 System Information")
        print("="*80)
        
        status = self.client.get_status()
        
        print(json.dumps(status, indent=2))
        print("="*80)
    
    def cmd_clear(self):
        """Clear screen"""
        os.system('clear' if os.name != 'nt' else 'cls')
    
    def cmd_newchat(self):
        """Start a new chat (clear conversation context)"""
        print("\n🔄 Starting new chat...")
        print("="*80)
        
        # Clear conversation history using unified client
        result = self.client.clear_conversation_context()
        
        print(f"✅ {result['message']}")
        print("💬 You can now start a fresh conversation.")
        print("="*80)

    
    def process_command(self, command_line: str):
        """Process a command"""
        if not command_line:
            return
        
        parts = command_line.split(maxsplit=1)
        cmd = parts[0].lower()
        arg = parts[1] if len(parts) > 1 else ""
        
        # Command routing
        commands = {
            'help': self.show_help,
            'login': self.cmd_login,
            'logout': self.cmd_logout,
            'status': self.cmd_status,
            'chat': self.cmd_chat,
            'ai_chat': self.cmd_ai_chat,
            'ask': lambda: self.cmd_ask(arg),
            'search': lambda: self.cmd_search(arg),
            'newchat': self.cmd_newchat,
            'tools': self.cmd_tools,
            'call': self.cmd_call_tool,
            'embed': lambda: self.cmd_embed(arg),
            'list-docs': self.cmd_list_docs,
            'docs': self.cmd_list_docs,
            'health': self.cmd_health,
            'info': self.cmd_info,
            'clear': self.cmd_clear,
            'quit': lambda: setattr(self, 'running', False),
            'exit': lambda: setattr(self, 'running', False),
        }
        
        handler = commands.get(cmd)
        
        if handler:
            try:
                handler()
            except Exception as e:
                print(f"\n❌ Error: {e}")
                import traceback
                traceback.print_exc()
        else:
            print(f"❌ Unknown command: {cmd}")
            print("Type 'help' for available commands")
    
    def run(self):
        """Run the interactive CLI"""
        self.show_banner()
        
        while self.running:
            try:
                command = input("mcp> ").strip()
                self.process_command(command)
            
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except EOFError:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Unexpected error: {e}")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="MCP Client - Interactive CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                           # Start with default LLM (phi3mini)
  %(prog)s --llm openai              # Use OpenAI
  %(prog)s --llm groq --api-key KEY  # Use Groq with API key
  %(prog)s --command "search TFNR"   # Execute single command and exit
        """
    )
    
    parser.add_argument(
        '--llm',
        default='phi3mini',
        choices=['phi3mini', 'openai', 'groq', 'claude', 'gemini'],
        help='LLM provider to use (default: phi3mini)'
    )
    
    parser.add_argument(
        '--api-key',
        help='API key for LLM provider'
    )
    
    parser.add_argument(
        '--command', '-c',
        help='Execute a single command and exit'
    )
    
    args = parser.parse_args()
    
    # Create CLI interface
    cli = CLIInterface(llm_provider=args.llm, api_key=args.api_key)
    
    # Execute single command or start interactive mode
    if args.command:
        cli.process_command(args.command)
    else:
        cli.run()


if __name__ == "__main__":
    main()
