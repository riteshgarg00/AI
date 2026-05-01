# 🤖 LLM Manager

> **Multi-provider Large Language Model management system**

**File**: `clients/llm_manager.py` (157 lines)

---

## 📋 Table of Contents
- [Overview](#overview)
- [Purpose](#purpose)
- [Architecture](#architecture)
- [Supported Providers](#supported-providers)
- [Key Components](#key-components)
- [Usage Examples](#usage-examples)
- [Configuration](#configuration)
- [Testing](#testing)

---

## 🎯 Overview

**LLM Manager** is a unified interface for interacting with multiple Large Language Model providers. It abstracts away provider-specific implementations, allowing seamless switching between different AI services.

### What It Does
- ✅ Manages connections to 5 different LLM providers
- ✅ Provides unified chat interface
- ✅ Handles API key management
- ✅ Supports model selection per provider
- ✅ Error handling and retries

### What It Does NOT Do
- ❌ No authentication (handled by Security Manager)
- ❌ No MCP server communication (handled by MCP Connector)
- ❌ No prompt engineering (user's responsibility)

---

## 🏗️ Architecture

### Class Structure
```python
class LLMManager:
    def __init__(self, provider: str = "phi3mini", model: str = None)
    def chat(self, prompt: str, system_prompt: str = None) -> str
    def _load_api_key(self, provider: str) -> Optional[str]
    def _chat_openai(self, prompt: str, system_prompt: str) -> str
    def _chat_groq(self, prompt: str, system_prompt: str) -> str
    def _chat_phi3mini(self, prompt: str, system_prompt: str) -> str
    def _chat_claude(self, prompt: str, system_prompt: str) -> str
    def _chat_gemini(self, prompt: str, system_prompt: str) -> str
```

### Design Pattern
**Strategy Pattern**: Each provider has its own implementation method, selected at runtime based on `provider` parameter.

---

## 🎨 Supported Providers

### 1. **OpenAI** (GPT-4)
- **Model**: `gpt-4` (default) or `gpt-3.5-turbo`
- **API Key**: `OPENAI_API_KEY` environment variable
- **Use Case**: Best for complex reasoning, most reliable
- **Cost**: Highest
- **Speed**: Moderate

### 2. **Groq** (Llama 3)
- **Model**: `llama3-70b-8192` (default)
- **API Key**: `GROQ_API_KEY` environment variable
- **Use Case**: Fast inference, good quality
- **Cost**: Free tier available
- **Speed**: Very fast

### 3. **Phi3Mini** (Local)
- **Model**: `phi3:mini` (Ollama)
- **API Key**: Not required (local)
- **Use Case**: Privacy, no internet, free
- **Cost**: Free (compute only)
- **Speed**: Depends on hardware
- **Requirement**: Ollama installed

### 4. **Claude** (Anthropic)
- **Model**: `claude-3-opus-20240229` (default)
- **API Key**: `ANTHROPIC_API_KEY` environment variable
- **Use Case**: Long context, detailed analysis
- **Cost**: High
- **Speed**: Moderate

### 5. **Gemini** (Google)
- **Model**: `gemini-pro` (default)
- **API Key**: `GOOGLE_API_KEY` environment variable
- **Use Case**: Multimodal, Google integration
- **Cost**: Free tier available
- **Speed**: Fast

---

## 🔧 Key Components

### Initialization
```python
def __init__(self, provider: str = "phi3mini", model: str = None):
    """
    Args:
        provider: LLM provider name
        model: Model name (optional, uses default if not provided)
    """
    self.provider = provider.lower()
    self.model = model
    self.api_key = self._load_api_key(provider)
```

**Default Provider**: `phi3mini` (local, no API key needed)

### API Key Loading
```python
def _load_api_key(self, provider: str) -> Optional[str]:
    """Load API key from environment variable"""
    key_map = {
        'openai': 'OPENAI_API_KEY',
        'groq': 'GROQ_API_KEY',
        'claude': 'ANTHROPIC_API_KEY',
        'gemini': 'GOOGLE_API_KEY'
    }
    return os.getenv(key_map.get(provider))
```

**Note**: Phi3Mini doesn't need an API key (local Ollama)

### Unified Chat Interface
```python
def chat(self, prompt: str, system_prompt: str = None) -> str:
    """
    Send chat request to configured LLM provider
    
    Args:
        prompt: User message
        system_prompt: System instruction (optional)
    
    Returns:
        LLM response text
    """
    chat_methods = {
        'openai': self._chat_openai,
        'groq': self._chat_groq,
        'phi3mini': self._chat_phi3mini,
        'claude': self._chat_claude,
        'gemini': self._chat_gemini
    }
    
    method = chat_methods.get(self.provider)
    return method(prompt, system_prompt)
```

---

## 💻 Usage Examples

### Basic Usage
```python
from clients.llm_manager import LLMManager

# Use default provider (Phi3Mini - local)
llm = LLMManager()
response = llm.chat("What is the capital of France?")
print(response)  # "Paris"
```

### Specific Provider
```python
# Use OpenAI GPT-4
llm = LLMManager(provider="openai")
response = llm.chat("Explain quantum computing")

# Use Groq (fast inference)
llm = LLMManager(provider="groq")
response = llm.chat("Summarize this text...")
```

### Custom Model
```python
# Use specific OpenAI model
llm = LLMManager(provider="openai", model="gpt-3.5-turbo")

# Use specific Groq model
llm = LLMManager(provider="groq", model="llama3-8b-8192")
```

### With System Prompt
```python
llm = LLMManager(provider="openai")
response = llm.chat(
    prompt="Generate API request for toll free numbers",
    system_prompt="You are an API expert. Respond with JSON only."
)
```

### In Unified Client
```python
from clients.unified_client import UnifiedMCPClient

# Unified client automatically uses LLM Manager
client = UnifiedMCPClient(llm_provider="groq")
```

---

## ⚙️ Configuration

### Environment Variables
Create `.env` file or export:
```bash
# OpenAI
export OPENAI_API_KEY="sk-..."

# Groq
export GROQ_API_KEY="gsk_..."

# Claude
export ANTHROPIC_API_KEY="sk-ant-..."

# Gemini
export GOOGLE_API_KEY="AIza..."
```

### Ollama Setup (for Phi3Mini)
```bash
# Install Ollama
curl https://ollama.ai/install.sh | sh

# Pull Phi3 model
ollama pull phi3:mini

# Verify
ollama list
```

### Default Models
```python
DEFAULT_MODELS = {
    'openai': 'gpt-4',
    'groq': 'llama3-70b-8192',
    'phi3mini': 'phi3:mini',
    'claude': 'claude-3-opus-20240229',
    'gemini': 'gemini-pro'
}
```

---

## 🔗 Dependencies

### External Libraries
```python
import os              # Environment variables
from typing import Optional
import requests        # HTTP client (Groq, Claude, Gemini, Phi3)
from openai import OpenAI  # OpenAI client
```

### Python Packages
```
openai>=1.0.0          # OpenAI SDK
requests>=2.31.0       # HTTP client
```

### External Services
- **OpenAI API**: `https://api.openai.com/v1`
- **Groq API**: `https://api.groq.com/openai/v1`
- **Ollama**: `http://localhost:11434` (local)
- **Claude API**: `https://api.anthropic.com/v1`
- **Gemini API**: `https://generativelanguage.googleapis.com/v1`

---

## 🧪 Testing

### Manual Test
```python
# Test all providers
providers = ['phi3mini', 'openai', 'groq', 'claude', 'gemini']

for provider in providers:
    try:
        llm = LLMManager(provider=provider)
        response = llm.chat("Say 'Hello from " + provider + "'")
        print(f"✅ {provider}: {response}")
    except Exception as e:
        print(f"❌ {provider}: {e}")
```

### Unit Test Example
```python
def test_llm_manager():
    """Test LLM Manager initialization"""
    llm = LLMManager(provider="phi3mini")
    assert llm.provider == "phi3mini"
    assert llm.model is None or llm.model == "phi3:mini"

def test_chat_basic():
    """Test basic chat functionality"""
    llm = LLMManager(provider="phi3mini")
    response = llm.chat("What is 2+2?")
    assert "4" in response.lower()
```

---

## 🚨 Error Handling

### Common Errors

**1. Missing API Key**
```
Error: OpenAI API key not found
Solution: Set OPENAI_API_KEY environment variable
```

**2. Ollama Not Running**
```
Error: Connection refused to localhost:11434
Solution: Start Ollama service: ollama serve
```

**3. Invalid Provider**
```
Error: Unknown provider 'gpt4'
Solution: Use valid provider: openai, groq, phi3mini, claude, gemini
```

**4. Model Not Found**
```
Error: Model 'phi3:mini' not found
Solution: Pull model: ollama pull phi3:mini
```

---

## 🔄 Data Flow

```
User/Client
    ↓
LLMManager.chat(prompt, system_prompt)
    ↓
[Provider Selection]
    ↓
_chat_<provider>(prompt, system_prompt)
    ↓
[API Request]
    ↓
Provider API (OpenAI/Groq/Ollama/Claude/Gemini)
    ↓
[Response Parsing]
    ↓
Return text response
    ↓
Client receives response
```

---

## 🎯 Best Practices

### 1. **Provider Selection**
- **Development**: Use `phi3mini` (free, fast, local)
- **Production**: Use `openai` or `groq` (reliable, quality)
- **Privacy**: Use `phi3mini` (no data leaves machine)
- **Cost**: Use `groq` or `gemini` (free tiers)

### 2. **System Prompts**
```python
# Good system prompt
system_prompt = """You are an API expert.
- Respond with valid JSON only
- Include all required fields
- Use proper data types"""

# Bad system prompt
system_prompt = "You are helpful"  # Too vague
```

### 3. **Error Handling**
```python
try:
    response = llm.chat(prompt)
except ConnectionError:
    # Fallback to different provider
    llm = LLMManager(provider="phi3mini")
    response = llm.chat(prompt)
```

---

## 🔗 Integration Points

### Used By
- **Unified Client** (`unified_client.py`): Main orchestrator
- **CLI Interface** (`cli_interface.py`): Command-line chatbot
- **Web Gateway** (`web_gateway.py`): REST API

### Uses
- **Environment Variables**: API keys
- **External APIs**: LLM providers
- **Ollama**: Local inference

### Does NOT Use
- Security Manager (independent)
- MCP Connector (independent)
- Database (independent)

---

## 📚 Related Documentation

- [Unified Client](unified_client.md) - How LLM Manager is used
- [CLI Usage](../usage/cli_usage.md) - Selecting LLM provider
- [System Overview](../architecture/system_overview.md) - Overall architecture

---

**Next**: See [Security Manager](security_manager.md) for authentication handling.
