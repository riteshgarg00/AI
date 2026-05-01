# 🏗️ System Overview

> **Complete architectural overview of the TFNR MCP System**

---

## 📋 Table of Contents
- [Introduction](#introduction)
- [High-Level Architecture](#high-level-architecture)
- [Component Overview](#component-overview)
- [Technology Stack](#technology-stack)
- [Design Principles](#design-principles)
- [System Layers](#system-layers)

---

## 🎯 Introduction

The TFNR MCP System is a **Model Context Protocol (MCP)** based application that provides:
- **Semantic search** over TFNR API documentation
- **Smart API discovery** using natural language
- **Automated API execution** with parameter validation
- **Multi-interface access**: CLI, Web, GitHub Copilot

### Core Purpose
Enable users to interact with TFNR APIs using natural language instead of remembering complex endpoint names, parameters, and authentication flows.

---

## 🏛️ High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACES                          │
│  ┌──────────┐    ┌──────────┐    ┌─────────────────────────┐  │
│  │   CLI    │    │   Web    │    │   GitHub Copilot        │  │
│  │Interface │    │ Browser  │    │   (VS Code Extension)   │  │
│  └────┬─────┘    └────┬─────┘    └───────────┬─────────────┘  │
└───────┼───────────────┼─────────────────────┼─────────────────┘
        │               │                     │
        └───────────────┴──────────────┬──────┘
                                       │
┌─────────────────────────────────────▼─────────────────────────┐
│                      CLIENT LAYER                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │ LLM Manager  │  │  Security    │  │  MCP Connector   │   │
│  │              │  │  Manager     │  │                  │   │
│  └──────────────┘  └──────────────┘  └──────────────────┘   │
│         ┌───────────────────────────────────┐                 │
│         │     Unified Client (Orchestrator) │                 │
│         └───────────────┬───────────────────┘                 │
└─────────────────────────┼─────────────────────────────────────┘
                          │
        ┌─────────────────┼─────────────────┐
        │                 │                 │
┌───────▼────────┐  ┌─────▼──────┐  ┌──────▼──────┐
│ Embed Server   │  │Query Server│  │TFNR Server  │
│  (Port 8001)   │  │ (Port 8002)│  │ (Port 8003) │
│                │  │            │  │             │
│ HTTP + stdio   │  │HTTP + stdio│  │HTTP + stdio │
└───────┬────────┘  └─────┬──────┘  └──────┬──────┘
        │                 │                 │
┌───────▼─────────────────▼─────────────────▼──────┐
│              CORE UTILITIES                       │
│  ┌──────────────┐  ┌─────────────────────────┐  │
│  │  DB Client   │  │  TFNR Authenticator     │  │
│  │  (ChromaDB)  │  │  (OAuth2)               │  │
│  └──────────────┘  └─────────────────────────┘  │
└───────────────────────────────────────────────────┘
        │                         │
┌───────▼──────────┐    ┌─────────▼──────────────┐
│   ChromaDB       │    │   TFNR Registry API    │
│ (Vector Store)   │    │  (External Service)    │
└──────────────────┘    └────────────────────────┘
```

---

## 🧩 Component Overview

### 1. **User Interfaces** (3 options)
- **CLI** (`cli_interface.py`): Command-line chatbot
- **Web** (`web_gateway.py` + `frontend/`): Browser-based interface
- **Copilot**: GitHub Copilot integration via stdio servers

### 2. **Client Layer** (Modular microservices-style)
- **LLM Manager**: Manages AI providers (OpenAI, Groq, Phi3, Claude, Gemini)
- **Security Manager**: Handles authentication and authorization
- **MCP Connector**: Communicates with MCP servers
- **Unified Client**: Orchestrates all components
- **Web Gateway**: Optional REST API wrapper

### 3. **MCP Servers** (6 servers: 3 HTTP + 3 stdio)
- **Embed**: Document embedding and storage
- **Query**: Semantic search over documents
- **TFNR**: Smart API discovery and execution

### 4. **Core Utilities**
- **DB Client**: ChromaDB vector database interface
- **TFNR Authenticator**: OAuth2 authentication with session management
- **HTTP-to-stdio Bridge**: Protocol conversion (if needed)

### 5. **Data Layer**
- **ChromaDB**: Vector database for semantic search
- **TFNR Registry**: External TFNR API service

---

## 🛠️ Technology Stack

### Languages
- **Python 3.10+**: Primary language
- **JavaScript**: Frontend (HTML/CSS/JS)

### Frameworks & Libraries
- **FastMCP**: MCP protocol implementation
- **Flask**: Web server (optional gateway)
- **ChromaDB**: Vector database
- **Sentence Transformers**: Embedding model (`all-MiniLM-L6-v2`)
- **Requests**: HTTP client
- **Pydantic**: Data validation

### AI/ML
- **OpenAI GPT-4**: Smart features
- **Groq**: Fast inference
- **Phi3Mini**: Local inference
- **Claude/Gemini**: Alternative providers
- **SentenceTransformers**: Embeddings

### Protocols
- **MCP (Model Context Protocol)**: Primary protocol
- **HTTP**: Web transport
- **stdio**: Process communication (Copilot)
- **OAuth2**: Authentication

---

## 🎨 Design Principles

### 1. **Modularity**
- Each component has a single responsibility
- Components can be added/removed independently
- Clear interfaces between layers

### 2. **Protocol Agnostic**
- Servers support both HTTP and stdio
- Same functionality via CLI, Web, or Copilot
- Protocol conversion when needed

### 3. **Intelligence in Servers**
- Smart features (API discovery, execution) in MCP servers
- Clients are thin orchestrators
- Consistent experience across interfaces

### 4. **Security First**
- Authentication required for TFNR operations
- Token management with auto-refresh
- Session override handling

### 5. **Extensibility**
- Easy to add new LLM providers
- Simple to add new MCP servers
- Pluggable authentication methods

### 6. **Testability**
- Comprehensive test suites
- Both HTTP and stdio tested
- Isolated component testing

---

## 📊 System Layers

### Layer 1: Presentation
**Purpose**: User interaction  
**Components**: CLI, Web UI, Copilot extension  
**Technology**: Python (CLI), HTML/CSS/JS (Web), VS Code API (Copilot)

### Layer 2: Application
**Purpose**: Business logic orchestration  
**Components**: Unified Client, LLM Manager, Security Manager  
**Technology**: Python, Pydantic

### Layer 3: Service
**Purpose**: Specialized operations  
**Components**: Embed, Query, TFNR MCP servers  
**Technology**: FastMCP, Python

### Layer 4: Core
**Purpose**: Shared utilities  
**Components**: DB Client, TFNR Authenticator  
**Technology**: Python, ChromaDB, OAuth2

### Layer 5: Data
**Purpose**: Persistence and external APIs  
**Components**: ChromaDB, TFNR Registry API  
**Technology**: ChromaDB, REST APIs

---

## 🔄 Request Flow Example

**User Query**: "Get toll free number details for 8001234567"

1. **User** → Inputs query via CLI/Web/Copilot
2. **Unified Client** → Receives request
3. **Security Manager** → Validates authentication
4. **MCP Connector** → Routes to TFNR server (port 8003)
5. **TFNR Server** → 
   - Uses LLM to parse natural language
   - Discovers matching API endpoint
   - Validates parameters
   - Constructs HTTP request
6. **TFNR Authenticator** → Adds OAuth2 token
7. **TFNR Registry API** → Executes request
8. **Response** → Returns through stack to user

---

## 📈 Scalability Considerations

### Horizontal Scaling
- MCP servers can run on different ports/machines
- Multiple client instances can connect
- Load balancing possible

### Vertical Scaling
- ChromaDB supports large document collections
- Model inference optimized
- Connection pooling implemented

### Performance
- Vector search: O(log n) with HNSW index
- Token caching to reduce API calls
- Session persistence to minimize auth overhead

---

## 🔐 Security Architecture

### Authentication Flow
1. User provides credentials (username/password or saved)
2. TFNR Authenticator requests OAuth2 token
3. Token stored with expiry timestamp
4. Auto-refresh before expiry
5. Session override handling for concurrent logins

### Authorization
- Permission checking (placeholder)
- Tool access control (placeholder)
- Rate limiting (placeholder)

### Data Security
- Credentials encrypted at rest
- Tokens never logged
- HTTPS for external API calls

---

## 🧪 Testing Strategy

### Unit Tests
- Individual component testing
- Mock external dependencies
- Fast execution

### Integration Tests
- Component interaction testing
- Real database (ChromaDB)
- Real model inference

### End-to-End Tests
- Full workflow testing
- All interfaces (HTTP, stdio)
- Real TFNR API (staging)

---

## 📝 Configuration Management

### Environment-Based
- `api_key.env`: Credentials and tokens
- Environment variables for LLM API keys

### Static Configuration
- `config/mcp_servers.json`: Server definitions
- `.vscode/settings.json`: IDE integration

### Runtime Configuration
- Command-line arguments
- Web UI settings
- Copilot configuration

---

## 🚀 Deployment Architecture

### Development
```
Local Machine
├── All servers on localhost
├── ChromaDB in ./chromadb/
└── Model in local folder
```

### Production
```
Server Infrastructure
├── MCP Servers: Docker containers
├── ChromaDB: Persistent volume
├── Model: Shared volume
├── Load Balancer: NGINX
└── Monitoring: Prometheus/Grafana
```

---

## 🔗 Related Documentation

- [Data Flow](data_flow.md) - Detailed data movement
- [MCP Protocol](mcp_protocol.md) - Protocol specification
- [Smart Features](smart_features.md) - AI capabilities

---

**Next Steps**: Read [Data Flow](data_flow.md) to understand how data moves through the system.
