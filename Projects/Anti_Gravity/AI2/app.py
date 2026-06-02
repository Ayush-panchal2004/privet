from flask import Flask, render_template, request, jsonify
import uuid
from agent.core import generate_response
from agent.tools import run_python_code

app = Flask(__name__)

# Ensure static/generated exists for images
import os
os.makedirs(os.path.join(app.root_path, 'static', 'generated'), exist_ok=True)

@app.route('/')
def home():
    """Renders the main UI."""
    # Generate a new session ID if one doesn't exist in the client side (handled via JS usually, 
    # but here we can just pass a default one or let JS handle it. 
    # For simplicity, we'll let the frontend generate/manage the session ID or pass it here.)
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """Handles chat messages."""
    data = request.json
    user_message = data.get('message')
    session_id = data.get('session_id')
    
    if not session_id:
        session_id = str(uuid.uuid4())
    
    if not user_message:
        return jsonify({"error": "No message provided"}), 400

    try:
        response_text = generate_response(user_message, session_id)
        return jsonify({
            "response": response_text,
            "session_id": session_id
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/run_code', methods=['POST'])
def run_code():
    """Executes Python code from the frontend Code Lab."""
    data = request.json
    code = data.get('code')
    
    if not code:
        return jsonify({"error": "No code provided"}), 400

    output = run_python_code(code)
    return jsonify({"output": output})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
