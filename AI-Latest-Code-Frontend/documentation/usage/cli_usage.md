# 🖥️ CLI Usage Guide

> **Complete guide to using the command-line interface**

**File**: `cli_interface.py` (388 lines)  
**Purpose**: Standalone interactive terminal interface  
**Can be deleted**: Yes (independent module)

---

## 📋 Table of Contents
- [Overview](#overview)
- [Getting Started](#getting-started)
- [Available Commands](#available-commands)
- [Common Workflows](#common-workflows)
- [Examples](#examples)
- [Troubleshooting](#troubleshooting)

---

## 🎯 Overview

The **CLI Interface** is a standalone command-line chatbot that provides an interactive terminal interface to all MCP functionality.

### What It Provides
- ✅ Interactive chatbot mode
- ✅ Command-line tool execution
- ✅ TFNR authentication
- ✅ Document search and management
- ✅ AI-powered queries
- ✅ Completely independent (can be deleted)

### Why Use CLI?
- 🚀 Quick access from terminal
- 💻 No browser needed
- 🔧 Developer-friendly
- 📝 Script-friendly
- 🤖 Direct AI interaction

---

## 🚀 Getting Started

### Installation
No separate installation needed - uses existing dependencies.

### Start CLI
```bash
# Default LLM (phi3mini - local, free)
python cli_interface.py

# Specific LLM provider
python cli_interface.py --llm openai

# With API key
python cli_interface.py --llm openai --api-key sk-...

# Help
python cli_interface.py --help
```

### First Run
```bash
$ python cli_interface.py

================================================================================
🤖 MCP Client - Interactive CLI
================================================================================
Type 'help' for available commands
Type 'quit' or 'exit' to quit
================================================================================

> 
```

---

## 📚 Available Commands

### 🔐 Authentication Commands

#### `login`
Login to TFNR

**Usage**:
```
> login
Username: BROPRRIT
Password: ****
✅ Login successful
```

**Interactive prompts**:
- Username (shown)
- Password (hidden)
- Saves credentials for session

---

#### `logout`
End TFNR session

**Usage**:
```
> logout
✅ Logout successful
```

---

#### `status`
Show authentication status

**Usage**:
```
> status
Authentication Status:
✅ Authenticated: Yes
👤 Username: BROPRRIT
🔑 Token: eyJhbGc... (valid)
⏰ Expires: 2026-05-01 15:30:00
```

---

### 💬 Chat & AI Commands

#### `chat`
Start interactive chat mode

**Usage**:
```
> chat
Entering chat mode (type 'back' to exit)

You: How do I search toll free numbers?
AI: To search toll free numbers, you can use the TFNR API...

You: Tell me more about sessions
AI: Sessions in the TFNR system...

You: back
Exiting chat mode
> 
```

**Features**:
- Multi-turn conversation
- Context awareness
- Type 'back' to exit
- History maintained

---

#### `ask <question>`
Ask AI a single question

**Usage**:
```
> ask How do I authenticate with TFNR?
AI: To authenticate with TFNR, use the tfnr_login tool...
```

**One-shot questions**:
```
> ask What is the sessions API?
> ask How do I create a toll free number?
> ask Explain the reservation process
```

---

#### `search <query>`
AI-powered semantic search with explanation

**Usage**:
```
> search toll free number API
🔍 Searching: "toll free number API"

📄 Found 3 relevant documents:

1. TFNR_APIs_Admin.json (relevance: 92%)
   "GET /tfns/{tfn} - Retrieve toll free number details..."

2. TFNR_APIs_Admin.json (relevance: 85%)
   "POST /tfns - Create new toll free number..."

3. user_guide.pdf (relevance: 78%)
   "The TFN API allows you to manage toll free numbers..."

💡 AI Summary:
The TFNR API provides endpoints for managing toll free numbers...
```

---

### 🛠️ Tool Commands

#### `tools`
List all available tools

**Usage**:
```
> tools

Available MCP Tools:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📄 Embed Server (port 8001):
  • add_file - Add document to vector database
  • list_documents - List all embedded documents
  • delete_document - Remove document from database

🔍 Query Server (port 8002):
  • semantic_search - Search documents semantically
  • document_stats - Get database statistics
  • smart_search - AI-powered search with answer

🔐 TFNR Server (port 8003):
  • tfnr_login - Authenticate with TFNR
  • tfnr_logout - End TFNR session
  • execute_api_call - Smart API execution
  • generate_api_request - Preview API request
  • tfnr_api_call - Direct API call
  • semantic_search - Search API docs
  • list_tfnr_apis - List all APIs
```

---

#### `call`
Execute a specific tool (interactive)

**Usage**:
```
> call
Select server:
  1. embed
  2. query
  3. tfnr
Choice: 3

Select tool:
  1. tfnr_login
  2. execute_api_call
  3. generate_api_request
Choice: 2

Enter arguments as JSON:
{
  "query": "list all sessions",
  "user_inputs": {},
  "auth_token": "your_token"
}

Executing: execute_api_call on tfnr server...
✅ Success!
Result: {...}
```

---

#### `embed <file>`
Add file to vector database

**Usage**:
```
> embed /docs/TFNR_APIs_Admin.json
📄 Adding file to database...
✅ Added 45 chunks from /docs/TFNR_APIs_Admin.json
```

**Supported formats**: PDF, DOCX, TXT, JSON

---

#### `list-docs`
List embedded documents

**Usage**:
```
> list-docs

Embedded Documents:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. /docs/TFNR_APIs_Admin.json
   Chunks: 45

2. /docs/user_guide.pdf
   Chunks: 23

3. /docs/api_reference.docx
   Chunks: 12

Total: 3 files, 80 chunks
```

---

### 📊 System Commands

#### `health`
Check MCP server health

**Usage**:
```
> health

MCP Server Health:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Embed Server (8001):  ✅ Healthy
Query Server (8002):  ✅ Healthy
TFNR Server (8003):   ✅ Healthy

All systems operational!
```

---

#### `help`
Show help message

**Usage**:
```
> help
[Shows complete command list]
```

---

#### `clear`
Clear screen

**Usage**:
```
> clear
[Screen cleared]
```

---

#### `quit` / `exit`
Exit CLI

**Usage**:
```
> quit
Goodbye! 👋
```

---

## 🎯 Common Workflows

### Workflow 1: TFNR API Execution

```bash
# Start CLI
python cli_interface.py

# Login
> login
Username: BROPRRIT
Password: ****
✅ Logged in

# Execute smart API call
> call
Server: tfnr
Tool: execute_api_call
Arguments: {
  "query": "list all sessions",
  "user_inputs": {},
  "auth_token": "auto-filled"
}
✅ Result: [session list]

# Logout
> logout
✅ Logged out
```

---

### Workflow 2: Document Search

```bash
# Start CLI
python cli_interface.py

# Add document
> embed /docs/TFNR_APIs_Admin.json
✅ Added 45 chunks

# Search
> search toll free number reservation
📄 Found 5 relevant documents
💡 AI Summary: ...

# Ask follow-up
> ask How long does reservation last?
AI: Reservations typically last...
```

---

### Workflow 3: Interactive Chat

```bash
# Start CLI
python cli_interface.py

# Enter chat mode
> chat

You: What APIs are available?
AI: The TFNR system provides several APIs...

You: Tell me about sessions
AI: Sessions are used to...

You: How do I create one?
AI: To create a session, use POST /sessions...

You: back
> quit
```

---

## 💻 Practical Examples

### Example 1: Quick TFNR Query
```bash
$ python cli_interface.py

> login
[Enter credentials]
✅ Logged in

> ask How do I search toll free numbers?
AI: Use the GET /tfns endpoint with query parameters...

> quit
```

### Example 2: Batch Document Processing
```bash
$ python cli_interface.py

> embed /docs/file1.pdf
> embed /docs/file2.docx
> embed /docs/file3.json
> list-docs

Total: 3 files, 78 chunks

> search API authentication
[Results with all 3 files]
```

### Example 3: API Discovery
```bash
$ python cli_interface.py

> login
> call
Server: tfnr
Tool: tfnr_api_discover
Arguments: {"query": "create session"}

Result: {
  "endpoint": "/sessions",
  "method": "POST",
  "confidence": 0.95
}

> quit
```

---

## 🎨 Tips & Tricks

### Tip 1: Use Tab Completion (if available)
```bash
> sea[TAB]
> search [auto-completes]
```

### Tip 2: Quick Help
```bash
> help [command]
# Shows specific command help
```

### Tip 3: JSON Input
```bash
# Multi-line JSON
> call
Arguments: {
  "key": "value",
  "nested": {
    "inner": "value"
  }
}
```

### Tip 4: Piping
```bash
# Pipe input
echo "login\nBROPRRIT\npassword\nquit" | python cli_interface.py
```

### Tip 5: Session History
```bash
# CLI maintains history within session
> [Up Arrow] - Previous command
> [Down Arrow] - Next command
```

---

## 🚨 Troubleshooting

### Issue 1: Command Not Found
```
Error: Unknown command

Solution:
> help
[Check available commands]
```

### Issue 2: Server Not Running
```
Error: Failed to connect to MCP server

Solution:
# Start servers first
$ ./scripts/start_servers.sh

# Then start CLI
$ python cli_interface.py
```

### Issue 3: Authentication Failed
```
Error: Login failed

Solution:
1. Check username/password
2. Verify TFNR API access
3. Check network connectivity
```

### Issue 4: LLM API Key Missing
```
Error: OpenAI API key not found

Solution:
# Option 1: Use local LLM
$ python cli_interface.py --llm phi3mini

# Option 2: Set API key
$ export OPENAI_API_KEY="sk-..."
$ python cli_interface.py --llm openai

# Option 3: Pass key directly
$ python cli_interface.py --llm openai --api-key sk-...
```

---

## 🔧 Advanced Usage

### Custom LLM Configuration
```bash
# Groq (fast, cloud)
python cli_interface.py --llm groq --api-key gsk_...

# Claude (Anthropic)
python cli_interface.py --llm claude --api-key sk-ant-...

# Gemini (Google)
python cli_interface.py --llm gemini --api-key AIza...

# Phi3 Mini (local, free)
python cli_interface.py --llm phi3mini
```

### Scripting with CLI
```bash
# Create script
cat > tfnr_query.sh << 'EOF'
#!/bin/bash
python cli_interface.py << COMMANDS
login
BROPRRIT
password
call
tfnr
execute_api_call
{"query": "list sessions", "user_inputs": {}, "auth_token": "auto"}
quit
COMMANDS
EOF

# Run script
chmod +x tfnr_query.sh
./tfnr_query.sh
```

---

## 📚 Related Documentation

- [Unified Client](../clients/unified_client.md) - Core client logic
- [Web Usage Guide](web_usage.md) - Browser interface
- [API Testing Guide](api_testing.md) - Testing reference
- [System Overview](../architecture/system_overview.md) - Architecture

---

## 📊 Quick Reference

### Start CLI
```bash
python cli_interface.py [--llm <provider>] [--api-key <key>]
```

### Essential Commands
```bash
help      # Show help
login     # Authenticate
status    # Check auth
chat      # Interactive chat
search    # AI search
tools     # List tools
call      # Execute tool
health    # Server health
quit      # Exit
```

### LLM Options
- `phi3mini` - Local, free (default)
- `openai` - GPT-4
- `groq` - Fast cloud
- `claude` - Anthropic
- `gemini` - Google

---

**Status**: Production Ready ✅  
**Independent**: Can be deleted without affecting web/API  
**Requirements**: MCP servers running  
**Default LLM**: phi3mini (local)
