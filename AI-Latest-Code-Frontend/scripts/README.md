# MCP Frontend

Simple HTML/JavaScript frontend for the MCP Chat system.

## Features

- 💬 Real-time chat with AI using multiple LLM providers
- 🔍 Semantic search across documents
- 🔐 TFNR authentication
- 🛠️ View available tools and documents
- 🎨 Modern, responsive UI

## Structure

```
frontend/
├── index.html      # Main HTML page
├── styles.css      # All styling
├── app.js          # JavaScript logic
└── README.md       # This file
```

## Running the Frontend

### Option 1: Python HTTP Server (Recommended)
```bash
cd frontend
python -m http.server 3000
```

### Option 2: Direct File Access
Open `index.html` directly in your browser:
```bash
cd frontend
xdg-open index.html  # Linux
# or just double-click index.html in your file manager
```

### Option 3: VS Code Live Server
1. Install "Live Server" extension in VS Code
2. Right-click on `index.html`
3. Select "Open with Live Server"

## Usage

1. **Start Backend**: First, make sure Flask backend is running:
   ```bash
   cd backend
   python app.py
   ```

2. **Start Frontend**: Open the frontend (see options above)

3. **Access**: Navigate to:
   - Python HTTP Server: http://localhost:3000
   - Live Server: http://127.0.0.1:5500/frontend/index.html
   - Direct File: file:///path/to/frontend/index.html

4. **TFNR Login** (Optional):
   - Click "🔐 TFNR Login"
   - Enter credentials
   - Use TFNR tools after authentication

5. **Chat**:
   - Type your message
   - Press Enter to send (Shift+Enter for new line)
   - View response from AI

6. **Switch LLM**:
   - Use dropdown to select different AI providers
   - System will reload with new provider

## API Endpoints Used

The frontend connects to these Flask API endpoints:

- `POST /api/chat` - Send chat messages
- `POST /api/search` - Semantic search
- `GET /api/tools` - List available tools
- `GET /api/documents` - List documents
- `POST /api/tfnr/login` - TFNR authentication
- `GET /api/tfnr/status` - Check auth status
- `POST /api/tfnr/logout` - Logout
- `POST /api/llm/switch` - Change LLM provider
- `GET /api/health` - Health check

## Browser Compatibility

Tested and working on:
- ✅ Chrome/Chromium
- ✅ Firefox
- ✅ Edge
- ✅ Safari

## Troubleshooting

### "Cannot connect to backend server"
- Make sure Flask is running on http://localhost:5000
- Check `backend/app.py` is running without errors

### CORS Errors
- Flask-CORS should handle this automatically
- If you see CORS errors, check backend logs

### Tools/Documents Not Loading
- Check MCP servers are running (ports 8001-8003)
- Verify backend can connect to MCP servers
- Check browser console for errors

## No Build Required!

This is a **pure HTML/CSS/JavaScript** frontend. No npm, no webpack, no build process needed. Just open and run!
