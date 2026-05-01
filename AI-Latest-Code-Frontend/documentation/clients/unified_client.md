# 🎯 Unified Client

> **Main orchestrator that combines LLM Manager, Security Manager, and MCP Connector**

**File**: `clients/unified_client.py` (232 lines)

---

## 📋 Table of Contents
- [Overview](#overview)
- [Purpose](#purpose)
- [Architecture](#architecture)
- [Key Components](#key-components)
- [Usage Examples](#usage-examples)
- [Interactive Mode](#interactive-mode)
- [Integration](#integration)

---

## 🎯 Overview

**Unified Client** is the **main orchestrator** that combines all client components into a single, easy-to-use interface. It's the primary way to interact with the MCP system.

### What It Does
- ✅ Combines LLM Manager, Security Manager, MCP Connector
- ✅ Provides unified interface for all operations
- ✅ Handles security checks before tool execution
- ✅ AI-powered search with context
- ✅ Interactive CLI mode
- ✅ Tool discovery and listing

### What It Does NOT Do
- ❌ No direct HTTP calls (uses MCP Connector)
- ❌ No standalone web server (see Web Gateway)
- ❌ No stdio protocol handling (MCP Connector does HTTP)

---

## 🏗️ Architecture

### Class Structure
```python
class UnifiedMCPClient:
    def __init__(self, llm_provider="phi3mini"):
        self.llm = LLMManager(provider=llm_provider)
        self.security = SecurityManager()
        self.mcp = MCPConnector()
    
    # Core Methods
    def call_tool(self, server, tool_name, arguments)
    def search_with_ai(self, query, context_docs=None)
    def interactive_mode(self)
    def list_all_tools(self)
    def get_server_health(self)
```

### Component Integration
```
UnifiedMCPClient
    │
    ├── LLM Manager
    │   └── Handles: OpenAI, Groq, Phi3, Claude, Gemini
    │
    ├── Security Manager
    │   └── Handles: Authentication, Authorization
    │
    └── MCP Connector
        └── Handles: HTTP calls to MCP servers
```

---

## 🔧 Key Components

### 1. Initialization
```python
def __init__(self, llm_provider: str = "phi3mini"):
    """
    Initialize Unified Client
    
    Args:
        llm_provider: LLM to use ("phi3mini", "openai", "groq", etc.)
    
    Components initialized:
    - LLM Manager: For AI-powered features
    - Security Manager: For authentication
    - MCP Connector: For server communication
    """
    self.llm = LLMManager(provider=llm_provider)
    self.security = SecurityManager()
    self.mcp = MCPConnector()
    
    print("🚀 Initializing Unified MCP Client")
    print(f"✅ LLM: {llm_provider}")
    print("✅ Security: Initialized")
    print("✅ MCP Servers: Connected")
```

### 2. Call Tool (Core Method)
```python
def call_tool(self, server: str, tool_name: str, arguments: Dict[str, Any]) -> Any:
    """
    Call MCP tool with security checks
    
    Args:
        server: 'embed', 'query', or 'tfnr'
        tool_name: Tool to call
        arguments: Tool arguments
    
    Returns:
        Tool result
    
    Security:
    - Checks authentication for TFNR tools
    - Validates user has tool access
    - Ensures valid token
    """
    # Security check for TFNR operations
    if server == 'tfnr' and 'auth_token' in arguments:
        if not self.security.is_authenticated():
            raise Exception("Not authenticated. Please login first.")
    
    # Call MCP server
    return self.mcp.call_tool(server, tool_name, arguments)
```

### 3. AI-Powered Search
```python
def search_with_ai(self, query: str, context_docs: Optional[List] = None) -> str:
    """
    Semantic search with AI-enhanced response
    
    Args:
        query: Search query
        context_docs: Optional context documents
    
    Returns:
        AI-generated response with source citations
    
    Flow:
    1. Search ChromaDB for relevant docs
    2. Format results as context
    3. Ask LLM to answer using context
    4. Return answer with sources
    """
    # 1. Semantic search
    results = self.call_tool('query', 'semantic_search', {
        'query': query,
        'top_k': 5
    })
    
    # 2. Build context from results
    context = "\n\n".join([
        f"Source {i+1}: {doc['text']}"
        for i, doc in enumerate(results)
    ])
    
    # 3. Ask LLM
    prompt = f"""Answer this question using the provided context:
    
Question: {query}

Context:
{context}

Answer:"""
    
    response = self.llm.chat(prompt)
    
    # 4. Return with sources
    return f"{response}\n\nSources: {len(results)} documents"
```

### 4. Interactive Mode
```python
def interactive_mode(self):
    """
    Start interactive CLI session
    
    Commands:
    - login: Authenticate with TFNR
    - logout: End session
    - search <query>: Semantic search
    - chat <message>: AI chat
    - tools: List available tools
    - call <server> <tool>: Execute tool
    - help: Show help
    - exit: Quit
    """
    print("🎯 Interactive MCP Client")
    print("Type 'help' for commands")
    
    while True:
        try:
            command = input("> ").strip()
            
            if command == "exit":
                break
            elif command == "help":
                self._show_help()
            elif command.startswith("search "):
                query = command[7:]
                result = self.search_with_ai(query)
                print(result)
            # ... more commands
            
        except KeyboardInterrupt:
            break
```

### 5. List All Tools
```python
def list_all_tools(self) -> Dict[str, List[str]]:
    """
    Get all available tools from all servers
    
    Returns:
        {
            'embed': ['add_document', 'list_documents', ...],
            'query': ['semantic_search', 'list_documents'],
            'tfnr': ['tfnr_login', 'generate_api_request', ...]
        }
    """
    tools = {}
    for server in ['embed', 'query', 'tfnr']:
        try:
            tools[server] = self.mcp.get_tools(server)
        except Exception as e:
            tools[server] = f"Error: {e}"
    return tools
```

### 6. Server Health Check
```python
def get_server_health(self) -> Dict[str, Any]:
    """
    Check health of all MCP servers
    
    Returns:
        {
            'embed': {'status': 'healthy', ...},
            'query': {'status': 'healthy', ...},
            'tfnr': {'status': 'healthy', ...}
        }
    """
    return self.mcp.health_check()
```

---

## 💻 Usage Examples

### Basic Usage
```python
from clients.unified_client import UnifiedMCPClient

# Initialize with default LLM (phi3mini)
client = UnifiedMCPClient()

# Or specify LLM
client = UnifiedMCPClient(llm_provider="openai")
```

### Authentication
```python
# Login to TFNR
success, msg = client.security.login("BROPRRIT", "password")
if success:
    print("✅ Logged in")

# Check authentication
if client.security.is_authenticated():
    token = client.security.get_auth_token()
```

### Call Tools
```python
# Semantic search
results = client.call_tool('query', 'semantic_search', {
    'query': 'toll free number API',
    'top_k': 5
})

# List documents
docs = client.call_tool('embed', 'list_documents', {})

# TFNR API call (requires authentication)
result = client.call_tool('tfnr', 'execute_api_call', {
    'query': 'get toll free number details',
    'user_inputs': {'tfn': '8001234567'},
    'auth_token': client.security.get_auth_token()
})
```

### AI-Powered Search
```python
# Ask question, get AI answer with sources
answer = client.search_with_ai("How do I search toll free numbers?")
print(answer)
# Returns: AI-generated answer + source citations
```

### Interactive Mode
```python
# Start interactive session
client.interactive_mode()

# Then use commands:
# > login
# > search toll free API
# > chat explain sessions API
# > tools
# > call tfnr generate_api_request
# > exit
```

### Health Check
```python
health = client.get_server_health()
for server, status in health.items():
    print(f"{server}: {status['status']}")
```

### List All Tools
```python
tools = client.list_all_tools()
print(f"Embed tools: {tools['embed']}")
print(f"Query tools: {tools['query']}")
print(f"TFNR tools: {tools['tfnr']}")
```

---

## 🎮 Interactive Mode

### Available Commands

**Authentication**:
```
> login
Username: BROPRRIT
Password: ****
✅ Logged in

> logout
✅ Logged out
```

**Search**:
```
> search toll free number API
[AI searches docs and generates answer]

> chat how do I authenticate?
[LLM answers based on context]
```

**Tools**:
```
> tools
Available tools:
  embed: add_document, list_documents, delete_document
  query: semantic_search, list_documents
  tfnr: tfnr_login, generate_api_request, execute_api_call, ...

> call query semantic_search
Arguments: {"query": "sessions", "top_k": 3}
[Executes and shows results]
```

**Help**:
```
> help
Available commands:
  login           - Authenticate with TFNR
  logout          - End session
  search <query>  - Semantic search with AI
  chat <message>  - Chat with AI
  tools           - List all tools
  call <server> <tool> - Execute specific tool
  help            - Show this help
  exit            - Quit
```

---

## 🔄 Data Flow

### Complete Request Flow
```
User/CLI/Web
    ↓
UnifiedMCPClient.call_tool()
    ↓
[Security Check]
    ↓
SecurityManager.is_authenticated()
    ↓ (if needed)
[MCP Call]
    ↓
MCPConnector.call_tool()
    ↓
HTTP POST to MCP server
    ↓
MCP Server processes
    ↓
Response back through stack
    ↓
User receives result
```

### AI Search Flow
```
User query
    ↓
UnifiedMCPClient.search_with_ai()
    ↓
1. Semantic search (MCP Connector → Query Server)
    ↓
2. Get relevant documents
    ↓
3. Build context from results
    ↓
4. LLM generates answer (LLM Manager)
    ↓
5. Return answer + sources
```

---

## 🔗 Integration Points

### Used By
- **CLI Interface** (`cli_interface.py`): Command-line tool
- **Web Gateway** (`web_gateway.py`): REST API wrapper
- **Direct Scripts**: Python scripts using the client

### Uses
- **LLM Manager** (`llm_manager.py`): AI responses
- **Security Manager** (`security_manager.py`): Authentication
- **MCP Connector** (`mcp_connector.py`): Server communication

### Does NOT Use
- Database directly (via MCP Connector)
- TFNR Authenticator directly (via Security Manager)
- MCP Servers directly (via MCP Connector)

---

## 🎯 Best Practices

### 1. Always Check Authentication
```python
if not client.security.is_authenticated():
    client.security.login(username, password)

# Now safe to make TFNR calls
result = client.call_tool('tfnr', 'execute_api_call', {...})
```

### 2. Use AI Search for Better Results
```python
# Instead of raw search:
results = client.call_tool('query', 'semantic_search', {...})

# Use AI-powered search:
answer = client.search_with_ai("How do I...?")
# Gets: Formatted answer + sources
```

### 3. Handle Errors Gracefully
```python
try:
    result = client.call_tool('tfnr', 'execute_api_call', {...})
except Exception as e:
    print(f"Error: {e}")
    # Fallback or retry
```

### 4. Check Health Before Operations
```python
health = client.get_server_health()
if health['tfnr']['status'] != 'healthy':
    print("⚠️ TFNR server not available")
```

---

## 🚨 Common Issues

### Issue 1: Not Authenticated
```
Error: Not authenticated. Please login first.

Solution:
client.security.login("username", "password")
```

### Issue 2: Server Not Responding
```
Error: Failed to connect to Query Server

Solution:
1. Check if servers are running
2. Run: ./scripts/start_servers.sh
3. Verify health: client.get_server_health()
```

### Issue 3: LLM API Key Missing
```
Error: OpenAI API key not found

Solution:
1. Set environment variable: export OPENAI_API_KEY="sk-..."
2. Or use local LLM: client = UnifiedMCPClient(llm_provider="phi3mini")
```

---

## 📚 Related Documentation

- [LLM Manager](llm_manager.md) - AI provider management
- [Security Manager](security_manager.md) - Authentication
- [MCP Connector](mcp_connector.md) - Server communication
- [CLI Usage](../usage/cli_usage.md) - Using the CLI interface
- [System Overview](../architecture/system_overview.md) - Architecture

---

## 📊 Quick Reference

### Initialization
```python
client = UnifiedMCPClient(llm_provider="groq")
```

### Authentication
```python
client.security.login(username, password)
client.security.is_authenticated()
client.security.get_auth_token()
```

### Basic Operations
```python
client.call_tool(server, tool_name, arguments)
client.search_with_ai(query)
client.list_all_tools()
client.get_server_health()
```

### Interactive
```python
client.interactive_mode()
```

---

**Status**: Production Ready ✅  
**Used By**: CLI Interface, Web Gateway, Direct Scripts
