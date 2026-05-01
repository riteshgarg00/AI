# 📝 Changelog

All notable changes to the TFNR MCP System are documented in this file.

---

## [Latest Update] - 2026-05-01 (Evening)

### 🚀 Major Feature: AI-Powered Chat with Prompt Engineering

#### AI Chat Works with ALL LLMs (Including Phi3Mini)
- **Added `chat_with_tools()` method** in `UnifiedMCPClient`
  - Works with phi3mini, openai, groq, and all other LLMs
  - Uses prompt engineering instead of requiring function calling API
  - AI automatically decides which tools to call based on user query
  - Enforces authentication - blocks TFNR tools before login

- **Updated Flask Backend** (`frontend/backend/app.py`)
  - `/api/chat/ai-powered` now uses `chat_with_tools()`
  - No longer requires function calling support
  - Works with any LLM provider

- **Updated CLI Interface** (`cli_interface.py`)
  - Added `ai_chat` command for AI-powered chat with automatic tool calling
  - Added `help` command back with comprehensive command list
  - Aligned CLI functionality with web frontend

#### How It Works
1. **Without Login**: 
   - General questions: AI answers normally without tools
   - TFNR tool requests: Returns friendly authentication warning
   - No errors, graceful degradation

2. **After Login**:
   - AI automatically calls TFNR tools when needed
   - Tools execute successfully with proper authentication
   - Results formatted and displayed to user

#### Bug Fixes
- **Fixed Critical Indentation Bug** in `unified_client.py`
  - AI agent methods (`is_ai_agent_enabled`, `enable_ai_agent`, etc.) were outside the class
  - Moved methods inside `UnifiedMCPClient` class with proper indentation
  - Removed duplicate methods that were at module level

#### Files Modified
- `clients/unified_client.py` - Added `chat_with_tools()` method, fixed class structure
- `frontend/backend/app.py` - Updated AI-powered chat endpoint
- `cli_interface.py` - Added `ai_chat` command and restored help
- `CHANGELOG.md` - This file

---

## [Previous Update] - 2026-05-01 (Afternoon)

### 🎯 Major Enhancements

#### Frontend UI Improvements
- **Fixed JSON Display Issues**
  - Changed JSON background to dark theme (#2d2d2d) with light text (#f8f8f2)
  - Fixed white-on-white text rendering (was invisible)
  - Implemented multi-line JSON formatting with `white-space: pre-wrap`
  - Added horizontal overflow protection to prevent JSON from covering sidebar
  - Added width constraints and `box-sizing: border-box` throughout UI
  
- **Status Code Display**
  - Added status code display for all tool executions in frontend
  - Status codes now show prominently before JSON output
  - Color-coded status codes (green for 2xx, red for errors)

- **Interactive Tool Prompting**
  - Implemented smart tool argument prompting with Yes/No/Cancel dialogs
  - Added custom `confirmYesNo()` function for better UX
  - Tool execution now asks for confirmation before running
  - Consistent with semantic_search interactive behavior

- **UI Stability Fixes**
  - Fixed sidebar hiding on backend errors
  - Modified `checkTFNRStatus()` to not change auth state on network errors
  - Fixed `executeTool()` error handling to prevent UI disruption
  - Fixed `clearChat()` to properly remove all messages and restore welcome screen

- **Cleanup**
  - Completely removed help button from HTML, JavaScript, and CSS
  - Removed all help modal code and event listeners

#### CLI Enhancements
- **Interactive Tool Prompting**
  - Added `_get_tool_arguments_interactive()` method (130+ lines)
  - Smart prompting for all 9 MCP tools with context-aware inputs
  - Tool-specific prompts with validation
  
- **Status Code Display**
  - Updated `cmd_call_tool()` to show status codes before JSON output
  - Consistent formatting between CLI and frontend

- **Parameter Fixes**
  - Fixed parameter name from `file_path` to `path` for consistency

#### Backend Fixes
- **API Discovery Bug Fix**
  - Fixed critical import issue in `servers/tfnr_mcp_http.py`
  - Changed import from `from db_client import DatabaseClient` to `from core.db_client import DatabaseClient`
  - Added `sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))` for proper path resolution
  - Resolved "Database client not available" error in TFNR API discovery

#### Testing Infrastructure
- **New Test Suite**
  - Created `tests/test_individual_tools.py` for comprehensive tool testing
  - Tests all 9 tools individually (embed: 3, query: 3, tfnr: 3)
  - Validates tool execution without database deletion
  
- **Test Fixes**
  - Fixed `tests/test_http_servers.py` endpoint from `/sessions` to `/sec/session/info`
  - All tests now passing: 32/32 = 100%
    - quick_test.py: 5/5 ✓
    - test_http_servers.py: 12/12 ✓
    - test_stdio_servers.py: 6/6 ✓
    - test_individual_tools.py: 9/9 ✓

#### Documentation
- **New Documentation**
  - Created `COMMANDS_REFERENCE.md` (465 lines)
  - Comprehensive command reference for all operations
  - Includes server management, testing, CLI usage, GitHub Copilot integration
  - Added troubleshooting section with common issues

- **Updated README.md**
  - Updated feature list to reflect latest changes
  - Added references to new documentation

#### Code Quality
- **Cleanup**
  - Removed Python bytecode cache: `__pycache__/` directories
  - Removed empty directories: `./local/`, `./port=/`
  - Removed misplaced log files from scripts and frontend directories
  - Removed OS metadata files: `.DS_Store`
  - Clean git working directory for production commit

---

## [Previous Updates] - 2026-04

### 🎯 Core Features
- Initial MCP HTTP and stdio server implementation
- TFNR API integration with OAuth2 authentication
- ChromaDB vector database integration
- Multi-LLM support (OpenAI, Groq, Phi3Mini, Claude, Gemini)
- Flask backend for web frontend
- GitHub Copilot integration via stdio servers

### 🛠️ Tools Implemented
1. **Embed Server Tools**
   - `list_documents` - List all embedded documents
   - `add_file` - Add document to vector DB
   - `remove_file` - Remove document from vector DB

2. **Query Server Tools**
   - `semantic_search` - Find relevant documents
   - `tfnr_api_discover` - Discover TFNR APIs by description
   - `direct_api_call` - Direct TFNR API execution

3. **TFNR Server Tools**
   - `generate_api_request` - Generate API request JSON (dry-run)
   - `execute_api_call` - Execute TFNR API call with auto-discovery
   - `get_session_info` - Get current TFNR session information

---

## 📊 Test Results Summary

### Current Test Status (100% Passing)
```
✅ quick_test.py:              5/5 tests passed
✅ test_http_servers.py:      12/12 tests passed
✅ test_stdio_servers.py:      6/6 tests passed
✅ test_individual_tools.py:   9/9 tests passed
─────────────────────────────────────────────
   TOTAL:                    32/32 tests passed (100%)
```

### Tools Validated
- ✅ list_documents
- ✅ add_file
- ✅ remove_file
- ✅ semantic_search
- ✅ tfnr_api_discover
- ✅ direct_api_call
- ✅ generate_api_request
- ✅ execute_api_call
- ✅ get_session_info

---

## 🔄 Migration Notes

### Breaking Changes
None in this release.

### Deprecations
- Help button removed from frontend (was non-functional)

### Upgrade Path
1. Pull latest code from repository
2. Activate virtual environment: `source .venv/bin/activate`
3. Install/update dependencies: `pip install -r requirements.txt`
4. Restart all servers: `./scripts/stop_servers.sh && ./scripts/start_servers.sh`
5. Restart frontend: `./scripts/start_frontend.sh`

---

## 🐛 Bug Fixes

### Critical Fixes
- **API Discovery** - Fixed database client import path in `tfnr_mcp_http.py`
- **Frontend JSON Display** - Fixed invisible white-on-white text
- **UI Stability** - Fixed sidebar disappearing on errors

### Minor Fixes
- Fixed test endpoint URLs
- Fixed parameter naming inconsistencies
- Fixed chat clearing not removing all messages
- Fixed horizontal overflow in JSON display

---

## 🚀 Performance Improvements
- Optimized JSON rendering in frontend
- Reduced unnecessary re-renders in UI
- Improved error handling to prevent UI disruption

---

## 📝 Documentation Updates
- Created comprehensive COMMANDS_REFERENCE.md
- Updated README.md with latest features
- Added inline code documentation
- Improved error messages for better debugging

---

## 🎓 Known Issues
None at this time. All tests passing.

---

## 🔮 Upcoming Features
- Enhanced AI agent integration
- Additional TFNR API tools
- Improved error reporting
- Extended test coverage

---

## 👥 Contributors
- Development Team - TFNR MCP System

---

## 📞 Support
For issues or questions, refer to the documentation in `docs/` or contact the development team.
