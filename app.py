import os
import requests
from datetime import datetime
from zoneinfo import ZoneInfo
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Azure OpenAI Configuration
AZURE_OPENAI_ENDPOINT = os.getenv('AZURE_OPENAI_ENDPOINT')
AZURE_OPENAI_API_KEY = os.getenv('AZURE_OPENAI_API_KEY')
AZURE_OPENAI_DEPLOYMENT = os.getenv('AZURE_OPENAI_DEPLOYMENT_NAME', 'gpt-realtime-mini')
API_VERSION = os.getenv('AZURE_OPENAI_API_VERSION', '2025-04-01-preview')

# Validate environment variables
if not AZURE_OPENAI_ENDPOINT or not AZURE_OPENAI_API_KEY:
    print("WARNING: Missing Azure OpenAI credentials in .env file")
    print("Please set AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_API_KEY")

# Tool definitions for function calling
TOOLS = [
    {
        "type": "function",
        "name": "get_current_time",
        "description": "Get the current time in a specific timezone",
        "parameters": {
            "type": "object",
            "properties": {
                "timezone": {
                    "type": "string",
                    "description": "Timezone name (e.g., 'America/New_York', 'Asia/Kolkata', 'UTC')",
                    "default": "Asia/Kolkata"
                }
            }
        }
    },
    {
        "type": "function",
        "name": "calculator",
        "description": "Perform basic arithmetic calculations",
        "parameters": {
            "type": "object",
            "properties": {
                "operation": {
                    "type": "string",
                    "enum": ["add", "subtract", "multiply", "divide"],
                    "description": "The arithmetic operation to perform"
                },
                "a": {"type": "number", "description": "First number"},
                "b": {"type": "number", "description": "Second number"}
            },
            "required": ["operation", "a", "b"]
        }
    }
]


# Function implementations
def get_current_time(timezone="Asia/Kolkata"):
    """Get current time in specified timezone"""
    print(f"\n{'='*50}")
    print(f"🕐 FUNCTION CALL: get_current_time")
    print(f"📍 Timezone: {timezone}")
    print(f"{'='*50}")
    
    try:
        tz = ZoneInfo(timezone)
        current_time = datetime.now(tz)
        formatted_time = current_time.strftime("%I:%M %p, %A, %B %d, %Y")
        
        result = {
            "timezone": timezone,
            "time": formatted_time,
            "iso_format": current_time.isoformat()
        }
        
        print(f"✅ Result: {formatted_time}")
        print(f"{'='*50}\n")
        
        return result
    except Exception as e:
        error_msg = f"Error getting time for timezone {timezone}: {str(e)}"
        print(f"❌ Error: {error_msg}")
        print(f"{'='*50}\n")
        return {"error": error_msg}


def calculator(operation, a, b):
    """Perform basic arithmetic calculations"""
    print(f"\n{'='*50}")
    print(f"🧮 FUNCTION CALL: calculator")
    print(f"📊 Operation: {operation}")
    print(f"🔢 Numbers: {a} and {b}")
    print(f"{'='*50}")
    
    try:
        if operation == "add":
            result = a + b
        elif operation == "subtract":
            result = a - b
        elif operation == "multiply":
            result = a * b
        elif operation == "divide":
            if b == 0:
                error_msg = "Cannot divide by zero"
                print(f"❌ Error: {error_msg}")
                print(f"{'='*50}\n")
                return {"error": error_msg}
            result = a / b
        else:
            error_msg = f"Unknown operation: {operation}"
            print(f"❌ Error: {error_msg}")
            print(f"{'='*50}\n")
            return {"error": error_msg}
        
        response = {
            "operation": operation,
            "a": a,
            "b": b,
            "result": result
        }
        
        print(f"✅ Result: {a} {operation} {b} = {result}")
        print(f"{'='*50}\n")
        
        return response
    except Exception as e:
        error_msg = f"Calculation error: {str(e)}"
        print(f"❌ Error: {error_msg}")
        print(f"{'='*50}\n")
        return {"error": error_msg}


# Function dispatcher
def execute_function(function_name, parameters):
    """Execute a function by name with given parameters"""
    print(f"\n🎯 Dispatching function: {function_name}")
    print(f"📦 Parameters: {parameters}")
    
    if function_name == "get_current_time":
        timezone = parameters.get("timezone", "Asia/Kolkata")
        return get_current_time(timezone)
    elif function_name == "calculator":
        operation = parameters.get("operation")
        a = parameters.get("a")
        b = parameters.get("b")
        return calculator(operation, a, b)
    else:
        error_msg = f"Unknown function: {function_name}"
        print(f"❌ {error_msg}\n")
        return {"error": error_msg}


@app.route('/')
def index():
    """Serve the main chat interface"""
    return render_template('index.html')


@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'endpoint_configured': bool(AZURE_OPENAI_ENDPOINT),
        'api_key_configured': bool(AZURE_OPENAI_API_KEY),
        'deployment': AZURE_OPENAI_DEPLOYMENT
    })


@app.route('/api/session', methods=['POST'])
def create_session():
    """
    Create an ephemeral session with Azure OpenAI Realtime API.
    Uses static instructions defined in the backend.
    """
    try:
        # Get optional parameters from request
        data = request.get_json() or {}
        voice = data.get('voice', 'alloy')
        
        # Static instructions defined in backend
        instructions = """You are a helpful AI assistant. Speak clearly and provide concise, accurate responses.

You have access to the following functions:
1. get_current_time - Use this to get the current time in any timezone. Default timezone is Asia/Kolkata (IST). Call this when users ask about time, current time, what time it is, etc.
2. calculator - Use this to perform arithmetic calculations (add, subtract, multiply, divide). Call this when users ask math questions or need calculations.

Always use these functions when appropriate rather than guessing or making up information."""
        
        # Construct the sessions API URL
        base_url = AZURE_OPENAI_ENDPOINT.rstrip('/')
        if '/openai' in base_url:
            base_url = base_url.split('/openai')[0]
        sessions_url = f"{base_url}/openai/realtimeapi/sessions?api-version={API_VERSION}"
        
        print(f"Creating session with Azure OpenAI...")
        print(f"Voice: {voice}")
        print(f"Instructions: {instructions[:100]}...")
        print(f"Tools: {len(TOOLS)} functions registered")
        
        # Prepare request payload with tools
        payload = {
            "model": AZURE_OPENAI_DEPLOYMENT,
            "voice": voice,
            "instructions": instructions,
            "tools": TOOLS
        }
        
        # Call Azure OpenAI to create session
        response = requests.post(
            sessions_url,
            headers={
                "api-key": AZURE_OPENAI_API_KEY,
                "Content-Type": "application/json"
            },
            json=payload,
            timeout=30
        )
        
        # Check if request was successful
        if not response.ok:
            error_text = response.text
            print(f"Azure API Error: {response.status_code} - {error_text}")
            return jsonify({
                'error': 'Failed to create session',
                'details': error_text,
                'status_code': response.status_code
            }), response.status_code
        
        # Parse response
        session_data = response.json()
        
        print(f"Session created successfully: {session_data.get('id', 'unknown')}")
        
        # Return session data to client
        return jsonify({
            'session_id': session_data.get('id'),
            'ephemeral_key': session_data.get('client_secret', {}).get('value'),
            'expires_at': session_data.get('expires_at'),
            'deployment': AZURE_OPENAI_DEPLOYMENT
        })
        
    except requests.exceptions.Timeout:
        print("Request to Azure timed out")
        return jsonify({'error': 'Request timeout'}), 504
        
    except requests.exceptions.RequestException as e:
        print(f"Request error: {str(e)}")
        return jsonify({'error': 'Network error', 'details': str(e)}), 500
        
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        return jsonify({'error': 'Internal server error', 'details': str(e)}), 500


@app.route('/api/config', methods=['GET'])
def get_config():
    """
    Get client configuration (without exposing API keys).
    Returns the WebRTC endpoint URL and deployment name.
    """
    try:
        # Default region for WebRTC URL
        region = os.getenv('AZURE_REGION', 'eastus2')
        webrtc_url = f"https://{region}.realtimeapi-preview.ai.azure.com/v1/realtimertc"
        
        return jsonify({
            'webrtc_url': webrtc_url,
            'deployment': AZURE_OPENAI_DEPLOYMENT,
            'api_version': API_VERSION
        })
        
    except Exception as e:
        print(f"Error getting config: {str(e)}")
        return jsonify({'error': 'Failed to get configuration'}), 500


@app.route('/api/execute-function', methods=['POST'])
def execute_function_endpoint():
    """
    Execute a function call from the AI.
    Receives function name and parameters, executes the function, and returns the result.
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        function_name = data.get('function_name')
        parameters = data.get('parameters', {})
        
        if not function_name:
            return jsonify({'error': 'function_name is required'}), 400
        
        print(f"\n📞 API Call: /api/execute-function")
        print(f"Function: {function_name}")
        print(f"Parameters: {parameters}")
        
        # Execute the function
        result = execute_function(function_name, parameters)
        
        return jsonify({
            'success': True,
            'function_name': function_name,
            'result': result
        })
        
    except Exception as e:
        error_msg = f"Error executing function: {str(e)}"
        print(f"❌ {error_msg}")
        return jsonify({
            'success': False,
            'error': error_msg
        }), 500


if __name__ == '__main__':
    print('=' * 50)
    print('🚀 Starting Flask Realtime Voice Chat Server')
    print('=' * 50)
    print(f'📡 Server: http://localhost:8080')
    print(f'🔧 Azure Endpoint: {AZURE_OPENAI_ENDPOINT}')
    print(f'🤖 Deployment: {AZURE_OPENAI_DEPLOYMENT}')
    print(f'🛠️  Available Functions: {len(TOOLS)}')
    print('=' * 50)
    print('💡 API Endpoints:')
    print('   GET  /                    - Web interface')
    print('   GET  /health              - Health check')
    print('   POST /api/session         - Create ephemeral session')
    print('   GET  /api/config          - Get client config')
    print('   POST /api/execute-function - Execute AI function calls')
    print('=' * 50)
    print('🔧 Registered Functions:')
    for tool in TOOLS:
        print(f'   • {tool["name"]}: {tool["description"]}')
    print('=' * 50)
    
    app.run(debug=True, host='0.0.0.0', port=8080)
