/**
 * Voice AI Assistant - Frontend JavaScript
 */

// Configuration
const API_BASE_URL = 'http://localhost:8000';

// State
let isRecording = false;
let mediaRecorder = null;
let audioChunks = [];

// DOM Elements
const recordBtn = document.getElementById('recordBtn');
const recordingStatus = document.getElementById('recordingStatus');
const conversationArea = document.getElementById('conversationArea');
const memoriesArea = document.getElementById('memoriesArea');
const loadingOverlay = document.getElementById('loadingOverlay');
const clearConversationBtn = document.getElementById('clearConversation');
const refreshMemoriesBtn = document.getElementById('refreshMemories');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    console.log('Voice AI Assistant initialized');
    loadMemories();
    setupEventListeners();
});

// Event Listeners
function setupEventListeners() {
    recordBtn.addEventListener('click', toggleRecording);
    clearConversationBtn.addEventListener('click', clearConversation);
    refreshMemoriesBtn.addEventListener('click', loadMemories);
}

// Recording Functions
async function toggleRecording() {
    if (!isRecording) {
        await startRecording();
    } else {
        await stopRecording();
    }
}

async function startRecording() {
    try {
        // Request microphone access
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

        // Create MediaRecorder
        mediaRecorder = new MediaRecorder(stream);
        audioChunks = [];

        mediaRecorder.ondataavailable = (event) => {
            audioChunks.push(event.data);
        };

        mediaRecorder.onstop = async () => {
            // Create audio blob
            const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });

            // Stop all tracks
            stream.getTracks().forEach(track => track.stop());

            // Send to backend
            await processVoiceQuery(audioBlob);
        };

        // Start recording
        mediaRecorder.start();
        isRecording = true;

        // Update UI
        recordBtn.classList.add('recording');
        recordBtn.querySelector('.btn-text').textContent = 'Stop Recording';
        recordBtn.querySelector('.btn-icon').textContent = '⏹️';
        recordingStatus.classList.remove('hidden');

        console.log('Recording started');
    } catch (error) {
        console.error('Error starting recording:', error);
        alert('Could not access microphone. Please check permissions.');
    }
}

async function stopRecording() {
    if (mediaRecorder && mediaRecorder.state !== 'inactive') {
        mediaRecorder.stop();
        isRecording = false;

        // Update UI
        recordBtn.classList.remove('recording');
        recordBtn.querySelector('.btn-text').textContent = 'Start Recording';
        recordBtn.querySelector('.btn-icon').textContent = '🎙️';
        recordingStatus.classList.add('hidden');

        console.log('Recording stopped');
    }
}

// API Functions
async function processVoiceQuery(audioBlob) {
    showLoading(true);

    try {
        // Create FormData
        const formData = new FormData();
        formData.append('audio', audioBlob, 'recording.webm');

        // Send to backend
        const response = await fetch(`${API_BASE_URL}/api/voice-query`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }

        const data = await response.json();
        console.log('Response:', data);

        // Display results
        displayConversation(data.user_text, data.ai_text, data.audio_url);

        // Reload memories in case something was remembered
        await loadMemories();

    } catch (error) {
        console.error('Error processing voice query:', error);
        alert('Error processing your request. Please check console for details.');
    } finally {
        showLoading(false);
    }
}

async function loadMemories() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/memories`);

        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }

        const memories = await response.json();
        displayMemories(memories);

    } catch (error) {
        console.error('Error loading memories:', error);
        memoriesArea.innerHTML = '<p class="placeholder">Error loading memories. Is the backend running?</p>';
    }
}

async function clearConversation() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/conversation/clear`, {
            method: 'DELETE'
        });

        if (response.ok) {
            conversationArea.innerHTML = '<p class="placeholder">Conversation cleared. Start a new recording!</p>';
        }
    } catch (error) {
        console.error('Error clearing conversation:', error);
    }
}

// Display Functions
function displayConversation(userText, aiText, audioUrl) {
    // Remove placeholder if exists
    const placeholder = conversationArea.querySelector('.placeholder');
    if (placeholder) {
        placeholder.remove();
    }

    // Create conversation elements
    const conversationHTML = `
        <div class="message user-message">
            <div class="message-label">You said:</div>
            <div class="message-text">${escapeHtml(userText)}</div>
        </div>
        <div class="message ai-message">
            <div class="message-label">AI Response:</div>
            <div class="message-text">${escapeHtml(aiText)}</div>
            <div class="audio-player">
                <audio controls src="${API_BASE_URL}${audioUrl}">
                    Your browser does not support audio playback.
                </audio>
            </div>
        </div>
    `;

    conversationArea.insertAdjacentHTML('beforeend', conversationHTML);

    // Scroll to bottom
    conversationArea.scrollTop = conversationArea.scrollHeight;

    // Auto-play audio (optional)
    const audioElement = conversationArea.querySelector('audio:last-of-type');
    if (audioElement) {
        audioElement.play().catch(err => {
            console.log('Auto-play prevented:', err);
        });
    }
}

function displayMemories(memories) {
    if (memories.length === 0) {
        memoriesArea.innerHTML = '<p class="placeholder">No memories yet. Say "remember that..." to save something!</p>';
        return;
    }

    const memoriesHTML = memories.map(memory => {
        const timestamp = new Date(memory.timestamp).toLocaleString();
        return `
            <div class="memory-item">
                <div class="memory-content">${escapeHtml(memory.content)}</div>
                <div class="memory-timestamp">Saved: ${timestamp}</div>
            </div>
        `;
    }).join('');

    memoriesArea.innerHTML = memoriesHTML;
}

// Utility Functions
function showLoading(show) {
    if (show) {
        loadingOverlay.classList.remove('hidden');
    } else {
        loadingOverlay.classList.add('hidden');
    }
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Error handling for network issues
window.addEventListener('online', () => {
    console.log('Network connection restored');
});

window.addEventListener('offline', () => {
    console.log('Network connection lost');
    alert('Network connection lost. Please check your internet connection.');
});
