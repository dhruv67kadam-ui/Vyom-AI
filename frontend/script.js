let currentMode = 'fast';
const chatBox = document.getElementById('chat-box');
const userInput = document.getElementById('userInput');
const sidebar = document.getElementById('sidebar');
const dropdown = document.getElementById('modeDropdown');
const modeDisplay = document.getElementById('current-mode-display');

function toggleSidebar() { sidebar.classList.toggle('hidden'); }
function toggleDropdown() { dropdown.classList.toggle('show'); }

function setMode(mode) {
    currentMode = mode;
    
    // Switch active class
    document.querySelectorAll('.dropdown-item').forEach(el => el.classList.remove('active'));
    document.getElementById(`btn-${mode}`).classList.add('active');
    
    // Play Animation
    const btn = document.getElementById(`btn-${mode}`);
    btn.classList.remove('pulse-anim');
    void btn.offsetWidth; // Trigger reflow for animation restart
    btn.classList.add('pulse-anim');
    
    // Update Dropdown Text
    modeDisplay.innerHTML = mode === 'fast' ? '⚡ Fast Thinking <span>▾</span>' : '🧠 Deep Thinking <span>▾</span>';
    dropdown.classList.remove('show');
}

function handleKeyPress(event) {
    if (event.key === 'Enter') sendMessage();
}

async function sendMessage() {
    const text = userInput.value.trim();
    if (!text) return;

    addMessage(text, 'user', 'U');
    userInput.value = '';

    const thinkingHTML = currentMode === 'deep' 
        ? `<div class="thinking"><div class="thinking-spinner"></div> Analyzing deeply...</div>` 
        : `<div class="thinking"><div class="thinking-spinner" style="border-top-color:#fff;"></div> Processing...</div>`;
    
    const vyomTextId = addMessage(thinkingHTML, 'vyom', 'V');
    const vyomTextElement = document.getElementById(vyomTextId);

    try {
        const response = await fetch('http://localhost:8000/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ prompt: text, mode: currentMode })
        });

        const reader = response.body.getReader();
        const decoder = new TextDecoder("utf-8");
        let isFirstChunk = true;

        while (true) {
            const { done, value } = await reader.read();
            if (done) break;
            
            if (isFirstChunk) { vyomTextElement.innerHTML = ''; isFirstChunk = false; }
            let chunk = decoder.decode(value);
            vyomTextElement.innerHTML += chunk.replace(/\n/g, '<br>');
            chatBox.scrollTop = chatBox.scrollHeight;
        }
    } catch (error) {
        vyomTextElement.innerHTML = "<span style='color: #ef4444;'>Backend connection failed!</span>";
    }
}

function addMessage(text, sender, initial) {
    const id = 'msg-' + Math.random().toString(36).substr(2, 9);
    const html = `<div class="message ${sender}"><div class="avatar">${initial}</div><div class="text" id="${id}">${text}</div></div>`;
    chatBox.insertAdjacentHTML('beforeend', html);
    chatBox.scrollTop = chatBox.scrollHeight;
    return id;
}