from flask import Flask, jsonify, request, render_template
import uuid
from agent.core import generate_response
# NEW: Import the tool so the backend can execute code from the frontend
from agent.tools import run_python_code 
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/test_ai')
def test_ai():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return jsonify({"error": "GOOGLE_API_KEY not set"}), 500
    
    # Use a fixed session ID for testing
    response = generate_response("Say hello to the PersonaLearn user!", "test_session")
    return jsonify({"response": response})

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    if not data or 'message' not in data:
        return jsonify({"error": "Invalid request. 'message' field required."}), 400
    
    prompt = data['message']
    session_id = data.get('session_id')
    
    if not session_id:
        session_id = str(uuid.uuid4())
        
    response = generate_response(prompt, session_id)
    return jsonify({"response": response, "session_id": session_id})

# NEW ROUTE: Handles the "Run Code" button from the Lab
@app.route('/run_code', methods=['POST'])
def execute_code():
    data = request.json
    # Get the code string sent from the frontend editor
    code = data.get('code', '')
    
    # Execute it using our safe tool
    output = run_python_code(code)
    
    # Return the result to be displayed in the console
    return jsonify({"result": output})

if __name__ == '__main__':
    app.run(debug=True)