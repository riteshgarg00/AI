# 📚 MASTER DOCUMENTATION GUIDE

> **Complete consolidated reference for the entire TFNR MCP System**

**Last Updated**: May 1, 2026  
**Version**: 2.0  
**Status**: Production Ready

---

## 📖 Quick Navigation

- [System Overview](#system-overview)
- [All Clients](#all-clients-documentation)
- [All Servers](#all-servers-documentation)
- [Core Utilities](#core-utilities-documentation)
- [Configuration](#configuration-files)
- [Usage Guides](#usage-guides)
- [Testing](#testing-documentation)

---

## 🏗️ SYSTEM OVERVIEW

### Architecture Layers
1. **Presentation**: CLI, Web UI, Copilot
2. **Application**: Unified Client, LLM Manager, Security Manager
3. **Service**: MCP Servers (Embed, Query, TFNR)
4. **Core**: DB Client, TFNR Authenticator
5. **Data**: ChromaDB, TFNR Registry API

### Technology Stack
- **Python 3.10+**: Primary language
- **FastMCP**: MCP protocol implementation
- **ChromaDB**: Vector database
- **SentenceTransformers**: Embeddings (all-MiniLM-L6-v2)
- **Flask**: Web server (optional)
- **OAuth2**: TFNR authentication

---

## 📁 ALL CLIENTS DOCUMENTATION

### 1. LLM Manager (`clients/llm_manager.py`)

**Purpose**: Multi-provider LLM management

**Providers**:
- OpenAI (GPT-4): Best quality, highest cost
- Groq (Llama3): Fast, free tier
- Phi3Mini (Local): Privacy, free
- Claude: Long context
- Gemini: Google integration

**Usage**:
```python
from clients.llm_manager import LLMManager

llm = LLMManager(provider="groq")
response = llm.chat("Explain quantum computing")
```

**Configuration**: Environment variables for API keys

---

### 2. Security Manager (`clients/security_manager.py`)

**Purpose**: Authentication & authorization wrapper

**Key Methods**:
```python
security.login(username, password, save_credentials=True)
security.is_authenticated()
security.get_auth_token()
security.logout()
```

**Features**:
- Wraps TFNRAuthenticator
- Permission checking (placeholder)
- Tool access control (placeholder)
- Rate limiting (placeholder)

---

### 3. MCP Connector (`clients/mcp_connector.py`)

**Purpose**: HTTP communication with MCP servers

**Server Endpoints**:
- Embed: `http://localhost:8001/mcp`
- Query: `http://localhost:8002/mcp`
- TFNR: `http://localhost:8003/mcp`

**Usage**:
```python
mcp = MCPConnector()
result = mcp.call_tool('query', 'semantic_search', {
    'query': 'toll free',
    'top_k': 5
})
```

**Protocol**: JSON-RPC 2.0 over HTTP

---

### 4. Unified Client (`clients/unified_client.py`)

**Purpose**: Main orchestrator combining all components

**Components**:
- LLM Manager (AI provider)
- Security Manager (authentication)
- MCP Connector (server communication)

**Usage**:
```python
from clients.unified_client import UnifiedMCPClient

client = UnifiedMCPClient(llm_provider="openai")
client.security.login("BROPRRIT", "password")
result = client.call_tool('tfnr', 'execute_api_call', {...})
```

**Features**:
- Security checks before tool execution
- AI-powered search with context
- Interactive CLI mode

---

### 5. Web Gateway (`clients/web_gateway.py`)

**Purpose**: Optional Flask REST API wrapper

**Endpoints**:
- `POST /api/auth/login` - Authentication
- `POST /api/tools/call` - Tool execution
- `GET /api/health` - Health check

**Usage**:
```bash
python clients/web_gateway.py --port 5000
# Access at http://localhost:5000
```

**CORS**: Enabled for browser access

---

## 🖥️ ALL SERVERS DOCUMENTATION

### HTTP Servers (Ports 8001-8003)

**1. Embed HTTP Server** (`servers/embed_mcp_http.py`)
- **Port**: 8001
- **Purpose**: Document embedding and storage
- **Tools**: `add_document`, `list_documents`, `delete_document`
- **Database**: ChromaDB
- **Model**: all-MiniLM-L6-v2 (384-dim)

**2. Query HTTP Server** (`servers/query_mcp_http.py`)
- **Port**: 8002
- **Purpose**: Semantic search over documents
- **Tools**: `semantic_search`, `list_documents`
- **Algorithm**: HNSW index (O(log n) search)

**3. TFNR HTTP Server** (`servers/tfnr_mcp_http.py`)
- **Port**: 8003
- **Purpose**: TFNR API operations with smart features
- **Tools**: 
  - `tfnr_login`, `tfnr_logout`
  - `tfnr_api_discover` - Find APIs by natural language
  - `generate_api_request` - Generate request (dry-run)
  - `execute_api_call` - Smart execution
  - `tfnr_api_call` - Direct execution
  - `save_document`, `search_documentation`

### stdio Servers (GitHub Copilot)

**Same functionality as HTTP servers, but:**
- Communication: stdin/stdout (not HTTP)
- Protocol: MCP JSON-RPC via pipes
- Usage: GitHub Copilot extension
- Configuration: `config/mcp_servers.json`

**Key Difference**: stdio servers need `sys.path.insert()` to import `core` modules when run as standalone scripts.

---

## 🔧 CORE UTILITIES DOCUMENTATION

### 1. Database Client (`core/db_client.py`)

**Purpose**: ChromaDB vector database interface

**Key Methods**:
```python
db = DatabaseClient()

# Add documents
db.add(ids, documents, embeddings, metadatas)

# Search
results = db.query(query_embeddings, n_results=5)

# Delete
db.delete_by_path("file.txt")

# List
paths = db.get_all_paths()
count = db.count_documents()
```

**ChromaDB Concepts**:
- **Embeddings**: 384-dimensional vectors
- **Collections**: Named groups of documents
- **Metadata**: JSON attached to each chunk
- **IDs**: Unique identifiers (format: `filename_chunk_N`)

---

### 2. TFNR Authenticator (`core/tfnr_authenticator.py`)

**Purpose**: OAuth2 authentication with TFNR Registry

**Authentication Flow**:
```
1. POST /sec/session/open (username + password)
2. Receive: oauth_token + refresh_token (60 min expiry)
3. Auto-refresh before expiry
4. POST /sec/session/close (logout)
```

**Session Override**:
- Error 701003: "User already logged on"
- Automatic override with `sessOverrideKey`

**Key Methods**:
```python
auth = TFNRAuthenticator()

# Login
success, msg = auth.login_with_username_password("USER", "PASS", save_credentials=True)

# Check token
if auth.has_valid_token():
    token = auth.get_auth_token()
    header = auth.get_auth_header()  # "Bearer ..."

# Auto-refresh
auth.ensure_valid_token()  # Refreshes if < 5 min remaining

# Logout
auth.logout(remove_credentials=False)
```

**Credential Storage**: `api_key.env` (plain text, add encryption for production)

---

### 3. HTTP to stdio Bridge (`core/http_to_stdio_bridge.py`)

**Purpose**: Convert HTTP requests to stdio MCP protocol (if needed)

**Usage**: Minimal - mostly for testing or special cases

---

## ⚙️ CONFIGURATION FILES

### 1. mcp_servers.json (`config/mcp_servers.json`)

**Purpose**: Configure stdio MCP servers for GitHub Copilot

**Format**:
```json
{
  "mcpServers": {
    "embed-server": {
      "command": "python",
      "args": ["servers/embed_mcp_server.py"],
      "cwd": "/absolute/path/to/project",
      "env": {}
    }
  }
}
```

**Critical**: `cwd` MUST be absolute path to project root

---

### 2. VS Code settings.json (`.vscode/settings.json`)

**Purpose**: IDE configuration for MCP servers

**Key Sections**:
```json
{
  "python.defaultInterpreterPath": ".venv/bin/python",
  "github.copilot.chat.mcpServers": {
    "embed-server": {...},
    "query-server": {...},
    "tfnr-server": {...}
  }
}
```

---

## 📘 USAGE GUIDES

### CLI Usage

**Start CLI**:
```bash
python cli_interface.py

# Or with specific LLM
python cli_interface.py --llm groq
```

**Commands**:
```
> login                    # Login to TFNR
> logout                   # Logout
> chat <message>           # Chat with AI
> search <query>           # Semantic search
> tools                    # List available tools
> call <server> <tool>     # Call specific tool
> help                     # Show help
> exit                     # Exit
```

**Examples**:
```
> login
Username: BROPRRIT
Password: ****

> chat get toll free number details for 8001234567
[AI discovers API, validates params, executes]

> search session management
[Returns relevant documentation chunks]

> call tfnr generate_api_request
```

---

### Web Usage

**Start Web Server**:
```bash
python clients/web_gateway.py --port 5000
```

**Access**: http://localhost:5000

**Features**:
- Login/logout interface
- Chat with AI
- Tool execution
- API testing
- Smart features available

---

### Copilot Integration

**Setup**:
1. Open VS Code in project directory
2. Install GitHub Copilot Extension
3. Servers auto-start from `mcp_servers.json`

**Usage in Copilot Chat**:
```
@embed-server list all documents
@query-server search for toll free API
@tfnr-server login as BROPRRIT
@tfnr-server get toll free number details for 8001234567
```

**Tools Available**: All MCP tools accessible via natural language

---

### API Testing Guide

**Smart Mode** (Natural Language):
```python
# Input
"Get toll free number details for 8001234567"

# What happens:
1. API Discovery: Finds /num/tfn/specific
2. Parameter Mapping: tfn → queryDtls.tfnList[0]
3. Validation: Checks parameter types
4. Execution: Calls TFNR API
5. Returns: Real response
```

**Direct Mode** (Full JSON):
```python
call_tool('tfnr', 'tfnr_api_call', {
    'endpoint': '/num/tfn/specific',
    'method': 'PUT',
    'body': {'queryDtls': {'tfnList': ['8001234567']}},
    'auth_token': token
})
```

**Testing Workflow**:
1. Login → Get token
2. API Discovery → Find endpoints
3. Generate Request → See JSON (dry-run)
4. Execute → Get real response
5. Logout

---

## 🧪 TESTING DOCUMENTATION

### HTTP Server Tests (`tests/test_http_servers.py`)

**Tests**:
- Health checks (all 3 servers)
- TFNR authentication
- API discovery
- Smart request generation
- Smart execution
- Direct API calls
- Semantic search
- Document management

**Run**:
```bash
python tests/test_http_servers.py
```

**Expected**: 11/12 passing (1 expected failure)

---

### stdio Server Tests (`tests/test_stdio_servers.py`)

**Tests**:
- Server initialization (MCP protocol handshake)
- Embed server tools
- Query server tools
- TFNR server tools

**Run**:
```bash
python tests/test_stdio_servers.py
```

**Expected**: 6/6 passing (100%)

---

### Quick Test (`tests/quick_test.py`)

**Purpose**: Fast smoke test

**Run**:
```bash
python tests/quick_test.py
```

**Tests**: Authentication, health, search, documents

---

## 🚀 DEPLOYMENT

### Development
```bash
# Start servers
./scripts/start_servers.sh

# Run tests
python tests/run_all_tests.py

# Start CLI
python cli_interface.py

# Start Web
python clients/web_gateway.py
```

### Production
```bash
# Use systemd services or Docker
# Ensure:
- ChromaDB persistent volume
- Model files accessible
- Environment variables set
- HTTPS for external access
- Rate limiting enabled
```

---

## 📊 QUICK REFERENCE

### File Structure
```
MCPClientServer/
├── clients/          # Client modules
├── servers/          # MCP servers
├── core/             # Core utilities
├── tests/            # Test suites
├── config/           # Configuration
├── scripts/          # Start/stop scripts
├── frontend/         # Web UI
├── documentation/    # This documentation
├── cli_interface.py  # CLI entry point
└── api_key.env       # Credentials (gitignored)
```

### Port Map
- 8001: Embed HTTP Server
- 8002: Query HTTP Server
- 8003: TFNR HTTP Server
- 5000: Web Gateway (optional)
- 3000: Frontend static server (optional)

### Key Commands
```bash
# Start everything
./scripts/start_servers.sh

# Test everything
python tests/run_all_tests.py

# CLI
python cli_interface.py

# Web
python clients/web_gateway.py

# Stop
./scripts/stop_servers.sh
```

---

## 🎯 BEST PRACTICES

1. **Always call `ensure_valid_token()` before TFNR API calls**
2. **Use smart mode for exploration, direct mode for production**
3. **Save credentials in development, use env vars in production**
4. **Batch document additions to ChromaDB**
5. **Use absolute paths in configuration files**
6. **Test stdio servers separately from HTTP servers**
7. **Monitor token expiry and refresh proactively**

---

## 🔗 ALL DOCUMENTATION FILES

**Created**:
- ✅ documentation/README.md
- ✅ documentation/architecture/system_overview.md
- ✅ documentation/clients/llm_manager.md
- ✅ documentation/clients/security_manager.md
- ✅ documentation/clients/mcp_connector.md
- ✅ documentation/core/db_client.md
- ✅ documentation/core/tfnr_authenticator.md
- ✅ documentation/config/mcp_servers_json.md
- ✅ documentation/usage/api_testing.md
- ✅ **documentation/MASTER_GUIDE.md** (THIS FILE)

**Status**: This MASTER_GUIDE consolidates all information for quick reference. Individual detailed files can be created on demand.

---

**END OF MASTER DOCUMENTATION GUIDE**
