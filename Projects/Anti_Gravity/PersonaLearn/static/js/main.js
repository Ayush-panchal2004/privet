let sessionId = localStorage.getItem('session_id');
if (!sessionId) {
    sessionId = 'user-' + Math.random().toString(36).substr(2, 9);
    localStorage.setItem('session_id', sessionId);
}

let editor;

// Initialize Monaco (Standard)
require.config({ paths: { 'vs': 'https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.39.0/min/vs' } });
require(['vs/editor/editor.main'], function () {
    editor = monaco.editor.create(document.getElementById('monaco-container'), {
        value: "# Waiting for instructions...",
        language: 'python',
        theme: 'vs-dark',
        automaticLayout: true
    });
});

// --- CHAT LOGIC ---
async function sendMessage() {
    const inputField = document.getElementById('user-input');
    const message = inputField.value.trim();
    if (!message) return;

    addMessage(message, 'user');
    inputField.value = '';
    const thinkingId = addMessage("Thinking...", 'ai', true);

    try {
        const response = await fetch('/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: message, session_id: sessionId })
        });
        const data = await response.json();
        removeMessage(thinkingId);
        processAIResponse(data.response);
    } catch (error) {
        removeMessage(thinkingId);
        addMessage("Error: Could not connect.", 'ai');
    }
}

function processAIResponse(text) {
    // REGEX: Find Code
    const codeMatch = text.match(/```python([\s\S]*?)```/);

    // REGEX: Find Image Signal
    // FIX: Now accepts .png, .jpg, .jpeg, or .gif
    const imgMatch = text.match(/IMAGE_GENERATED: ([\/a-zA-Z0-9_.]+\.(png|jpg|jpeg|gif))/i);

    let cleanText = text;

    // 1. HANDLE CODE
    if (codeMatch) {
        const code = codeMatch[1].trim();
        cleanText = cleanText.replace(codeMatch[0], "*(I have opened the Code Lab for you)*");

        activateLabMode();
        switchLab('code');
        setTimeout(() => { if (editor) editor.setValue(code); }, 600);
    }

    // 2. HANDLE IMAGES
    if (imgMatch) {
        const imgUrl = imgMatch[1]; // The path found by regex
        cleanText = cleanText.replace(imgMatch[0], "*(I have generated a visualization for you)*");

        activateLabMode();
        switchLab('visual');

        // Inject the Image Tag
        const container = document.getElementById('visual-container');
        // We add a random query param (?t=...) to force the browser to reload the image
        container.innerHTML = `<img src="${imgUrl}?t=${new Date().getTime()}" style="max-width: 100%; max-height: 100%; border-radius: 8px; box-shadow: 0 0 20px rgba(0,0,0,0.5);">`;
    }

    addMessage(cleanText, 'ai');
}

// --- LAB LOGIC ---

// Triggers the CSS Animation
function activateLabMode() {
    document.querySelector('.app-container').classList.add('lab-active');
    // Force editor to resize after animation
    setTimeout(() => { if (editor) editor.layout(); }, 650);
}

function switchLab(type) {
    // If lab isn't open yet, open it
    activateLabMode();

    document.getElementById('code-lab').classList.remove('active');
    document.getElementById('visual-lab').classList.remove('active');
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));

    if (type === 'code') {
        document.getElementById('code-lab').classList.add('active');
        document.querySelector('.tab-btn:nth-child(1)').classList.add('active');
    } else {
        document.getElementById('visual-lab').classList.add('active');
        document.querySelector('.tab-btn:nth-child(2)').classList.add('active');
    }
}

// --- RUN CODE LOGIC (Connects to Backend) ---
async function runCode() {
    if (!editor) return;
    const code = editor.getValue();
    const outputBox = document.getElementById('code-output');

    outputBox.innerText = "Running...";

    try {
        const response = await fetch('/run_code', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ code: code })
        });
        const data = await response.json();

        // Display Output
        outputBox.innerText = data.result || data.error;
    } catch (e) {
        outputBox.innerText = "Error: Failed to execute code.";
    }
}

// --- HELPERS ---
function addMessage(text, sender, isTemp = false) {
    const history = document.getElementById('chat-history');
    const div = document.createElement('div');
    div.className = `message ${sender}-message`;
    div.innerText = text;
    if (isTemp) div.id = 'temp-msg';
    history.appendChild(div);
    history.scrollTop = history.scrollHeight;
    return div.id;
}

function removeMessage(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
}

document.getElementById('user-input').addEventListener('keypress', function (e) {
    if (e.key === 'Enter') sendMessage();
});