# Quick Start Guide
**PowerPoint Presentation - Getting Started in 15 Minutes**

---

## Slide 1: Title Slide
**MCP Server Project**  
**Quick Start Guide - From Zero to Running**

*Audience: Developers*  
*Time Required: 15 minutes*  
*Difficulty: Beginner*

---

## Slide 2: What You'll Learn

### In 15 Minutes You'll:
✅ Install all dependencies  
✅ Start all 3 servers  
✅ Run your first search  
✅ Understand basic operations  

### Prerequisites
- Python 3.10+ installed
- Git installed
- 1GB free disk space
- Internet connection

---

## Slide 3: Step 1 - Clone Repository (1 min)

### Command
```bash
git clone https://github.com/riteshgarg0/AI.git
cd AI
git checkout Latest-Code
cd MCPClientServer
```

### Verify
```bash
ls -la
# You should see:
# - embed_mcp_http.py
# - query_mcp_http.py
# - tfnr_mcp_http.py
# - requirements.txt
# - chromadb/
```

✅ **Checkpoint**: Files visible

---

## Slide 4: Step 2 - Create Virtual Environment (2 min)

### Commands
```bash
# Create virtual environment
python3 -m venv .venv

# Activate it
source .venv/bin/activate  # Linux/Mac
# OR
.venv\Scripts\activate     # Windows

# Verify
which python
# Should show: .venv/bin/python
```

### Why Virtual Environment?
✅ Isolated dependencies  
✅ No conflicts with system Python  
✅ Easy cleanup  

✅ **Checkpoint**: Virtual environment active

---

## Slide 5: Step 3 - Install Dependencies (3 min)

### Command
```bash
pip install -r requirements.txt
```

### What's Being Installed?
- fastapi (web framework)
- uvicorn (server)
- chromadb (vector database)
- sentence-transformers (AI model)
- httpx (HTTP client)
- ... and 6 more packages

### Verify
```bash
pip list | grep -E "fastapi|chromadb|sentence"
# Should show all installed
```

✅ **Checkpoint**: Dependencies installed

---

## Slide 6: Step 4 - Start Embed Server (1 min)

### Command
```bash
python embed_mcp_http.py &
```

### What Happens
```
Loading embedding model...
Model loaded: all-MiniLM-L6-v2
Starting server on port 8001...
Server ready!
```

### Verify
```bash
curl http://localhost:8001/health

# Response:
{"status":"healthy","service":"embed-service"}
```

✅ **Checkpoint**: Embed server running on port 8001

---

## Slide 7: Step 5 - Start Query Server (1 min)

### Command
```bash
python query_mcp_http.py &
```

### What Happens
```
Loading embedding model...
Connecting to ChromaDB...
Starting server on port 8002...
Server ready!
```

### Verify
```bash
curl http://localhost:8002/health

# Response:
{"status":"healthy","service":"query-service"}
```

✅ **Checkpoint**: Query server running on port 8002

---

## Slide 8: Step 6 - Start TFNR Server (1 min)

### Command
```bash
python tfnr_mcp_http.py &
```

### What Happens
```
Loading TFNR APIs from docs/TFNR_APIs_Admin.json...
Loaded 503 APIs
Starting server on port 8003...
Server ready!
```

### Verify
```bash
curl http://localhost:8003/health

# Response:
{"status":"healthy","service":"tfnr-service"}
```

✅ **Checkpoint**: TFNR server running on port 8003

---

## Slide 9: Step 7 - Verify All Servers (1 min)

### Check All Three
```bash
# Quick health check script
for port in 8001 8002 8003; do
  echo "Port $port:"
  curl -s http://localhost:$port/health | jq .status
done

# Expected output:
Port 8001:
"healthy"
Port 8002:
"healthy"
Port 8003:
"healthy"
```

✅ **Checkpoint**: All 3 servers healthy

---

## Slide 10: Step 8 - Your First Search (2 min)

### Search for "customer"
```bash
curl -X POST http://localhost:8002/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "semantic_search",
      "arguments": {
        "query": "customer",
        "n_results": 3
      }
    }
  }'
```

### Expected Result
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "content": [{
      "text": "Found 3 results:\n\n1. Create Customer (Score: 0.89)\n2. Update Customer (Score: 0.85)\n3. Delete Customer (Score: 0.82)"
    }]
  }
}
```

✅ **Checkpoint**: Search working!

---

## Slide 11: Step 9 - Discover APIs (1 min)

### Find Payment APIs
```bash
curl -X POST http://localhost:8003/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/call",
    "params": {
      "name": "tfnr_api_discover",
      "arguments": {
        "query": "payment processing",
        "limit": 5
      }
    }
  }'
```

### You Should See
5 most relevant payment APIs with:
- API names
- Endpoints
- Methods (GET/POST/etc)
- Similarity scores

✅ **Checkpoint**: API discovery working!

---

## Slide 12: Step 10 - Add Your Own Document (1 min)

### Create a Test File
```bash
echo "This is a test document about customer orders." > test.txt
```

### Add to Database
```bash
curl -X POST http://localhost:8001/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
      "name": "add_file",
      "arguments": {
        "filepath": "test.txt"
      }
    }
  }'
```

### Verify
Search for it:
```bash
curl -X POST http://localhost:8002/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 4,
    "method": "tools/call",
    "params": {
      "name": "semantic_search",
      "arguments": {"query": "orders", "n_results": 1}
    }
  }'
```

✅ **Checkpoint**: Document added and searchable!

---

## Slide 13: What Just Happened?

### Behind the Scenes (15 min)

1. **Cloned Repo** (1 min)
   - Downloaded code and data

2. **Set Up Environment** (5 min)
   - Virtual environment
   - Dependencies installed

3. **Started Servers** (3 min)
   - Embed: Document embedding
   - Query: Semantic search
   - TFNR: API discovery

4. **Tested Features** (6 min)
   - Searched documents
   - Discovered APIs
   - Added new document

### Total: 15 minutes ⏱️

---

## Slide 14: Common Commands

### Start Servers
```bash
# Start all in background
python embed_mcp_http.py &
python query_mcp_http.py &
python tfnr_mcp_http.py &
```

### Stop Servers
```bash
# Stop all
pkill -f "mcp_http.py"
```

### Health Check
```bash
# Check all servers
for port in 8001 8002 8003; do
  curl http://localhost:$port/health
done
```

### View Logs
```bash
# If started in background
tail -f /tmp/*.log
```

---

## Slide 15: Available Tools

### Embed Service (8001)
| Tool | Purpose |
|------|---------|
| `list_documents` | List all documents |
| `add_file` | Add new document |
| `remove_file` | Remove document |
| `clear_database` | Clear all |
| `reembed_file` | Re-embed document |

### Query Service (8002)
| Tool | Purpose |
|------|---------|
| `semantic_search` | Search documents |
| `document_stats` | Database stats |

### TFNR Service (8003)
| Tool | Purpose |
|------|---------|
| `tfnr_api_discover` | Find APIs |
| `tfnr_api_details` | Get API details |
| `tfnr_api_call` | Execute API |
| `generate_api_request` | Generate request |
| `execute_api_call` | Execute generated |

---

## Slide 16: Example Workflow

### Scenario: Find and Use an API

**Step 1**: Discover API
```bash
curl ... tfnr_api_discover ... "create customer"
```

**Step 2**: Get Details
```bash
curl ... tfnr_api_details ... "Create Customer"
```

**Step 3**: Generate Request
```bash
curl ... generate_api_request ...
```

**Step 4**: Execute
```bash
curl ... execute_api_call ...
```

**Total Time**: < 2 minutes  
**vs Manual**: 20+ minutes

---

## Slide 17: Tips & Tricks

### Tip 1: Use jq for Pretty JSON
```bash
curl ... | jq .
# Formats JSON beautifully
```

### Tip 2: Save Common Queries
```bash
# Save to file
cat > search.json << EOF
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "semantic_search",
    "arguments": {"query": "customer", "n_results": 5}
  }
}
EOF

# Use it
curl -X POST http://localhost:8002/mcp \
  -H "Content-Type: application/json" \
  -d @search.json
```

### Tip 3: Create Aliases
```bash
alias search='curl -X POST http://localhost:8002/mcp -H "Content-Type: application/json" -d'
alias apis='curl -X POST http://localhost:8003/mcp -H "Content-Type: application/json" -d'
```

---

## Slide 18: Troubleshooting

### Problem: Port Already in Use
```bash
# Find process using port
lsof -i :8001

# Kill it
kill -9 <PID>
```

### Problem: Module Not Found
```bash
# Ensure virtual environment is active
source .venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Problem: ChromaDB Error
```bash
# Clear and restart
rm -rf chromadb/
python embed_mcp_http.py
```

### Problem: Slow Response
```bash
# Check server load
top

# Restart servers
pkill -f "mcp_http.py"
python embed_mcp_http.py &
# ... start others
```

---

## Slide 19: Next Steps

### Learn More
📖 **Documentation**: `/docs/knowledge-transfer/`  
🛠️ **Tools Reference**: `/docs/knowledge-transfer/tools/`  
🏗️ **Architecture**: `/docs/knowledge-transfer/architecture/`  

### Advanced Features
1. **Run Tests**: `python comprehensive_test.py`
2. **stdio Servers**: MCP native integration
3. **Custom Tools**: Add your own tools
4. **Microservices**: Scale to production

### Try These
- Search for "authentication"
- Discover "order APIs"
- Add your own documents
- Check database stats

---

## Slide 20: Quick Reference Card

### Server URLs
```
Embed:  http://localhost:8001
Query:  http://localhost:8002
TFNR:   http://localhost:8003
```

### Basic Search Template
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "semantic_search",
    "arguments": {
      "query": "YOUR_QUERY",
      "n_results": 5
    }
  }
}
```

### Health Check
```bash
curl http://localhost:800[1-3]/health
```

### Stop All
```bash
pkill -f "mcp_http.py"
```

---

## Slide 21: You're Ready! 🚀

### What You Accomplished
✅ Installed MCP Server system  
✅ Started all 3 services  
✅ Ran semantic search  
✅ Discovered APIs  
✅ Added documents  

### You Can Now
✅ Search 503 TFNR APIs  
✅ Find documents semantically  
✅ Discover endpoints  
✅ Generate API requests  

### Time Spent
⏱️ 15 minutes setup  
💡 Lifetime of productivity  

**Welcome to intelligent API discovery!**

---

## Slide 22: Help & Support

### Get Help
📧 **Email**: [Contact]  
💬 **Slack**: #mcp-server  
🐛 **GitHub Issues**: Report bugs  
📚 **Documentation**: Full guides available  

### Resources
- **README**: `/README.md`
- **Knowledge Transfer**: `/docs/knowledge-transfer/`
- **Examples**: `/docs/knowledge-transfer/clients/03-client-examples.md`
- **Troubleshooting**: `/docs/knowledge-transfer/operations/06-troubleshooting.md`

---

**End of Quick Start Guide**

*You're now ready to explore!* 🎉

*Next: See `/docs/presentations/03-features-demo.md` for advanced features*
