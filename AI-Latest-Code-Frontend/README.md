# 🚀 MCP (Model Context Protocol) Server System

**Enterprise-grade MCP implementation with TFNR API integration, OAuth2 authentication, and multi-LLM support**

---

## 🎯 Quick Start

### 1. Start MCP Servers
```bash
./scripts/start_servers.sh
```
This starts:
- **Embed Server** (port 8001) - Document embedding and ChromaDB management
- **Query Server** (port 8002) - Semantic search and API discovery
- **TFNR Server** (port 8003) - TFNR API integration with smart request generation

### 2. Start Web Frontend (Optional)
```bash
./scripts/start_frontend.sh
```
Access at: http://localhost:3000

### 3. Use with GitHub Copilot
The stdio MCP servers are automatically configured in `.vscode/settings.json` for GitHub Copilot integration.

---

## 📁 Project Structure

```
MCPClientServer/
├── servers/          # MCP Servers (HTTP + stdio)
│   ├── embed_mcp_http.py / embed_mcp_server.py
│   ├── query_mcp_http.py / query_mcp_server.py
│   └── tfnr_mcp_http.py / tfnr_mcp_server.py
├── clients/          # HTTP Clients
│   └── unified_http_client.py
├── core/             # Core Utilities
│   ├── db_client.py
│   ├── tfnr_authenticator.py
│   └── http_to_stdio_bridge.py
├── config/           # Configuration Files
│   ├── mcp_servers.json
│   ├── github_copilot_config.json
│   └── api_key.env
├── tests/            # Test Files
│   ├── quick_test.py
│   └── test_tfnr_system.py
├── scripts/          # Scripts, Logs, PIDs
│   ├── start_servers.sh
│   ├── stop_servers.sh
│   ├── start_frontend.sh
│   └── logs/
├── frontend/         # Web UI (Frontend + Backend)
│   ├── backend/      # Flask API
│   └── static/       # HTML/CSS/JS
├── docs/             # Documentation
└── README.md         # This file
```

---

## 📦 What's Included

### MCP Servers (HTTP + stdio)
- `servers/embed_mcp_http.py` / `embed_mcp_server.py` - Document embedding
- `servers/query_mcp_http.py` / `query_mcp_server.py` - Semantic search
- `servers/tfnr_mcp_http.py` / `tfnr_mcp_server.py` - TFNR API tools

### Web Frontend
- `frontend/static/` - HTML/CSS/JS web interface
- `frontend/backend/` - Flask API backend

### Clients
- `clients/unified_http_client.py` - HTTP client with multi-LLM support

### Core Components
- `core/tfnr_authenticator.py` - OAuth2 authentication for TFNR
- `core/db_client.py` - ChromaDB vector database client
- `core/http_to_stdio_bridge.py` - Bridge for Copilot to HTTP servers
- `docs/` - Complete documentation and knowledge transfer

---

## 🛠️ Available Tools

### Embed Tools
- `list_documents` - List all embedded documents
- `add_file` - Add document to vector DB
- `remove_file` - Remove document from vector DB

### Query Tools
- `semantic_search` - Find relevant documents
- `tfnr_api_discover` - Discover TFNR APIs by description

### TFNR Tools
- `generate_api_request` - Generate API request JSON (dry-run)
- `execute_api_call` - Execute TFNR API call with auto-discovery

---

## 📚 Documentation

All documentation has been organized in `docs/knowledge-transfer/`:

- **Frontend Documentation**
  - [Frontend README](docs/knowledge-transfer/FRONTEND_README.md)
  - [Implementation Summary](docs/knowledge-transfer/FRONTEND_IMPLEMENTATION_SUMMARY.md)
  - [Testing Guide](docs/knowledge-transfer/FRONTEND_TESTING_GUIDE.md)

- **Complete Knowledge Transfer**
  - [Complete Index](docs/knowledge-transfer/COMPLETE_INDEX.md) - Full documentation index
  - Architecture, operations, tools, clients, dependencies, and more

- **Reference Guides**
  - [COMMANDS_REFERENCE.md](COMMANDS_REFERENCE.md) - All server commands, testing, and usage
  - [CHANGELOG.md](CHANGELOG.md) - Complete change history and latest updates

---

## 🧪 Testing

### Quick Test (All Servers)
```bash
python tests/quick_test.py
```

### HTTP Servers Test
```bash
python tests/test_http_servers.py
```

### stdio Servers Test
```bash
python tests/test_stdio_servers.py
```

### Individual Tools Test
```bash
python tests/test_individual_tools.py
```

### Current Test Status
✅ **32/32 tests passing (100%)**
- quick_test.py: 5/5 ✓
- test_http_servers.py: 12/12 ✓
- test_stdio_servers.py: 6/6 ✓
- test_individual_tools.py: 9/9 ✓

---

## 🔐 TFNR Authentication

The system uses OAuth2 authentication with TFNR. Credentials are stored securely in `~/.tfnr_credentials.json`.

**First time setup:**
1. Start servers: `./scripts/start_servers.sh`
2. Use web UI or client to login
3. Credentials are saved for future use

---

## 🛑 Stop Servers

```bash
./scripts/stop_servers.sh
```

---

## 📊 Architecture

```
GitHub Copilot (VS Code)          Web Browser
        |                              |
        | stdio                        | HTTP
        |                              |
    MCP Servers (stdio)            MCP Servers (HTTP)
    ├── embed_mcp_server.py        ├── embed_mcp_http.py (8001)
    ├── query_mcp_server.py        ├── query_mcp_http.py (8002)
    └── tfnr_mcp_server.py         └── tfnr_mcp_http.py (8003)
                                           |
                                      Flask Backend (5000)
                                           |
                                      Frontend (3000)
```

---

## 🎓 Key Features

### Core Features
✅ **Dual Transport** - Both HTTP and stdio MCP servers
✅ **Smart API Discovery** - Natural language API finding
✅ **Auto Request Generation** - Validates and builds API requests
✅ **Multi-LLM Support** - OpenAI, Groq, Phi3Mini, Claude, Gemini
✅ **OAuth2 Authentication** - Secure TFNR integration
✅ **Vector Search** - ChromaDB with sentence transformers
✅ **Web UI** - Easy-to-use browser interface
✅ **GitHub Copilot Ready** - Native MCP integration

### Latest Enhancements (May 2026)
✅ **AI-Powered Chat with ALL LLMs** - Phi3Mini, OpenAI, Groq, etc. all supported!
✅ **Smart Tool Calling** - AI automatically decides which tools to use
✅ **Authentication Enforcement** - TFNR tools blocked before login, friendly warnings
✅ **Interactive Tool Prompting** - Smart Yes/No/Cancel dialogs for tool execution
✅ **Status Code Display** - Color-coded HTTP status codes in frontend and CLI
✅ **Enhanced JSON Display** - Multi-line formatting with dark theme
✅ **Improved UI Stability** - Error handling that doesn't disrupt UI
✅ **100% Test Coverage** - All 32 tests passing (embed, query, tfnr, stdio)
✅ **Comprehensive CLI** - Interactive tool calling with context-aware prompts
✅ **Complete Documentation** - COMMANDS_REFERENCE.md and CHANGELOG.md

---

## 📝 License

Enterprise use - See organization policies

---

## 🤝 Support

For detailed documentation, see [docs/knowledge-transfer/COMPLETE_INDEX.md](docs/knowledge-transfer/COMPLETE_INDEX.md)
