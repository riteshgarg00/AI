// ============================================================================
// CONFIGURATION
// ============================================================================
const API_BASE_URL = 'http://localhost:5000/api';

// ============================================================================
// STATE MANAGEMENT
// ============================================================================
let currentLLM = 'phi3mini';
let isTFNRAuthenticated = false;
let isTFNRLoggedIn = false;  // Track login state for MCP tools access
let availableTools = [];
let availableDocuments = [];
let isMCPModeEnabled = false;  // MCP Tools mode state (AI + automatic tool calling)
let isFirstMessage = true;  // Track if this is the first user message
let pendingAbortController = null;  // Track pending fetch requests to abort them

// ============================================================================
// DOM ELEMENTS
// ============================================================================
const chatMessages = document.getElementById('chat-messages');
const chatInput = document.getElementById('chat-input');
const sendBtn = document.getElementById('send-btn');
const llmSelector = document.getElementById('llm-selector');
const newChatBtn = document.getElementById('new-chat-btn');  // New Chat Button
const tfnrBtn = document.getElementById('tfnr-btn');
const tfnrStatus = document.getElementById('tfnr-status');
const tfnrModal = document.getElementById('tfnr-modal');
const tfnrForm = document.getElementById('tfnr-form');
const loginMessage = document.getElementById('login-message');
const closeModal = document.querySelector('.close');
const toolsList = document.getElementById('tools-list');

// ============================================================================
// INITIALIZATION
// ============================================================================
document.addEventListener('DOMContentLoaded', () => {
    console.log('🚀 TFNR AI Assistant starting...');
    
    // Event Listeners
    sendBtn.addEventListener('click', sendMessage);
    chatInput.addEventListener('keydown', handleKeyPress);
    llmSelector.addEventListener('change', switchLLM);
    newChatBtn.addEventListener('click', clearChat);  // New Chat Button Click
    tfnrBtn.addEventListener('click', openTFNRModal);
    closeModal.addEventListener('click', closeTFNRModal);
    tfnrForm.addEventListener('submit', handleTFNRLogin);
    
    // Close modal when clicking outside
    window.addEventListener('click', (event) => {
        if (event.target === tfnrModal) {
            closeTFNRModal();
        }
    });
    
    // Initial data load
    checkHealth();
    checkTFNRStatus();
    loadTools();
    
    console.log('✅ Initialization complete');
});

// ============================================================================
// CHAT FUNCTIONS
// ============================================================================
function handleKeyPress(event) {
    // Send on Enter (without Shift)
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
}

async function sendMessage() {
    const message = chatInput.value.trim();
    
    if (!message) return;
    
    // Hide welcome message after first user message
    if (isFirstMessage) {
        const welcomeMessage = document.querySelector('.message.system');
        if (welcomeMessage) {
            welcomeMessage.style.display = 'none';
        }
        
        // Remove "New chat started" message if present
        const newChatMsg = document.querySelector('.message.new-chat-indicator');
        if (newChatMsg) {
            newChatMsg.remove();
        }
        
        isFirstMessage = false;
    }
    
    // Add user message to chat
    addMessage('user', message);
    chatInput.value = '';
    
    // Show typing indicator
    const typingId = addMessage('assistant', 'Thinking...', true);
    
    try {
        // Abort any pending request
        if (pendingAbortController) {
            pendingAbortController.abort();
        }
        
        // Create new AbortController for this request
        pendingAbortController = new AbortController();
        
        // Always use AI-powered endpoint if logged in (MCP tools enabled), otherwise normal chat
        const endpoint = isTFNRLoggedIn ? `${API_BASE_URL}/chat/ai-powered` : `${API_BASE_URL}/chat`;
        
        const response = await fetch(endpoint, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ 
                message,
                provider: currentLLM
            }),
            signal: pendingAbortController.signal
        });
        
        const data = await response.json();
        
        // Clear abort controller
        pendingAbortController = null;
        
        // Remove typing indicator
        removeMessage(typingId);
        
        if (data.success) {
            addMessage('assistant', data.response);
        } else {
            addMessage('error', `Error: ${data.error || 'Unknown error'}`);
        }
    } catch (error) {
        if (error.name === 'AbortError') {
            // Request was aborted - don't show error
            removeMessage(typingId);
            console.log('Request aborted by user');
        } else {
            removeMessage(typingId);
            addMessage('error', `Connection error: ${error.message}`);
            console.error('Chat error:', error);
        }
        pendingAbortController = null;
    }
}

function addMessage(type, content, isTemporary = false) {
    const messageDiv = document.createElement('div');
    const messageId = `msg-${Date.now()}-${Math.random()}`;
    messageDiv.id = messageId;
    messageDiv.className = `message ${type}`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    
    if (type === 'user') {
        contentDiv.innerHTML = `<strong>You:</strong> ${escapeHtml(content)}`;
    } else if (type === 'assistant') {
        contentDiv.innerHTML = `<strong>Assistant:</strong> ${escapeHtml(content)}`;
    } else if (type === 'tool-result') {
        // Tool results can contain HTML (pre tags, etc)
        contentDiv.innerHTML = content;
    } else if (type === 'system') {
        contentDiv.innerHTML = content; // System messages can have HTML
    } else if (type === 'error') {
        contentDiv.innerHTML = `<strong>Error:</strong> ${escapeHtml(content)}`;
    }
    
    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);
    
    // Clear float
    const clearDiv = document.createElement('div');
    clearDiv.style.clear = 'both';
    chatMessages.appendChild(clearDiv);
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    return isTemporary ? messageId : null;
}

function removeMessage(messageId) {
    const messageEl = document.getElementById(messageId);
    if (messageEl) {
        messageEl.remove();
    }
}

async function clearChat() {
    /**
     * Clear conversation history and start a new chat
     * - Aborts any pending requests
     * - Clears UI messages (except welcome message)
     * - Clears backend conversation context
     * - Shows temporary "New chat started" message
     */
    try {
        // Abort any pending LLM request
        if (pendingAbortController) {
            pendingAbortController.abort();
            pendingAbortController = null;
        }
        
        // Call backend to clear conversation history
        const response = await fetch(`${API_BASE_URL}/chat/clear`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Get the initial welcome message before clearing
            const welcomeMessage = document.querySelector('.message.system');
            const welcomeHTML = welcomeMessage ? welcomeMessage.outerHTML : '';
            
            // Clear ALL messages from UI
            chatMessages.innerHTML = '';
            
            // Restore welcome message if it existed
            if (welcomeHTML) {
                chatMessages.innerHTML = welcomeHTML;
                const restoredWelcome = chatMessages.querySelector('.message.system');
                if (restoredWelcome) {
                    restoredWelcome.style.display = 'flex';
                }
            }
            
            // Reset first message flag
            isFirstMessage = true;
            
            // Show temporary "New chat started" message
            const newChatDiv = document.createElement('div');
            newChatDiv.className = 'message new-chat-indicator';
            newChatDiv.innerHTML = '<div class="message-content">✨ New chat started</div>';
            chatMessages.appendChild(newChatDiv);
            
            // Scroll to bottom
            chatMessages.scrollTop = chatMessages.scrollHeight;
            
            console.log('✅ Conversation cleared');
        } else {
            console.error('Failed to clear conversation:', data.error);
        }
    } catch (error) {
        console.error('Clear chat error:', error);
    }
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// ============================================================================
// LLM MANAGEMENT
// ============================================================================
async function switchLLM() {
    const newLLM = llmSelector.value;
    
    if (newLLM === currentLLM) return;
    
    addMessage('system', `Switching to ${getLLMName(newLLM)}...`);
    
    try {
        const response = await fetch(`${API_BASE_URL}/llm/switch`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ llm: newLLM })
        });
        
        const data = await response.json();
        
        if (data.success) {
            currentLLM = newLLM;
            addMessage('system', `✅ Successfully switched to ${getLLMName(newLLM)}`);
            
            // Check MCP mode compatibility
            checkMCPModeCompatibility();
        } else {
            addMessage('error', `Failed to switch LLM: ${data.error}`);
            llmSelector.value = currentLLM; // Revert selection
        }
    } catch (error) {
        addMessage('error', `Error switching LLM: ${error.message}`);
        llmSelector.value = currentLLM; // Revert selection
        console.error('Switch LLM error:', error);
    }
}

function getLLMName(llmId) {
    const names = {
        'phi3mini': 'Phi-3 Mini',
        'groq': 'Groq',
        'openai': 'OpenAI',
        'claude': 'Claude',
        'gemini': 'Gemini',
        'copilot': 'Copilot'
    };
    return names[llmId] || llmId;
}

// ============================================================================
// AI MODE TOGGLE (Button-based for clarity)
// ============================================================================
async function toggleMCPMode() {
    const willEnable = !isMCPModeEnabled;  // Toggle current state
    
    // Check if user is logged in - MCP Tools mode requires authentication
    if (willEnable && !isTFNRLoggedIn) {
        addMessage('error', 
            `🔒 Please login first to use MCP Tools mode.\n\n` +
            `MCP Tools mode enables AI to automatically call tools, which requires authentication.`
        );
        return;
    }
    
    // All LLMs can use MCP mode (phi3mini uses prompt engineering for tool calling)
    // OpenAI, Groq, Claude, Copilot have native function calling (faster)
    // Phi3mini uses simulated function calling (slower but works)
    
    try {
        const response = await fetch(`${API_BASE_URL}/chat/mode`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ 
                mode: willEnable ? 'ai-powered' : 'normal',
                provider: currentLLM
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            isMCPModeEnabled = willEnable;
            updateMCPModeButton();
            
            // Don't show messages for MCP mode changes
            console.log(`MCP Tools mode: ${willEnable ? 'ENABLED' : 'DISABLED'}`);
        } else {
            console.error('Failed to toggle MCP mode:', data.error);
        }
    } catch (error) {
        console.error('Error toggling MCP mode:', error.message);
    }
}

function updateMCPModeButton() {
    if (isMCPModeEnabled) {
        mcpModeBtn.textContent = 'MCP Tools: ON';
        mcpModeBtn.classList.remove('off');
        mcpModeBtn.classList.add('on');
    } else {
        mcpModeBtn.textContent = 'MCP Tools: OFF';
        mcpModeBtn.classList.remove('on');
        mcpModeBtn.classList.add('off');
    }
    
    // Disable button if not logged in
    if (!isTFNRLoggedIn) {
        mcpModeBtn.disabled = true;
        mcpModeBtn.title = 'Login required to use MCP tools';
    } else {
        mcpModeBtn.disabled = false;
        mcpModeBtn.title = 'Toggle MCP Tools mode (AI + automatic tool calling)';
    }
}

function checkMCPModeCompatibility() {
    // All LLMs support MCP mode now (phi3mini via prompt engineering)
    // No need to disable based on LLM type
    // Just keep the mode as-is
    return true;
}

// ============================================================================
// TFNR AUTHENTICATION
// ============================================================================
function openTFNRModal() {
    if (isTFNRAuthenticated) {
        // If already authenticated, logout
        handleTFNRLogout();
    } else {
        // Show login modal
        tfnrModal.style.display = 'flex';
        loginMessage.textContent = '';
        loginMessage.className = 'login-message';
    }
}

function closeTFNRModal() {
    tfnrModal.style.display = 'none';
    tfnrForm.reset();
    loginMessage.textContent = '';
    loginMessage.className = 'login-message';
}

async function handleTFNRLogin(event) {
    event.preventDefault();
    
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    
    loginMessage.textContent = 'Authenticating...';
    loginMessage.className = 'login-message';
    
    try {
        const response = await fetch(`${API_BASE_URL}/tfnr/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, password })
        });
        
        const data = await response.json();
        
        if (data.success) {
            loginMessage.textContent = '✅ ' + data.message;
            loginMessage.className = 'login-message success';
            
            setTimeout(() => {
                closeTFNRModal();
                checkTFNRStatus();
                
                // Show sidebar with tools (MCP tools always enabled after login)
                const sidebar = document.querySelector('.sidebar');
                if (sidebar) {
                    sidebar.classList.add('visible');
                }
                
                loadTools();  // Reload tools to show all available
            }, 1500);
        } else {
            loginMessage.textContent = '❌ ' + data.error;
            loginMessage.className = 'login-message error';
        }
    } catch (error) {
        loginMessage.textContent = '❌ Connection error: ' + error.message;
        loginMessage.className = 'login-message error';
        console.error('TFNR login error:', error);
    }
}

async function handleTFNRLogout() {
    try {
        const response = await fetch(`${API_BASE_URL}/tfnr/logout`, {
            method: 'POST'
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Hide sidebar
            const sidebar = document.querySelector('.sidebar');
            if (sidebar) {
                sidebar.classList.remove('visible');
            }
            
            checkTFNRStatus();
        } else {
            console.error('Logout failed:', data.error);
        }
    } catch (error) {
        console.error('TFNR logout error:', error);
    }
}

async function checkTFNRStatus() {
    try {
        const response = await fetch(`${API_BASE_URL}/tfnr/status`);
        const data = await response.json();
        
        isTFNRAuthenticated = data.authenticated;
        isTFNRLoggedIn = data.authenticated;  // Update login status for MCP mode
        
        if (data.authenticated && data.username) {
            tfnrStatus.textContent = data.username;
            tfnrStatus.className = 'status-badge authenticated';
            tfnrBtn.textContent = 'Logout';
        } else if (data.authenticated) {
            tfnrStatus.textContent = 'Authenticated';
            tfnrStatus.className = 'status-badge authenticated';
            tfnrBtn.textContent = 'Logout';
        } else {
            tfnrStatus.textContent = 'Not Authenticated';
            tfnrStatus.className = 'status-badge';
            tfnrBtn.textContent = 'Login';
        }
        
        // Show/hide sidebar and load tools based on auth
        const sidebar = document.querySelector('.sidebar');
        if (data.authenticated) {
            if (sidebar) {
                sidebar.classList.add('visible');
            }
            loadTools();
        } else {
            if (sidebar) {
                sidebar.classList.remove('visible');
            }
        }
    } catch (error) {
        console.error('TFNR status check error:', error);
        // Don't change authentication state on network errors
        // The sidebar should stay visible if it was already visible
        // This prevents hiding tools on temporary backend issues
        console.warn('⚠️ Cannot check TFNR status - keeping current state');
    }
}

// ============================================================================
// TOOLS & DOCUMENTS
// ============================================================================
async function loadTools() {
    try {
        const response = await fetch(`${API_BASE_URL}/tools`);
        const data = await response.json();
        
        if (data.success) {
            availableTools = data.tools;
            displayTools();
        } else {
            toolsList.innerHTML = '<div class="loading">Error loading tools</div>';
        }
    } catch (error) {
        console.error('Load tools error:', error);
        toolsList.innerHTML = '<div class="loading">Connection error</div>';
    }
}

function displayTools() {
    if (availableTools.length === 0) {
        toolsList.innerHTML = '<div class="loading">No tools available</div>';
        return;
    }
    
    toolsList.innerHTML = '';
    
    availableTools.forEach((tool, index) => {
        const toolDiv = document.createElement('div');
        toolDiv.className = 'tool-item';
        
        // Format tool name: remove underscores, capitalize words
        const formattedName = tool.name
            .split('_')
            .map(word => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
            .join(' ');
        
        toolDiv.innerHTML = `
            <div class="tool-number">${index + 1}.</div>
            <div class="tool-info">
                <div class="tool-name">${formattedName}</div>
                <div class="tool-server">${tool.server}</div>
            </div>
        `;
        toolDiv.title = tool.description || 'No description';
        
        // Add click handler to execute tool
        toolDiv.addEventListener('click', () => executeTool(tool));
        
        toolsList.appendChild(toolDiv);
    });
}

async function executeTool(tool) {
    console.log('Executing tool:', tool);
    
    // Show tool info in chat
    addMessage('system', `🛠️ Executing tool: <strong>${tool.name}</strong> [${tool.server}]`);
    
    // Get arguments based on tool
    let args;
    try {
        args = await getToolArguments(tool);  // Made async
        
        if (args === null) {
            // User cancelled - show message but don't hide UI
            addMessage('system', 'Tool execution cancelled by user');
            return;
        }
    } catch (error) {
        // Error getting arguments - show message but keep UI intact
        addMessage('error', `Error getting tool arguments: ${error.message}`);
        console.error('Get arguments error:', error);
        return;
    }
    
    // Show executing message
    const executingId = addMessage('assistant', 'Executing tool...', true);
    
    try {
        const response = await fetch(`${API_BASE_URL}/tools/execute`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                server: tool.server,
                tool: tool.name,
                args: args
            })
        });
        
        const data = await response.json();
        
        // Remove executing message
        removeMessage(executingId);
        
        if (data.success) {
            // Format the result nicely as JSON
            const resultStr = formatToolResult(data.result);
            addMessage('tool-result', `<strong>✅ Tool Result:</strong><br>${resultStr}`);
        } else {
            addMessage('error', `Tool execution failed: ${data.error}`);
        }
    } catch (error) {
        removeMessage(executingId);
        addMessage('error', `Error executing tool: ${error.message}`);
        console.error('Tool execution error:', error);
    }
}

async function getToolArguments(tool) {  // Made async
    // Simple argument handlers for common tools
    const toolArgs = {
        'semantic_search': () => {
            const query = prompt('Enter search query:');
            if (!query) return null;
            const top_k = prompt('Enter number of results (default 5):', '5');
            return { query, top_k: parseInt(top_k) || 5 };
        },
        'list_documents': () => ({}),
        'document_stats': () => ({}),
        'add_file': () => {
            const path = prompt('Enter file path to add:');
            return path ? { path } : null;
        },
        'remove_file': () => {
            const path = prompt('Enter file path to remove:');
            return path ? { path } : null;
        },
        'reembed_file': () => {
            const path = prompt('Enter file path to re-embed:');
            return path ? { path } : null;
        },
        // TFNR API Discovery - simple query
        'tfnr_api_discover': () => {
            const query = prompt('What API do you want to find?\n\nExamples:\n- "search toll free numbers"\n- "get user information"\n- "create reservation"');
            return query ? { query } : null;
        },
        // Generate API Request - query-based
        'generate_api_request': async () => {
            const query = prompt('What API operation do you want to perform?\n\nExamples:\n- "get my session info"\n- "search for toll free number 8001234567"');
            if (!query) return null;
            
            const hasParams = await confirmYesNo('Do you need to provide additional parameters?');
            let user_inputs = {};
            
            if (hasParams === true) {  // User clicked Yes
                const paramsStr = prompt('Enter parameters as JSON:\n\nExample: {"tfn": "8001234567"}', '{}');
                if (paramsStr) {
                    try {
                        user_inputs = JSON.parse(paramsStr);
                    } catch (e) {
                        alert('Invalid JSON format. Please use proper JSON syntax like: {"key": "value"}\n\nUsing empty parameters for now.');
                        user_inputs = {};
                    }
                }
            } else if (hasParams === null) {  // User cancelled
                return null;
            }
            // If hasParams === false (No), continue with empty user_inputs
            
            return { query, user_inputs };
        },
        // Execute API Call - query-based
        'execute_api_call': async () => {
            const query = prompt('What API operation do you want to execute?\n\nExamples:\n- "get my session info"\n- "list all users"');
            if (!query) return null;
            
            const hasParams = await confirmYesNo('Do you need to provide additional parameters?');
            let user_inputs = {};
            
            if (hasParams === true) {  // User clicked Yes
                const paramsStr = prompt('Enter parameters as JSON:\n\nExample: {"username": "john"}', '{}');
                if (paramsStr) {
                    try {
                        user_inputs = JSON.parse(paramsStr);
                    } catch (e) {
                        alert('Invalid JSON format. Please use proper JSON syntax like: {"key": "value"}\n\nUsing empty parameters for now.');
                        user_inputs = {};
                    }
                }
            } else if (hasParams === null) {  // User cancelled
                return null;
            }
            // If hasParams === false (No), continue with empty user_inputs
            
            return { query, user_inputs };
        },
        // Direct API Call - for advanced users
        'tfnr_api_call': () => {
            const endpoint = prompt('Enter API endpoint:\n\nExample: /sec/session/info');
            if (!endpoint) return null;
            
            const method = prompt('Enter HTTP method:', 'GET');
            
            const hasParams = confirm('Do you need to provide query parameters or body?');
            let extraArgs = {};
            
            if (hasParams) {
                const argsStr = prompt('Enter additional arguments as JSON:\n\nExample: {"query_params": {"page": 1}, "body": {"data": "value"}}', '{}');
                try {
                    extraArgs = JSON.parse(argsStr);
                } catch (e) {
                    alert('Invalid JSON. Using no extra arguments.');
                }
            }
            
            return { endpoint, method: method || 'GET', ...extraArgs };
        },
        // API Details
        'tfnr_api_details': () => {
            const endpoint = prompt('Enter API endpoint to get details:\n\nExample: /num/tfn/wildcard');
            if (!endpoint) return null;
            const method = prompt('Enter HTTP method (optional):', 'GET');
            return { endpoint, method: method || 'GET' };
        }
    };
    
    // If we have a custom handler, use it
    if (toolArgs[tool.name]) {
        return toolArgs[tool.name]();
    }
    
    // Otherwise, try to get generic arguments
    const argsStr = prompt(`Enter arguments for ${tool.name} as JSON (or leave empty for no args):\n\nExample: {"param1": "value1", "param2": "value2"}`, '{}');
    
    if (argsStr === null) {
        return null; // User cancelled
    }
    
    try {
        return JSON.parse(argsStr);
    } catch (e) {
        alert('Invalid JSON format. Using empty arguments.');
        return {};
    }
}

function formatToolResult(result) {
    const preStyle = `
        background: #2d2d2d; 
        color: #f8f8f2;
        padding: 10px; 
        border-radius: 4px; 
        overflow-x: auto; 
        overflow-y: auto;
        max-height: 400px;
        max-width: 100%;
        width: 100%;
        white-space: pre-wrap;
        word-wrap: break-word;
        font-size: 12px;
        line-height: 1.4;
        box-sizing: border-box;
    `.trim().replace(/\s+/g, ' ');
    
    if (typeof result === 'string') {
        // Try to parse as JSON for better formatting
        try {
            const parsed = JSON.parse(result);
            return `<pre style="${preStyle}">` + 
                   escapeHtml(JSON.stringify(parsed, null, 2)) + 
                   '</pre>';
        } catch (e) {
            // Not JSON, return as-is
            return `<pre style="${preStyle}">` + 
                   escapeHtml(result) + 
                   '</pre>';
        }
    }
    
    if (typeof result === 'object' && result !== null) {
        // Extract status code if available
        let statusInfo = '';
        if (result.status_code) {
            const statusColor = result.status_code >= 200 && result.status_code < 300 ? '#4caf50' : '#f44336';
            statusInfo = `<div style="color: ${statusColor}; font-weight: bold; margin-bottom: 10px; padding: 8px; background: rgba(255,255,255,0.1); border-radius: 4px;">📊 HTTP Status: ${result.status_code}</div>`;
        } else if (result.success !== undefined) {
            const statusColor = result.success ? '#4caf50' : '#f44336';
            const statusText = result.success ? 'SUCCESS ✅' : 'FAILED ❌';
            statusInfo = `<div style="color: ${statusColor}; font-weight: bold; margin-bottom: 10px; padding: 8px; background: rgba(255,255,255,0.1); border-radius: 4px;">📊 Status: ${statusText}</div>`;
        }
        
        return statusInfo + `<pre style="${preStyle}">` + 
               escapeHtml(JSON.stringify(result, null, 2)) + 
               '</pre>';
    }
    
    return `<pre style="${preStyle}">` + 
           escapeHtml(String(result)) + 
           '</pre>';
}

async function loadDocuments() {
    try {
        const response = await fetch(`${API_BASE_URL}/documents`);
        const data = await response.json();
        
        if (data.success) {
            availableDocuments = data.documents;
            displayDocuments();
        } else {
            docsList.innerHTML = '<div class="loading">Error loading documents</div>';
        }
    } catch (error) {
        console.error('Load documents error:', error);
        docsList.innerHTML = '<div class="loading">Connection error</div>';
    }
}

function displayDocuments() {
    if (!availableDocuments || availableDocuments.length === 0) {
        docsList.innerHTML = '<div class="loading">No documents found</div>';
        return;
    }
    
    docsList.innerHTML = '';
    
    // Parse documents (format depends on your API response)
    let docs = [];
    if (typeof availableDocuments === 'string') {
        try {
            const lines = availableDocuments.split('\n');
            docs = lines.filter(line => line.trim()).map(line => {
                const match = line.match(/ID: (\S+)/);
                return match ? match[1] : line.trim();
            });
        } catch (e) {
            docs = [availableDocuments];
        }
    } else if (Array.isArray(availableDocuments)) {
        docs = availableDocuments;
    }
    
    docs.slice(0, 20).forEach(doc => {
        const docDiv = document.createElement('div');
        docDiv.className = 'doc-item';
        docDiv.textContent = typeof doc === 'string' ? doc : (doc.id || doc.name || JSON.stringify(doc).substring(0, 50));
        docsList.appendChild(docDiv);
    });
    
    if (docs.length > 20) {
        const moreDiv = document.createElement('div');
        moreDiv.className = 'loading';
        moreDiv.textContent = `... and ${docs.length - 20} more`;
        docsList.appendChild(moreDiv);
    }
}

// ============================================================================
// HEALTH CHECK
// ============================================================================
async function checkHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();
        
        if (data.status === 'ok') {
            console.log('✅ Backend health check passed');
            console.log(`   MCP Client: ${data.mcp_client}`);
            console.log(`   Current LLM: ${data.current_llm}`);
            console.log(`   TFNR Auth: ${data.tfnr_authenticated}`);
        } else {
            console.warn('⚠️  Backend health check failed');
        }
    } catch (error) {
        console.error('❌ Backend connection error:', error);
        addMessage('error', 'Cannot connect to backend server. Please make sure Flask is running on http://localhost:5000');
    }
}

// ============================================================================
// UTILITY FUNCTIONS
// ============================================================================

/**
 * Custom confirm dialog with Yes/No/Cancel buttons
 * Returns: true (Yes), false (No), null (Cancel)
 */
function confirmYesNo(message) {
    // Create modal overlay
    const overlay = document.createElement('div');
    overlay.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0, 0, 0, 0.5);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 10000;
    `;
    
    // Create dialog box
    const dialog = document.createElement('div');
    dialog.style.cssText = `
        background: white;
        padding: 20px;
        border-radius: 8px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        max-width: 400px;
        width: 90%;
    `;
    
    // Message
    const messageDiv = document.createElement('div');
    messageDiv.style.cssText = 'margin-bottom: 20px; color: #333; font-size: 16px;';
    messageDiv.textContent = message;
    
    // Buttons container
    const buttonsDiv = document.createElement('div');
    buttonsDiv.style.cssText = 'display: flex; gap: 10px; justify-content: flex-end;';
    
    // Yes button
    const yesBtn = document.createElement('button');
    yesBtn.textContent = 'Yes';
    yesBtn.style.cssText = `
        padding: 8px 16px;
        background: #007bff;
        color: white;
        border: none;
        border-radius: 4px;
        cursor: pointer;
        font-size: 14px;
    `;
    
    // No button
    const noBtn = document.createElement('button');
    noBtn.textContent = 'No';
    noBtn.style.cssText = `
        padding: 8px 16px;
        background: #6c757d;
        color: white;
        border: none;
        border-radius: 4px;
        cursor: pointer;
        font-size: 14px;
    `;
    
    // Cancel button
    const cancelBtn = document.createElement('button');
    cancelBtn.textContent = 'Cancel';
    cancelBtn.style.cssText = `
        padding: 8px 16px;
        background: #dc3545;
        color: white;
        border: none;
        border-radius: 4px;
        cursor: pointer;
        font-size: 14px;
    `;
    
    // Assemble dialog
    buttonsDiv.appendChild(yesBtn);
    buttonsDiv.appendChild(noBtn);
    buttonsDiv.appendChild(cancelBtn);
    dialog.appendChild(messageDiv);
    dialog.appendChild(buttonsDiv);
    overlay.appendChild(dialog);
    document.body.appendChild(overlay);
    
    // Return promise that resolves with user choice
    return new Promise((resolve) => {
        yesBtn.onclick = () => {
            document.body.removeChild(overlay);
            resolve(true);
        };
        
        noBtn.onclick = () => {
            document.body.removeChild(overlay);
            resolve(false);
        };
        
        cancelBtn.onclick = () => {
            document.body.removeChild(overlay);
            resolve(null);
        };
        
        // ESC key to cancel
        const escHandler = (e) => {
            if (e.key === 'Escape') {
                document.body.removeChild(overlay);
                document.removeEventListener('keydown', escHandler);
                resolve(null);
            }
        };
        document.addEventListener('keydown', escHandler);
    });
}

// Auto-refresh TFNR status every 30 seconds
setInterval(checkTFNRStatus, 30000);

// Auto-refresh tools every 60 seconds
setInterval(() => {
    loadTools();
}, 60000);

console.log('📱 TFNR AI Assistant loaded successfully');
