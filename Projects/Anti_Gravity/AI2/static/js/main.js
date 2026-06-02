// Main JS for PersonaLearn

let sessionId = localStorage.getItem('persona_session_id') || null;
if (!sessionId) {
    sessionId = crypto.randomUUID();
    localStorage.setItem('persona_session_id', sessionId);
}

// DOM Elements
const chatPanel = document.getElementById('chatPanel');
const labPanel = document.getElementById('labPanel');
const chatMessages = document.getElementById('chatMessages');
const userInput = document.getElementById('userInput');
const sendBtn = document.getElementById('sendBtn');
const closeLabBtn = document.getElementById('closeLabBtn');

// Lab Elements
const visualLab = document.getElementById('visualLab');
const codeLab = document.getElementById('codeLab');
const generatedImage = document.getElementById('generatedImage');
const imageLoading = document.getElementById('imageLoading');
const consoleText = document.getElementById('consoleText');
const runCodeBtn = document.getElementById('runCodeBtn');

// Monaco Editor Instance
let editor = null;

// --- Initialization ---
document.addEventListener('DOMContentLoaded', () => {
    // Initial greeting
    setTimeout(() => {
        addMessage('ai', "Ready! I've loaded your profile. What would you like to learn today?");
    }, 1000);

    // Init Monaco
    require.config({ paths: { 'vs': 'https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.36.1/min/vs' }});
    require(['vs/editor/editor.main'], function() {
        editor = monaco.editor.create(document.getElementById('monacoEditorContainer'), {
            value: '# Python Code Lab\nprint("Hello World")',
            language: 'python',
            theme: 'vs-dark',
            automaticLayout: true
        });
    });
});

// --- Event Listeners ---
sendBtn.addEventListener('click', sendMessage);
userInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

closeLabBtn.addEventListener('click', closeLab);

runCodeBtn.addEventListener('click', async () => {
    const code = editor.getValue();
    consoleText.innerText = "> Running...";
    
    try {
        const res = await fetch('/run_code', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ code })
        });
        const data = await res.json();
        consoleText.innerText = data.output || data.error;
    } catch (e) {
        consoleText.innerText = "Error: " + e.message;
    }
});

// --- Functions ---

async function sendMessage() {
    const text = userInput.value.trim();
    if (!text) return;

    // UI Updates
    addMessage('user', text);
    userInput.value = '';
    
    // Send to Backend
    try {
        const res = await fetch('/chat', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ message: text, session_id: sessionId })
        });
        const data = await res.json();
        
        if (data.error) {
            addMessage('ai', "Error: " + data.error);
        } else {
            processResponse(data.response);
        }
    } catch (e) {
        addMessage('ai', "Connection Error: " + e.message);
    }
}

function addMessage(role, text) {
    const div = document.createElement('div');
    div.className = `message ${role}-message`;
    
    const avatar = document.createElement('div');
    avatar.className = 'avatar';
    avatar.innerHTML = role === 'ai' ? '<i class="fa-solid fa-robot"></i>' : '<i class="fa-solid fa-user"></i>';
    
    const content = document.createElement('div');
    content.className = 'content';
    content.innerText = text; // Text content for safety, but we might want HTML for formatting later
    
    div.appendChild(avatar);
    div.appendChild(content);
    
    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function processResponse(response) {
    // 1. Check for Magic Signals
    
    // A. Image Signal: "IMAGE_GENERATED: /path/to/img"
    const imgMatch = response.match(/IMAGE_GENERATED: ([\w\/\.\-]+)/);
    if (imgMatch) {
        const imgPath = imgMatch[1];
        openLab('visual');
        loadImage(imgPath);
        // Remove the signal from text to keep chat clean
        response = response.replace(imgMatch[0], "(Opening Visual Lab...)");
    }

    // B. Code Signal: ```python ... ```
    // We look for code blocks. If found, we extract the LAST code block to put in the editor.
    const codeMatch = response.match(/```python([\s\S]*?)```/);
    if (codeMatch) {
        const code = codeMatch[1].trim();
        openLab('code');
        if (editor) editor.setValue(code);
        // We keep the code in chat too, or we could remove it. Let's keep it.
    }

    addMessage('ai', response);
}

function openLab(mode) {
    // Slide open
    chatPanel.classList.add('shrunk');
    labPanel.classList.add('open');
    
    // Switch Content
    visualLab.classList.add('hidden');
    codeLab.classList.add('hidden');
    
    if (mode === 'visual') {
        visualLab.classList.remove('hidden');
        document.getElementById('labTitle').innerHTML = '<i class="fa-solid fa-image"></i> Visual Lab';
    } else {
        codeLab.classList.remove('hidden');
        document.getElementById('labTitle').innerHTML = '<i class="fa-solid fa-code"></i> Code Lab';
    }
}

function closeLab() {
    chatPanel.classList.remove('shrunk');
    labPanel.classList.remove('open');
}

function loadImage(path) {
    generatedImage.style.display = 'none';
    imageLoading.style.display = 'flex';
    
    generatedImage.src = path;
    generatedImage.onload = () => {
        imageLoading.style.display = 'none';
        generatedImage.style.display = 'block';
    };
    generatedImage.onerror = () => {
        imageLoading.innerText = "Failed to load image.";
    };
}
