# 🌐 Web Usage Guide

> **Complete guide to using the web interface**

**Backend**: `clients/web_gateway.py` (Flask REST API)  
**Frontend**: `frontend/` (HTML/CSS/JavaScript)  
**Ports**: Backend 5000, Frontend 3000

---

## 📋 Table of Contents
- [Overview](#overview)
- [Getting Started](#getting-started)
- [Features](#features)
- [User Interface](#user-interface)
- [Common Tasks](#common-tasks)
- [Troubleshooting](#troubleshooting)

---

## 🎯 Overview

The **Web Interface** provides a browser-based UI for all MCP functionality, making it accessible without command-line knowledge.

### What It Provides
- ✅ Browser-based interface
- ✅ Interactive chat with AI
- ✅ TFNR API operations
- ✅ Document management
- ✅ Search functionality
- ✅ Real-time server status
- ✅ User-friendly forms

### Why Use Web Interface?
- 🖱️ Point-and-click simplicity
- 👥 Team-friendly
- 📱 Accessible from any device
- 🎨 Visual feedback
- 📊 Dashboard view

---

## 🚀 Getting Started

### Prerequisites
1. MCP servers running
2. Python backend running
3. Frontend server running

### Start Servers

**Step 1: Start MCP Servers**
```bash
./scripts/start_servers.sh
# Starts: Embed (8001), Query (8002), TFNR (8003)
```

**Step 2: Start Backend**
```bash
# Option 1: Direct
python clients/web_gateway.py

# Option 2: Custom port
python clients/web_gateway.py --port 5000

# Option 3: Debug mode
python clients/web_gateway.py --debug
```

**Step 3: Start Frontend**
```bash
cd frontend
python3 -m http.server 3000
```

### Access Web Interface
Open browser to: **http://localhost:3000**

---

## 🎨 User Interface

### Main Layout

```
┌─────────────────────────────────────────────────────────────┐
│  🤖 MCP Client - Web Interface              [Status: ✅]   │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │    Chat     │  │   Search    │  │   TFNR      │        │
│  └─────────────┘  └─────────────┘  └─────────────┘        │
│                                                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │  Documents  │  │   Settings  │  │   Help      │        │
│  └─────────────┘  └─────────────┘  └─────────────┘        │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### Navigation Tabs

**1. Chat Tab** 💬
- AI chatbot interface
- Ask questions in natural language
- Multi-turn conversations
- Context-aware responses

**2. Search Tab** 🔍
- Semantic document search
- AI-powered answers
- Source citations
- Relevance scoring

**3. TFNR Tab** 🔐
- Login/logout
- API operations
- Smart discovery
- Request preview

**4. Documents Tab** 📄
- Upload documents
- List embedded files
- Delete documents
- View statistics

**5. Settings Tab** ⚙️
- LLM provider selection
- API key configuration
- Server settings
- Theme options

**6. Status Tab** 📊
- Server health
- Connection status
- Performance metrics
- Error logs

---

## 💬 Features in Detail

### Feature 1: AI Chat

**Purpose**: Ask questions and get AI answers

**How to Use**:
1. Click **Chat** tab
2. Type your question
3. Press **Send** or hit Enter
4. AI responds with answer

**Example Questions**:
```
- "How do I authenticate with TFNR?"
- "What is the sessions API?"
- "Explain toll free number reservation"
- "Show me all available APIs"
```

**Features**:
- ✅ Natural language understanding
- ✅ Context from previous messages
- ✅ Code examples in responses
- ✅ Clear/reset conversation

---

### Feature 2: Semantic Search

**Purpose**: Search documents with AI explanation

**How to Use**:
1. Click **Search** tab
2. Enter search query
3. Click **Search**
4. View results + AI summary

**Example Searches**:
```
- "toll free number API"
- "session management"
- "authentication methods"
- "reservation process"
```

**Results Show**:
- 📄 Matching document chunks
- 📊 Relevance scores
- 📝 Source file paths
- 💡 AI-generated summary

---

### Feature 3: TFNR Operations

**Purpose**: Execute TFNR API calls via browser

**Login Flow**:
1. Click **TFNR** tab
2. Click **Login** button
3. Enter credentials:
   - Username: BROPRRIT
   - Password: [your password]
4. Click **Submit**
5. ✅ Logged in (token saved)

**Execute Smart API Call**:
1. Select **Smart Execution**
2. Enter natural language query:
   - "list all sessions"
   - "get toll free number details"
3. Fill parameters (if needed):
   - tfn: 8001234567
4. Click **Execute**
5. View results

**Preview Request (Dry-Run)**:
1. Select **Preview Mode**
2. Enter query
3. Fill parameters
4. Click **Preview**
5. See generated request JSON
6. Click **Execute** to run

**Direct API Call**:
1. Select **Direct Mode**
2. Choose endpoint: `/sessions`
3. Choose method: `GET`
4. Fill parameters
5. Click **Execute**

---

### Feature 4: Document Management

**Purpose**: Manage embedded documents

**Upload Document**:
1. Click **Documents** tab
2. Click **Upload** button
3. Select file (PDF, DOCX, TXT, JSON)
4. Click **Submit**
5. ✅ Document processed and embedded

**List Documents**:
1. Click **Documents** tab
2. Click **List Documents**
3. View:
   - File paths
   - Chunk counts
   - Total statistics

**Delete Document**:
1. Click **Documents** tab
2. Find document in list
3. Click **Delete** button
4. Confirm deletion
5. ✅ Document removed

---

## 🎯 Common Tasks

### Task 1: Quick TFNR Query

**Goal**: List all TFNR sessions

**Steps**:
1. Navigate to **TFNR** tab
2. Click **Login**
3. Enter BROPRRIT / password
4. Click **Submit**
5. Select **Smart Execution**
6. Enter: "list all sessions"
7. Click **Execute**
8. View session list

**Time**: ~30 seconds

---

### Task 2: Search Documentation

**Goal**: Find information about toll free numbers

**Steps**:
1. Navigate to **Search** tab
2. Enter: "toll free number reservation"
3. Click **Search**
4. Read AI summary
5. Click on sources to see details

**Time**: ~10 seconds

---

### Task 3: Add Documentation

**Goal**: Add new API documentation

**Steps**:
1. Navigate to **Documents** tab
2. Click **Upload**
3. Browse to file: `new_api_docs.pdf`
4. Click **Submit**
5. Wait for processing (progress bar)
6. ✅ Confirmation: "Added 23 chunks"

**Time**: ~20 seconds (depends on file size)

---

### Task 4: Interactive Chat

**Goal**: Learn about TFNR APIs

**Steps**:
1. Navigate to **Chat** tab
2. Ask: "What APIs are available?"
3. Read response
4. Ask follow-up: "How do sessions work?"
5. Continue conversation
6. Click **Clear** when done

**Time**: Variable

---

## 🖥️ Screenshots Guide

### Homepage
```
┌──────────────────────────────────────────────────┐
│  🤖 MCP Client                    Status: ✅     │
├──────────────────────────────────────────────────┤
│                                                  │
│  [Chat] [Search] [TFNR] [Documents] [Settings]  │
│                                                  │
│  Welcome to MCP Client!                         │
│                                                  │
│  Quick Actions:                                 │
│  • Start chatting with AI                       │
│  • Search documentation                         │
│  • Execute TFNR APIs                            │
│  • Manage documents                             │
│                                                  │
│  Server Status:                                 │
│  ✅ Embed Server   (8001)                       │
│  ✅ Query Server   (8002)                       │
│  ✅ TFNR Server    (8003)                       │
│                                                  │
└──────────────────────────────────────────────────┘
```

### Chat Interface
```
┌──────────────────────────────────────────────────┐
│  Chat Tab                         [Clear] [Send] │
├──────────────────────────────────────────────────┤
│                                                  │
│  You: How do I authenticate with TFNR?          │
│                                                  │
│  🤖 AI: To authenticate with TFNR, you need to: │
│  1. Use the tfnr_login endpoint                 │
│  2. Provide your username and password          │
│  3. You'll receive an OAuth token               │
│  4. Use this token in subsequent requests       │
│                                                  │
│  You: Can you show me an example?               │
│                                                  │
│  🤖 AI: Sure! Here's an example:                │
│  ```json                                        │
│  {                                              │
│    "username": "BROPRRIT",                      │
│    "password": "your_password"                  │
│  }                                              │
│  ```                                            │
│                                                  │
│  ┌────────────────────────────────────────────┐ │
│  │ Type your message...              [Send]   │ │
│  └────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────┘
```

### TFNR Tab
```
┌──────────────────────────────────────────────────┐
│  TFNR Tab                    Status: Logged In   │
├──────────────────────────────────────────────────┤
│                                                  │
│  Authentication:                                │
│  ✅ Logged in as: BROPRRIT                      │
│  [Logout]                                       │
│                                                  │
│  ─────────────────────────────────────────────  │
│                                                  │
│  API Execution Mode:                            │
│  ⭕ Smart Discovery                             │
│  ⚪ Preview Only                                │
│  ⚪ Direct Call                                 │
│                                                  │
│  Query:                                         │
│  ┌────────────────────────────────────────────┐ │
│  │ list all sessions                          │ │
│  └────────────────────────────────────────────┘ │
│                                                  │
│  Parameters (optional):                         │
│  ┌────────────────────────────────────────────┐ │
│  │ {}                                         │ │
│  └────────────────────────────────────────────┘ │
│                                                  │
│  [Execute]                                      │
│                                                  │
│  ─────────────────────────────────────────────  │
│                                                  │
│  Result:                                        │
│  ```json                                        │
│  {                                              │
│    "sessions": [...]                            │
│  }                                              │
│  ```                                            │
└──────────────────────────────────────────────────┘
```

---

## 🔧 Advanced Features

### Custom LLM Selection

**Access**: Settings Tab → LLM Provider

**Options**:
- **Phi3 Mini** (Local, Free) - Default
- **OpenAI GPT-4** (Cloud, API key required)
- **Groq Llama** (Cloud, Fast)
- **Claude** (Anthropic)
- **Gemini** (Google)

**Configuration**:
1. Click **Settings**
2. Select LLM provider
3. Enter API key (if needed)
4. Click **Save**
5. ✅ LLM updated

---

### Theme Selection

**Access**: Settings Tab → Theme

**Options**:
- 🌞 Light Mode
- 🌙 Dark Mode
- 🎨 Auto (follows system)

---

### Export Results

**Feature**: Download search results or API responses

**How**:
1. Execute search or API call
2. Click **Export** button
3. Choose format:
   - JSON
   - CSV
   - TXT
4. File downloads automatically

---

## 🚨 Troubleshooting

### Issue 1: Cannot Connect to Backend

**Symptoms**:
- "Failed to connect" errors
- Blank page
- Loading forever

**Solutions**:
```bash
# Check if backend is running
curl http://localhost:5000/api/health

# If not running, start it
python clients/web_gateway.py

# Check correct port
# Frontend expects backend on port 5000
```

---

### Issue 2: Login Failed

**Symptoms**:
- "Invalid credentials"
- "Authentication failed"

**Solutions**:
1. Verify username/password
2. Check TFNR API is accessible
3. Check backend logs:
   ```bash
   # Backend should show auth attempts
   ```
4. Try again with correct credentials

---

### Issue 3: Search Returns No Results

**Symptoms**:
- Empty search results
- "No documents found"

**Solutions**:
1. Check documents are embedded:
   - Go to **Documents** tab
   - Click **List Documents**
   - Verify files are listed

2. If no documents:
   - Upload documents first
   - Wait for processing

3. Try broader search terms

---

### Issue 4: Servers Not Healthy

**Symptoms**:
- Red status indicators
- "Server unavailable"

**Solutions**:
```bash
# Check MCP servers
./scripts/start_servers.sh

# Verify they're running
curl http://localhost:8001/health  # Embed
curl http://localhost:8002/health  # Query
curl http://localhost:8003/health  # TFNR

# Check status in browser
# Go to Status tab
```

---

### Issue 5: Slow Response

**Symptoms**:
- Long wait times
- Timeout errors

**Solutions**:
1. **Check network**:
   - Is backend reachable?
   - Any proxy issues?

2. **Check LLM provider**:
   - Cloud LLMs need internet
   - Try local phi3mini

3. **Check document count**:
   - Too many documents?
   - Search takes longer

4. **Optimize**:
   - Reduce top_k in searches
   - Use more specific queries

---

## 💡 Tips & Best Practices

### Tip 1: Use Smart Discovery
Don't memorize API endpoints - just describe what you want:
```
✅ "list all sessions"
✅ "get toll free number details"
❌ "GET /sessions" (works but unnecessary)
```

### Tip 2: Preview Before Execute
For important operations:
1. Use **Preview Mode**
2. Review generated request
3. Then execute

### Tip 3: Search Before Asking
1. Search documentation first
2. If not found, use chat
3. Chat has context from search

### Tip 4: Keep Documents Updated
1. Regularly update API documentation
2. Delete old versions
3. Re-embed updated files

### Tip 5: Monitor Server Health
1. Check **Status** tab regularly
2. Green = healthy
3. Red = investigate

---

## 📚 Related Documentation

- [Web Gateway](../clients/web_gateway.md) - Backend API reference
- [CLI Usage](cli_usage.md) - Command-line interface
- [API Testing](api_testing.md) - Testing guide
- [System Overview](../architecture/system_overview.md) - Architecture

---

## 📊 Quick Reference

### URLs
- Frontend: http://localhost:3000
- Backend: http://localhost:5000
- API Docs: http://localhost:5000/api/health

### Default Ports
- Frontend: 3000
- Backend: 5000
- Embed Server: 8001
- Query Server: 8002
- TFNR Server: 8003

### Quick Start
```bash
# 1. Start MCP servers
./scripts/start_servers.sh

# 2. Start backend
python clients/web_gateway.py

# 3. Start frontend
cd frontend && python3 -m http.server 3000

# 4. Open browser
# http://localhost:3000
```

### Supported Files
- ✅ PDF (.pdf)
- ✅ DOCX (.docx)
- ✅ Text (.txt)
- ✅ JSON (.json)

---

**Status**: Production Ready ✅  
**Browser**: Chrome, Firefox, Safari, Edge  
**Mobile**: Responsive design ✅  
**Authentication**: TFNR OAuth2
