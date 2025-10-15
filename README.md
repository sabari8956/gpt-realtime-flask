# GPT Realtime Voice Chat with Flask Backend

A secure Flask-based web application for real-time voice conversations with GPT using Azure OpenAI's Realtime API and WebRTC.

## 🏗️ Architecture

```
┌─────────────┐         ┌──────────────┐         ┌─────────────────┐
│   Browser   │────1───>│ Flask Backend│────2───>│ Azure OpenAI    │
│  (WebRTC)   │<───4────│   (Proxy)    │<───3────│ Realtime API    │
│             │         │              │         │                 │
│  Frontend   │         │ Secure Proxy │         │  AI Model       │
└─────────────┘         └──────────────┘         └─────────────────┘
        │                                                │
        └────────────────5─(Direct WebRTC)──────────────┘
```

### How It Works

1. **Frontend → Flask**: Browser requests ephemeral session token
2. **Flask → Azure**: Flask calls Azure OpenAI API with API key (kept secure on server)
3. **Azure → Flask**: Azure returns ephemeral session token
4. **Flask → Frontend**: Flask forwards ephemeral token to browser
5. **Frontend ↔ Azure**: Browser establishes direct WebRTC connection using ephemeral token

### Why This Architecture?

- **🔒 Secure**: API keys never exposed to the browser
- **⚡ Low Latency**: Direct WebRTC connection after authentication
- **🔧 Extensible**: Flask backend ready for function calling, logging, quotas
- **💰 Cost Effective**: No middleman processing audio/text
- **📊 Observable**: Backend can log sessions, usage, errors

## ✨ Features

- 🎙️ **Real-time voice conversations** using WebRTC
- 🔒 **Secure API key management** via Flask backend
- 🗣️ **Multiple voices** (Alloy, Echo, Shimmer, Verse)
- 📝 **Event logging** for debugging
- 🎨 **Modern, responsive UI**
- 🔧 **Function calling enabled** with calculator and time functions

## 🚀 Quick Start

### 1. Configure Environment

Copy `env.template` to `.env`:
```bash
cp env.template .env
```

Edit `.env` with your Azure credentials:
```env
AZURE_OPENAI_ENDPOINT=https://your-resource.cognitiveservices.azure.com/openai/realtime?api-version=2024-10-01-preview&deployment=gpt-realtime-mini
AZURE_OPENAI_API_KEY=your-api-key-here
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-realtime-mini
AZURE_OPENAI_API_VERSION=2024-10-01-preview
AZURE_REGION=eastus2
```

### 2. Run with UV (Recommended)

```bash
uv run app.py
```

UV automatically:
- Creates a virtual environment
- Installs dependencies from `pyproject.toml`
- Runs the Flask server

### 3. Open Browser

Navigate to: **http://localhost:8080**

### 4. Start Talking!

1. Select a voice
2. Click "Start Session"
3. Allow microphone access
4. Start speaking!

## 📋 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Web interface |
| GET | `/health` | Health check & configuration status |
| POST | `/api/session` | Create ephemeral session (secure) |
| GET | `/api/config` | Get client configuration |
| POST | `/api/execute-function` | Execute AI function calls |

### Create Session Example

```bash
curl -X POST http://localhost:8080/api/session \
  -H "Content-Type: application/json" \
  -d '{
    "voice": "alloy",
    "instructions": "You are a helpful assistant"
  }'
```

Response:
```json
{
  "session_id": "sess_abc123",
  "ephemeral_key": "ek_xyz789",
  "expires_at": "2024-10-13T14:30:00Z",
  "deployment": "gpt-realtime-mini"
}
```

## 🔧 Function Calling

Function calling is **fully implemented**! The AI can call backend functions during conversations.

### Available Functions

1. **get_current_time** - Get current time in any timezone (default: Asia/Kolkata)
2. **calculator** - Perform arithmetic operations (add, subtract, multiply, divide)

### Try It Out

Start a session and say:
- "What time is it?" → Calls `get_current_time` with IST timezone
- "What's 25 times 4?" → Calls `calculator` with multiply operation
- "What's 100 divided by 5?" → Calls `calculator` with divide operation

### How It Works

1. **AI is instructed** about available functions in the system prompt
2. **AI decides** to call a function based on user's voice input
3. **Frontend intercepts** the function call event via WebRTC data channel
4. **Backend executes** the function securely (API endpoint: `/api/execute-function`)
5. **Result sent back** to AI, which speaks the answer naturally

The AI is explicitly told about the functions in the session instructions, so it knows when and how to use them.

### Adding New Functions

To add your own functions, edit `app.py`:

```python
# 1. Add to TOOLS array
TOOLS.append({
    "type": "function",
    "name": "get_weather",
    "description": "Get current weather for a location",
    "parameters": {
        "type": "object",
        "properties": {
            "location": {"type": "string", "description": "City name"}
        },
        "required": ["location"]
    }
})

# 2. Implement the function
def get_weather(location):
    print(f"Getting weather for {location}")
    # Your implementation here
    return {"location": location, "temp": "25°C", "condition": "Sunny"}

# 3. Add to dispatcher
def execute_function(function_name, parameters):
    # ... existing code ...
    elif function_name == "get_weather":
        return get_weather(parameters["location"])
```

The function will automatically be available to the AI!

## 🔐 Security Notes

### Current Setup (Development)
- ✅ API keys stored in `.env` file on server
- ✅ Never sent to browser
- ✅ Ephemeral tokens expire automatically

### Production Recommendations
- 🔒 Use Azure Key Vault for API keys
- 🔒 Add user authentication (JWT, OAuth)
- 🔒 Implement rate limiting per user
- 🔒 Add HTTPS with proper certificates
- 🔒 Set CORS restrictions
- 🔒 Log all sessions for audit
- 🔒 Add session quotas and billing

## 🛠️ Development

### Project Structure

```
AI-realtime-talk/
├── app.py                 # Flask backend (secure proxy)
├── templates/
│   └── index.html        # Frontend (WebRTC client)
├── pyproject.toml        # Dependencies (for uv)
├── requirements.txt      # Dependencies (for pip)
├── Dockerfile            # Docker image definition
├── docker-compose.yml    # Docker Compose configuration
├── .dockerignore         # Docker ignore patterns
├── .env                  # Credentials (gitignored)
├── env.template          # Template for credentials
└── README.md            # This file
```

### Running with Different Tools

**UV (Recommended)**:
```bash
uv run app.py
```

**Pip + venv**:
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

**Docker**:
```bash
# Build the image
docker build -t realtime-chat .

# Run with environment file
docker run -p 8080:8080 --env-file .env realtime-chat

# Or run with environment variables
docker run -p 8080:8080 \
  -e AZURE_OPENAI_ENDPOINT="your-endpoint" \
  -e AZURE_OPENAI_API_KEY="your-key" \
  -e AZURE_OPENAI_DEPLOYMENT_NAME="gpt-realtime-mini" \
  -e AZURE_OPENAI_API_VERSION="2025-04-01-preview" \
  -e AZURE_REGION="eastus2" \
  realtime-chat
```

**Docker Compose**:
```bash
docker-compose up
```

## 🐛 Troubleshooting

### "Failed to create session"
- Check your `.env` file has correct credentials
- Verify your Azure OpenAI deployment is active
- Check deployment name matches exactly
- Ensure API version is `2024-10-01-preview` or later

### "WebRTC handshake failed"
- Check `AZURE_REGION` matches your resource region
- Verify the region supports Realtime API
- Check browser console for detailed errors

### "Microphone access denied"
- Allow microphone permissions in browser settings
- Use HTTPS or localhost (required for getUserMedia)
- Check microphone is not used by another app

### Browser Compatibility
- ✅ Chrome/Edge (Recommended)
- ✅ Firefox
- ⚠️ Safari (may have WebRTC issues)
- ❌ IE11 (not supported)

## 📊 Monitoring & Logging

Flask logs all important events:

```python
# View logs in terminal
- Session creation requests
- Azure API responses
- WebRTC connection status
- Errors and warnings
```

Add your own logging:

```python
import logging

@app.route('/api/session', methods=['POST'])
def create_session():
    user_id = request.headers.get('X-User-ID')
    logging.info(f"Session created for user: {user_id}")
    # ... rest of code
```

## 💰 Cost Optimization

Azure OpenAI Realtime API pricing:
- **Audio input**: Per second
- **Audio output**: Per second
- **Text tokens**: Per 1K tokens

Tips to reduce costs:
1. Implement session timeout limits
2. Add user quotas
3. Cache common responses
4. Monitor usage via Azure Portal
5. Use shorter instructions
6. Implement voice activity detection threshold

## 🐳 Docker Deployment

### Quick Start with Docker

1. **Build the image:**
   ```bash
   docker build -t realtime-chat .
   ```

2. **Run with .env file:**
   ```bash
   docker run -p 8080:8080 --env-file .env realtime-chat
   ```

3. **Or run with inline environment variables:**
   ```bash
   docker run -p 8080:8080 \
     -e AZURE_OPENAI_ENDPOINT="your-endpoint" \
     -e AZURE_OPENAI_API_KEY="your-key" \
     -e AZURE_OPENAI_DEPLOYMENT_NAME="gpt-realtime-mini" \
     -e AZURE_OPENAI_API_VERSION="2025-04-01-preview" \
     -e AZURE_REGION="eastus2" \
     realtime-chat
   ```

4. **Access the app:** http://localhost:8080

### Docker Compose (Recommended)

1. **Start the application:**
   ```bash
   docker-compose up
   ```

2. **Run in background:**
   ```bash
   docker-compose up -d
   ```

3. **View logs:**
   ```bash
   docker-compose logs -f
   ```

4. **Stop the application:**
   ```bash
   docker-compose down
   ```

### Docker Features

- ✅ **Lightweight**: Uses Python 3.11 slim image
- ✅ **Health checks**: Automatic health monitoring
- ✅ **Auto-restart**: Restarts on failure
- ✅ **Optimized**: Multi-stage caching for faster builds
- ✅ **Secure**: No secrets in image, only via environment variables

## 🚀 Cloud Deployment

### Deploy to Azure App Service

```bash
# Install Azure CLI
az login

# Create App Service
az webapp up --name my-realtime-chat --runtime "PYTHON:3.9"

# Set environment variables
az webapp config appsettings set \
  --name my-realtime-chat \
  --settings \
  AZURE_OPENAI_ENDPOINT="your-endpoint" \
  AZURE_OPENAI_API_KEY="your-key"
```

### Deploy Docker to Azure Container Instances

```bash
# Login to Azure
az login

# Create resource group
az group create --name realtime-chat-rg --location eastus2

# Create Azure Container Registry (ACR)
az acr create --resource-group realtime-chat-rg \
  --name realtimechatacr --sku Basic

# Login to ACR
az acr login --name realtimechatacr

# Tag and push image
docker tag realtime-chat realtimechatacr.azurecr.io/realtime-chat:latest
docker push realtimechatacr.azurecr.io/realtime-chat:latest

# Deploy to Azure Container Instances
az container create \
  --resource-group realtime-chat-rg \
  --name realtime-chat \
  --image realtimechatacr.azurecr.io/realtime-chat:latest \
  --dns-name-label realtime-chat-app \
  --ports 8080 \
  --environment-variables \
    AZURE_OPENAI_ENDPOINT="your-endpoint" \
    AZURE_OPENAI_DEPLOYMENT_NAME="gpt-realtime-mini" \
    AZURE_OPENAI_API_VERSION="2025-04-01-preview" \
    AZURE_REGION="eastus2" \
  --secure-environment-variables \
    AZURE_OPENAI_API_KEY="your-key" \
  --registry-login-server realtimechatacr.azurecr.io \
  --registry-username realtimechatacr \
  --registry-password $(az acr credential show --name realtimechatacr --query "passwords[0].value" -o tsv)

# Get the URL
az container show --resource-group realtime-chat-rg \
  --name realtime-chat \
  --query "{FQDN:ipAddress.fqdn,ProvisioningState:provisioningState}" \
  --out table
```

### Deploy to Railway/Render/Heroku

1. Connect your Git repository
2. Add environment variables in dashboard
3. Deploy automatically on push

Or use Docker:
- Railway: Automatically detects Dockerfile
- Render: Select "Docker" as environment
- Heroku: Use container registry

## 📝 License

MIT License - Feel free to use this for your projects!

## 🤝 Contributing

Contributions welcome! Areas to improve:
- [ ] Add user authentication
- [x] Implement function calling (✅ Done!)
- [ ] Add conversation history
- [x] Create Docker image (✅ Done!)
- [ ] Add more voice options
- [ ] Implement session recording
- [ ] Add text chat alongside voice
- [ ] Create admin dashboard
- [ ] Add more function examples (weather API, database queries, etc.)
- [ ] Kubernetes deployment manifests
- [ ] CI/CD pipeline

## 📚 Resources

- [Azure OpenAI Realtime API Docs](https://learn.microsoft.com/en-us/azure/ai-services/openai/realtime-audio-quickstart)
- [WebRTC API Documentation](https://developer.mozilla.org/en-US/docs/Web/API/WebRTC_API)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [UV Package Manager](https://github.com/astral-sh/uv)

## 💡 Use Cases

Perfect for building:
- 🎯 Voice-based customer support
- 📚 Language learning apps
- 🏥 Healthcare voice assistants
- 🎮 Gaming NPCs with voice
- 📱 Mobile voice companions
- 🏢 Enterprise voice bots
- 🎓 Educational tutors

---

Built with ❤️ using Flask, Azure OpenAI, and WebRTC
