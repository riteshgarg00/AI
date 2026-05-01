# 🌐 Web Gateway

> **Flask REST API wrapper that exposes UnifiedMCPClient as web service**

**File**: `clients/web_gateway.py` (182 lines)

---

## 📋 Table of Contents
- [Overview](#overview)
- [Purpose](#purpose)
- [Architecture](#architecture)
- [API Endpoints](#api-endpoints)
- [Usage Examples](#usage-examples)
- [Frontend Integration](#frontend-integration)
- [Deployment](#deployment)

---

## 🎯 Overview

**Web Gateway** is a Flask-based REST API that wraps the UnifiedMCPClient, making it accessible from web browsers and HTTP clients.

### What It Does
- ✅ Exposes UnifiedMCPClient as REST API
- ✅ Handles CORS for browser access
- ✅ JSON request/response format
- ✅ Authentication endpoints
- ✅ Tool execution endpoints
- ✅ AI chat and search endpoints
- ✅ Health and status checks

### What It Does NOT Do
- ❌ No frontend UI (serves API only, frontend is separate)
- ❌ No session storage (stateless, relies on client state)
- ❌ No WebSocket support (HTTP only)
- ❌ No request logging (add if needed)

---

## 🏗️ Architecture

### Class Structure
```python
class WebGateway:
    def __init__(self, client=None, port=5000):
        self.app = Flask(__name__)
        CORS(self.app)  # Enable browser access
        self.client = client or UnifiedMCPClient()
        self.port = port
        self._register_routes()
    
    def run(self, debug=False):
        # Start Flask server
```

### Component Relationship
```
Web Browser/HTTP Client
    ↓ (HTTP POST/GET)
Flask App (WebGateway)
    ↓
UnifiedMCPClient
    ↓
MCP Servers
```

### Request Flow
```
1. Browser → HTTP Request → Flask Route
2. Flask → Parse JSON → Call UnifiedMCPClient method
3. UnifiedMCPClient → Execute operation
4. Flask ← JSON Response ← Return result
5. Browser ← HTTP Response ← Display to user
```

---

## 🔧 API Endpoints

### 1. Health Check
**Endpoint**: `GET /api/health`

**Description**: Check health of all MCP servers

**Request**: None required

**Response**:
```json
{
  "embed": {
    "status": "healthy",
    "server": "Embed Server",
    "port": 8001
  },
  "query": {
    "status": "healthy",
    "server": "Query Server",
    "port": 8002
  },
  "tfnr": {
    "status": "healthy",
    "server": "TFNR Server",
    "port": 8003
  }
}
```

**Example**:
```bash
curl http://localhost:5000/api/health
```

---

### 2. Authentication - Login
**Endpoint**: `POST /api/auth/login`

**Description**: Authenticate with TFNR credentials

**Request**:
```json
{
  "username": "BROPRRIT",
  "password": "your_password",
  "save_credentials": true
}
```

**Response**:
```json
{
  "success": true,
  "message": "Login successful",
  "session": {
    "username": "BROPRRIT",
    "authenticated": true,
    "token_expires": "2026-05-01T15:30:00Z"
  }
}
```

**Example**:
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "BROPRRIT",
    "password": "password"
  }'
```

---

### 3. Authentication - Logout
**Endpoint**: `POST /api/auth/logout`

**Description**: End authentication session

**Request**:
```json
{
  "remove_credentials": false
}
```

**Response**:
```json
{
  "success": true,
  "message": "Logged out successfully"
}
```

**Example**:
```bash
curl -X POST http://localhost:5000/api/auth/logout \
  -H "Content-Type: application/json" \
  -d '{}'
```

---

### 4. Authentication - Status
**Endpoint**: `GET /api/auth/status`

**Description**: Check current authentication status

**Request**: None required

**Response**:
```json
{
  "authenticated": true,
  "session": {
    "username": "BROPRRIT",
    "authenticated": true,
    "token_expires": "2026-05-01T15:30:00Z"
  }
}
```

**Example**:
```bash
curl http://localhost:5000/api/auth/status
```

---

### 5. Tool Execution
**Endpoint**: `POST /api/tools/call`

**Description**: Execute any MCP tool

**Request**:
```json
{
  "server": "query",
  "tool": "semantic_search",
  "arguments": {
    "query": "toll free number API",
    "top_k": 5
  }
}
```

**Response**:
```json
{
  "success": true,
  "result": {
    "results": [
      {
        "text": "Document text...",
        "distance": 0.234,
        "metadata": {...}
      }
    ]
  }
}
```

**Examples**:

**Semantic Search**:
```bash
curl -X POST http://localhost:5000/api/tools/call \
  -H "Content-Type: application/json" \
  -d '{
    "server": "query",
    "tool": "semantic_search",
    "arguments": {
      "query": "sessions API",
      "top_k": 3
    }
  }'
```

**List Documents**:
```bash
curl -X POST http://localhost:5000/api/tools/call \
  -H "Content-Type: application/json" \
  -d '{
    "server": "embed",
    "tool": "list_documents",
    "arguments": {}
  }'
```

**TFNR API Call** (requires auth):
```bash
curl -X POST http://localhost:5000/api/tools/call \
  -H "Content-Type: application/json" \
  -d '{
    "server": "tfnr",
    "tool": "execute_api_call",
    "arguments": {
      "query": "list all sessions",
      "user_inputs": {},
      "auth_token": "your_token_here"
    }
  }'
```

---

### 6. List Tools
**Endpoint**: `GET /api/tools/list?server=<server>`

**Description**: Get available tools from a server

**Request Parameters**:
- `server` (optional): 'embed', 'query', or 'tfnr'. If omitted, returns all.

**Response**:
```json
{
  "success": true,
  "tools": {
    "embed": ["add_document", "list_documents", "delete_document"],
    "query": ["semantic_search", "list_documents"],
    "tfnr": ["tfnr_login", "generate_api_request", "execute_api_call", ...]
  }
}
```

**Examples**:
```bash
# All tools
curl http://localhost:5000/api/tools/list

# Specific server
curl http://localhost:5000/api/tools/list?server=query
```

---

### 7. AI Chat
**Endpoint**: `POST /api/chat`

**Description**: Chat with AI (LLM)

**Request**:
```json
{
  "message": "How do I search toll free numbers?",
  "context": "Optional context string"
}
```

**Response**:
```json
{
  "success": true,
  "response": "To search toll free numbers, you can use the..."
}
```

**Example**:
```bash
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Explain the sessions API"
  }'
```

---

### 8. AI-Powered Search
**Endpoint**: `POST /api/search`

**Description**: Semantic search with AI-generated answer

**Request**:
```json
{
  "query": "How do I authenticate with TFNR?",
  "top_k": 3
}
```

**Response**:
```json
{
  "success": true,
  "response": {
    "answer": "AI-generated answer based on search results",
    "sources": [
      {
        "text": "Source document 1...",
        "distance": 0.234
      },
      {
        "text": "Source document 2...",
        "distance": 0.456
      }
    ]
  }
}
```

**Example**:
```bash
curl -X POST http://localhost:5000/api/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the sessions API?",
    "top_k": 5
  }'
```

---

### 9. System Status
**Endpoint**: `GET /api/status`

**Description**: Get overall system status

**Request**: None required

**Response**:
```json
{
  "servers": {
    "embed": "healthy",
    "query": "healthy",
    "tfnr": "healthy"
  },
  "authentication": {
    "authenticated": true,
    "username": "BROPRRIT"
  },
  "llm": {
    "provider": "phi3mini",
    "status": "ready"
  }
}
```

**Example**:
```bash
curl http://localhost:5000/api/status
```

---

## 💻 Usage Examples

### Python - Start Server
```python
from clients.web_gateway import WebGateway
from clients.unified_client import UnifiedMCPClient

# Create client with specific LLM
client = UnifiedMCPClient(llm_provider="groq")

# Create and start gateway
gateway = WebGateway(client=client, port=5000)
gateway.run(debug=True)
```

### Command Line - Start Server
```bash
# Default settings (phi3mini, port 5000)
python clients/web_gateway.py

# Custom LLM and port
python clients/web_gateway.py --llm openai --port 8080

# Debug mode
python clients/web_gateway.py --debug
```

### JavaScript - Frontend Integration
```javascript
// Login
async function login(username, password) {
  const response = await fetch('http://localhost:5000/api/auth/login', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({username, password})
  });
  
  const data = await response.json();
  if (data.success) {
    console.log('Logged in:', data.session);
  }
}

// Search
async function search(query) {
  const response = await fetch('http://localhost:5000/api/search', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({query, top_k: 5})
  });
  
  const data = await response.json();
  console.log('Answer:', data.response.answer);
  console.log('Sources:', data.response.sources);
}

// Call Tool
async function callTool(server, tool, arguments) {
  const response = await fetch('http://localhost:5000/api/tools/call', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({server, tool, arguments})
  });
  
  const data = await response.json();
  return data.result;
}
```

---

## 🎨 Frontend Integration

### HTML/JavaScript Example
```html
<!DOCTYPE html>
<html>
<head>
  <title>MCP Client</title>
</head>
<body>
  <div id="app">
    <h1>MCP Client</h1>
    
    <!-- Login Form -->
    <div id="login">
      <input type="text" id="username" placeholder="Username">
      <input type="password" id="password" placeholder="Password">
      <button onclick="login()">Login</button>
    </div>
    
    <!-- Search -->
    <div id="search">
      <input type="text" id="query" placeholder="Ask a question...">
      <button onclick="search()">Search</button>
      <div id="results"></div>
    </div>
  </div>
  
  <script>
    const API_BASE = 'http://localhost:5000/api';
    
    async function login() {
      const username = document.getElementById('username').value;
      const password = document.getElementById('password').value;
      
      const res = await fetch(`${API_BASE}/auth/login`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({username, password})
      });
      
      const data = await res.json();
      alert(data.message);
    }
    
    async function search() {
      const query = document.getElementById('query').value;
      
      const res = await fetch(`${API_BASE}/search`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({query, top_k: 3})
      });
      
      const data = await res.json();
      document.getElementById('results').innerHTML = 
        `<p>${data.response.answer}</p>`;
    }
  </script>
</body>
</html>
```

### React Example
```jsx
import React, { useState } from 'react';

const API_BASE = 'http://localhost:5000/api';

function App() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState(null);
  
  const search = async () => {
    const res = await fetch(`${API_BASE}/search`, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({query, top_k: 5})
    });
    
    const data = await res.json();
    setResults(data.response);
  };
  
  return (
    <div>
      <input 
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder="Ask a question..."
      />
      <button onClick={search}>Search</button>
      
      {results && (
        <div>
          <p>{results.answer}</p>
          <ul>
            {results.sources.map((src, i) => (
              <li key={i}>{src.text}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
```

---

## 🚀 Deployment

### Development Mode
```bash
# Start with debug enabled
python clients/web_gateway.py --debug

# Access at:
# http://localhost:5000
```

### Production Mode
```bash
# Use production WSGI server (gunicorn)
pip install gunicorn

# Start server
gunicorn -w 4 -b 0.0.0.0:5000 'clients.web_gateway:create_app()'
```

### Docker Deployment
```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY . .
RUN pip install -r requirements.txt

EXPOSE 5000

CMD ["python", "clients/web_gateway.py", "--port", "5000"]
```

### Nginx Reverse Proxy
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location /api {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## 🔒 Security Considerations

### CORS Configuration
```python
# Current: Allow all origins (development only)
CORS(self.app)

# Production: Restrict origins
CORS(self.app, origins=[
    "https://your-domain.com",
    "https://app.your-domain.com"
])
```

### Authentication
```python
# Add token-based auth for API
from functools import wraps

def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token or not validate_token(token):
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated

@self.app.route('/api/tools/call', methods=['POST'])
@require_auth
def call_tool():
    # Protected endpoint
```

### Rate Limiting
```python
from flask_limiter import Limiter

limiter = Limiter(app, key_func=lambda: request.remote_addr)

@self.app.route('/api/chat', methods=['POST'])
@limiter.limit("10 per minute")
def chat():
    # Rate-limited endpoint
```

---

## 🎯 Best Practices

### 1. Error Handling
```python
@self.app.errorhandler(Exception)
def handle_error(e):
    return jsonify({
        'success': False,
        'error': str(e)
    }), 500
```

### 2. Request Validation
```python
@self.app.route('/api/tools/call', methods=['POST'])
def call_tool():
    data = request.json
    
    # Validate required fields
    if not data or 'server' not in data or 'tool' not in data:
        return jsonify({
            'success': False,
            'error': 'Missing required fields'
        }), 400
    
    # Execute
    result = self.client.call_tool(...)
    return jsonify({'success': True, 'result': result})
```

### 3. Logging
```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@self.app.route('/api/tools/call', methods=['POST'])
def call_tool():
    logger.info(f"Tool call: {request.json}")
    result = self.client.call_tool(...)
    logger.info(f"Result: {result}")
    return jsonify(result)
```

---

## 🚨 Common Issues

### Issue 1: CORS Errors
```
Error: Access to fetch blocked by CORS policy

Solution:
- Ensure CORS is enabled: CORS(self.app)
- Check frontend URL matches allowed origins
```

### Issue 2: Port Already in Use
```
Error: Address already in use

Solution:
# Find and kill process
lsof -i :5000
kill -9 <PID>

# Or use different port
python clients/web_gateway.py --port 8080
```

### Issue 3: Connection Refused
```
Error: Failed to fetch from http://localhost:5000

Solution:
1. Check if server is running
2. Verify correct port
3. Check firewall settings
```

---

## 📚 Related Documentation

- [Unified Client](unified_client.md) - Core client logic
- [Web Usage Guide](../usage/web_usage.md) - How to use web interface
- [System Overview](../architecture/system_overview.md) - Architecture

---

## 📊 Quick Reference

### Start Server
```bash
python clients/web_gateway.py [--port 5000] [--llm phi3mini] [--debug]
```

### Key Endpoints
```
GET  /api/health           - Server health
POST /api/auth/login       - Login
POST /api/auth/logout      - Logout
GET  /api/auth/status      - Auth status
POST /api/tools/call       - Execute tool
GET  /api/tools/list       - List tools
POST /api/chat             - AI chat
POST /api/search           - AI search
GET  /api/status           - System status
```

### Environment Variables
```bash
export OPENAI_API_KEY="sk-..."       # For OpenAI LLM
export GROQ_API_KEY="gsk_..."        # For Groq LLM
```

---

**Status**: Production Ready ✅  
**Port**: 5000 (default)  
**Protocol**: HTTP + JSON  
**CORS**: Enabled
