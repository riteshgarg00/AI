# ⚙️ mcp_servers.json

> **MCP Server Configuration for GitHub Copilot Integration**

**File**: `config/mcp_servers.json`

---

## 📋 Table of Contents
- [Overview](#overview)
- [Purpose](#purpose)
- [File Structure](#file-structure)
- [Server Definitions](#server-definitions)
- [How It Works](#how-it-works)
- [Usage](#usage)
- [Troubleshooting](#troubleshooting)

---

## 🎯 Overview

`mcp_servers.json` defines **stdio MCP servers** for GitHub Copilot integration in VS Code. It tells Copilot which servers to start and how to communicate with them.

### What It Does
- ✅ Defines server commands to start stdio servers
- ✅ Specifies Python interpreter path
- ✅ Sets working directory
- ✅ Enables GitHub Copilot to access MCP tools

### What It Does NOT Do
- ❌ Not for HTTP servers (those run independently)
- ❌ Not for client configuration
- ❌ Not for authentication

---

## 📄 File Structure

```json
{
  "mcpServers": {
    "embed-server": {
      "command": "python",
      "args": ["servers/embed_mcp_server.py"],
      "cwd": "/home/rgarg.ctr/MCPClientServer/MCPClientServer",
      "env": {}
    },
    "query-server": {
      "command": "python",
      "args": ["servers/query_mcp_server.py"],
      "cwd": "/home/rgarg.ctr/MCPClientServer/MCPClientServer",
      "env": {}
    },
    "tfnr-server": {
      "command": "python",
      "args": ["servers/tfnr_mcp_server.py"],
      "cwd": "/home/rgarg.ctr/MCPClientServer/MCPClientServer",
      "env": {}
    }
  }
}
```

---

## 🔧 Server Definitions

### Embed Server
```json
"embed-server": {
  "command": "python",
  "args": ["servers/embed_mcp_server.py"],
  "cwd": "/home/rgarg.ctr/MCPClientServer/MCPClientServer",
  "env": {}
}
```

**Purpose**: Document embedding and storage  
**Tools**: `add_document`, `list_documents`, `delete_document`  
**Port**: N/A (stdio communication)

### Query Server
```json
"query-server": {
  "command": "python",
  "args": ["servers/query_mcp_server.py"],
  "cwd": "/home/rgarg.ctr/MCPClientServer/MCPClientServer",
  "env": {}
}
```

**Purpose**: Semantic search over documents  
**Tools**: `semantic_search`, `list_documents`  
**Port**: N/A (stdio communication)

### TFNR Server
```json
"tfnr-server": {
  "command": "python",
  "args": ["servers/tfnr_mcp_server.py"],
  "cwd": "/home/rgarg.ctr/MCPClientServer/MCPClientServer",
  "env": {}
}
```

**Purpose**: TFNR API operations  
**Tools**: `tfnr_login`, `tfnr_logout`, `tfnr_api_discover`, `generate_api_request`, `execute_api_call`, `tfnr_api_call`, `save_document`, `search_documentation`  
**Port**: N/A (stdio communication)

---

## 🔍 Field Explanations

### `command`
**Type**: String  
**Purpose**: Python interpreter to use  
**Options**:
- `"python"` - Use PATH python
- `"python3"` - Use python3
- `"/path/to/venv/bin/python"` - Specific interpreter

**Example**:
```json
"command": "/home/rgarg.ctr/MCPClientServer/MCPClientServer/.venv/bin/python"
```

### `args`
**Type**: Array of strings  
**Purpose**: Command-line arguments  
**Format**: `["path/to/server.py"]`

**Example**:
```json
"args": ["servers/tfnr_mcp_server.py"]
```

### `cwd`
**Type**: String  
**Purpose**: Working directory for server  
**Important**: Must be absolute path to project root

**Why Important**:
- Servers need to import from `core/`
- ChromaDB path is relative to cwd
- Model files path is relative to cwd

### `env`
**Type**: Object  
**Purpose**: Environment variables  
**Optional**: Can be empty `{}`

**Example**:
```json
"env": {
  "OPENAI_API_KEY": "sk-...",
  "DEBUG": "true"
}
```

---

## 🚀 How It Works

### 1. Copilot Reads Config
```
GitHub Copilot Extension
    ↓
Reads: config/mcp_servers.json
    ↓
Parses: Server definitions
```

### 2. Server Startup
```
For each server:
    ↓
Execute: command + args in cwd
    ↓
Example: cd /home/.../MCPClientServer && python servers/embed_mcp_server.py
```

### 3. Communication
```
Copilot ↔ stdio ↔ MCP Server
    ↓
JSON-RPC messages via stdin/stdout
    ↓
Tools available in Copilot chat
```

### 4. MCP Protocol
```
1. Copilot: initialize request
2. Server: capabilities response
3. Copilot: tools/list request
4. Server: available tools
5. Copilot: tools/call request
6. Server: tool result
```

---

## 💻 Usage

### In VS Code
1. Open VS Code in project directory
2. Install GitHub Copilot Extension
3. Open Copilot Chat
4. Ask: "What MCP tools are available?"
5. Use tools: "@embed-server add document..."

### Example Prompts
```
# Embed server
"@embed-server list all documents"

# Query server
"@query-server search for toll free number documentation"

# TFNR server
"@tfnr-server login as BROPRRIT"
"@tfnr-server search for session management API"
"@tfnr-server generate API request to get toll free number details"
```

---

## 🔗 Related Configuration

### VS Code settings.json
Also configures MCP servers for Claude and other tools:
```json
{
  "github.copilot.chat.mcpServers": {
    "embed-server": {...},
    "query-server": {...},
    "tfnr-server": {...}
  }
}
```

### Relationship
- `mcp_servers.json` - Standalone format
- `.vscode/settings.json` - VS Code-specific
- Both can define servers
- Settings.json takes precedence

---

## 🧪 Testing

### Verify Configuration
```bash
# Check JSON syntax
cat config/mcp_servers.json | python -m json.tool

# Test server startup
cd /home/rgarg.ctr/MCPClientServer/MCPClientServer
python servers/embed_mcp_server.py
# Should start and wait for input
```

### Test with Copilot
1. Open Copilot Chat
2. Type: "@embed-server"
3. Should see autocomplete
4. Ask: "list documents"
5. Should get response

---

## 🚨 Troubleshooting

### Server Not Found
```
Error: Server "embed-server" not found
Solution: Check server name spelling in mcp_servers.json
```

### Command Failed
```
Error: Command "python" not found
Solution: Use full path to python interpreter
```

### Import Errors
```
Error: ModuleNotFoundError: No module named 'core'
Solution: Check "cwd" is set to project root
```

### ChromaDB Errors
```
Error: Cannot find chromadb directory
Solution: Ensure cwd is correct, run from project root
```

### Model Not Found
```
Error: Cannot load model at ...
Solution: Check model path is relative to cwd
```

---

## 📝 Best Practices

### 1. **Use Absolute Paths**
```json
"cwd": "/home/rgarg.ctr/MCPClientServer/MCPClientServer"
// Not: "../MCPClientServer"
```

### 2. **Use Virtual Environment Python**
```json
"command": ".venv/bin/python"
// Or: "/full/path/to/venv/bin/python"
```

### 3. **Test Standalone First**
```bash
cd /path/to/project
python servers/embed_mcp_server.py
# Should start without errors
```

### 4. **Keep Minimal env**
```json
"env": {}  // Empty unless needed
```

---

## 🔄 Migration Guide

### From Old Format
**Before**:
```json
{
  "embed_server": {
    "command": "python embed_mcp_server.py"
  }
}
```

**After**:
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

---

## 📊 Server Comparison

| Server | Purpose | Tools | Database | Auth |
|--------|---------|-------|----------|------|
| embed-server | Document storage | 3 | ChromaDB | No |
| query-server | Search | 2 | ChromaDB | No |
| tfnr-server | TFNR API | 8 | ChromaDB | Yes |

---

## 🔗 Related Documentation

- [VS Code settings.json](vscode_settings.md) - IDE configuration
- [stdio Server Tests](../tests/test_stdio_servers.md) - Testing stdio servers
- [Copilot Integration](../usage/copilot_integration.md) - Using with Copilot

---

**Next**: See [VS Code settings.json](vscode_settings.md) for IDE-specific configuration.
