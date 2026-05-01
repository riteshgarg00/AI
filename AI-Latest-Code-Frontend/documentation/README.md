# 📚 TFNR MCP System - Complete Documentation

> **Comprehensive documentation for the TFNR Model Context Protocol (MCP) System**

---

## 📖 Table of Contents

### 🏗️ **Architecture Documentation**
- [System Overview](architecture/system_overview.md) - High-level architecture and design
- [Data Flow](architecture/data_flow.md) - How data flows through the system
- [MCP Protocol](architecture/mcp_protocol.md) - Understanding the Model Context Protocol
- [Smart Features](architecture/smart_features.md) - AI-powered API discovery and execution

### 💻 **Clients Documentation**
- [LLM Manager](clients/llm_manager.md) - Multi-LLM provider management
- [Security Manager](clients/security_manager.md) - Authentication and authorization
- [MCP Connector](clients/mcp_connector.md) - MCP server communication
- [Unified Client](clients/unified_client.md) - Main orchestrator
- [Web Gateway](clients/web_gateway.md) - REST API wrapper

### 🖥️ **Servers Documentation**
- [Embed HTTP Server](servers/embed_mcp_http.md) - Document embedding HTTP endpoint
- [Embed stdio Server](servers/embed_mcp_server.md) - Document embedding for Copilot
- [Query HTTP Server](servers/query_mcp_http.md) - Semantic search HTTP endpoint
- [Query stdio Server](servers/query_mcp_server.md) - Semantic search for Copilot
- [TFNR HTTP Server](servers/tfnr_mcp_http.md) - TFNR API HTTP endpoint
- [TFNR stdio Server](servers/tfnr_mcp_server.md) - TFNR API for Copilot

### 🔧 **Core Utilities Documentation**
- [Database Client](core/db_client.md) - ChromaDB vector database interface
- [TFNR Authenticator](core/tfnr_authenticator.md) - OAuth2 authentication system
- [HTTP to stdio Bridge](core/http_to_stdio_bridge.md) - Protocol conversion

### ⚙️ **Configuration Documentation**
- [mcp_servers.json](config/mcp_servers_json.md) - MCP server configuration
- [VS Code settings.json](config/vscode_settings.md) - IDE configuration

### 🧪 **Testing Documentation**
- [HTTP Server Tests](tests/test_http_servers.md) - Testing HTTP MCP servers
- [stdio Server Tests](tests/test_stdio_servers.md) - Testing stdio MCP servers
- [Testing Guide](tests/testing_guide.md) - Complete testing manual

### 📘 **Usage Guides**
- [CLI Usage](usage/cli_usage.md) - Command-line interface guide
- [Web Usage](usage/web_usage.md) - Web interface guide
- [Copilot Integration](usage/copilot_integration.md) - GitHub Copilot setup
- [API Testing](usage/api_testing.md) - Testing TFNR APIs with prompts
- [Deployment](usage/deployment.md) - Production deployment guide

### 📚 **Reference Documentation**
- [COMMANDS_REFERENCE.md](../COMMANDS_REFERENCE.md) - Complete command reference
- [CHANGELOG.md](../CHANGELOG.md) - System change history and updates
- [README.md](../README.md) - Quick start and overview

---

## 🚀 Quick Start

### For Developers
1. Read [System Overview](architecture/system_overview.md) to understand the architecture
2. Check [Data Flow](architecture/data_flow.md) to see how components interact
3. Review [Testing Guide](tests/testing_guide.md) to run tests

### For Users
1. **CLI**: See [CLI Usage](usage/cli_usage.md)
2. **Web**: See [Web Usage](usage/web_usage.md)
3. **Copilot**: See [Copilot Integration](usage/copilot_integration.md)

### For API Testers
1. Check [API Testing](usage/api_testing.md) for prompts and expected responses
2. Review [Smart Features](architecture/smart_features.md) for AI capabilities

---

## 📂 Documentation Structure

This documentation mirrors the actual code structure:

```
documentation/
├── README.md                    # This file
├── architecture/                # System design
├── clients/                     # Client modules
├── servers/                     # MCP servers
├── core/                        # Core utilities
├── config/                      # Configuration files
├── tests/                       # Testing guides
└── usage/                       # User guides
```

---

## 🎯 Key Features Documented

- ✅ **Multi-LLM Support**: OpenAI, Groq, Phi3Mini, Claude, Gemini
- ✅ **MCP Protocol**: Both HTTP and stdio transports
- ✅ **Smart Features**: AI-powered API discovery and execution
- ✅ **Vector Search**: Semantic search with ChromaDB
- ✅ **Authentication**: OAuth2 with TFNR Registry
- ✅ **Multiple Interfaces**: CLI, Web, GitHub Copilot

---

## 📝 Documentation Standards

Each document follows this structure:
1. **Overview** - What it is and purpose
2. **Architecture** - How it works internally
3. **Key Components** - Main classes/functions
4. **Dependencies** - What it uses
5. **Data Flow** - How data moves through
6. **Usage Examples** - How to use it
7. **Testing** - How to test it
8. **Troubleshooting** - Common issues

---

## 🔗 Related Documentation

- [Main README](../README.md) - Project overview
- [Knowledge Transfer](../docs/knowledge-transfer/) - Legacy documentation
- [API Specification](../docs/TFNR_APIs_Admin.json) - TFNR API spec

---

## 📧 Support

For questions or issues, refer to specific documentation sections or check the troubleshooting guides in each module's documentation.

---

**Last Updated**: May 1, 2026  
**Version**: 2.0  
**Status**: Production Ready ✅
