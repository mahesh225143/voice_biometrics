const API_URL = "http://127.0.0.1:8000/api/v1/voice";
let mediaRecorder;
let audioChunks = [];
let audioBlob = null;
let currentMode = 'enroll'; // 'enroll' or 'login'

// UI Elements
const tabs = document.querySelectorAll('.tab-btn');
const contents = document.querySelectorAll('.tab-content');
const enrollRecordBtn = document.getElementById('enroll-record-btn');
const loginRecordBtn = document.getElementById('login-record-btn');
const enrollSubmitBtn = document.getElementById('enroll-submit-btn');
const loginSubmitBtn = document.getElementById('login-submit-btn');
const statusBox = document.getElementById('status-box');
const statusTitle = document.getElementById('status-title');
const statusMsg = document.getElementById('status-msg');
const statusJson = document.getElementById('status-json');

// Tab Switching
tabs.forEach(tab => {
    tab.addEventListener('click', () => {
        tabs.forEach(t => t.classList.remove('active'));
        contents.forEach(c => c.classList.remove('active'));
        tab.classList.add('active');
        document.getElementById(tab.dataset.tab).classList.add('active');
        currentMode = tab.dataset.tab;
        resetRecordingState();
    });
});

// Recording Logic
async function toggleRecording(btn, submitBtn) {
    if (mediaRecorder && mediaRecorder.state === 'recording') {
        mediaRecorder.stop();
        btn.classList.remove('recording');
        btn.innerHTML = '<span class="icon">🔴</span> Record Again';
        btn.style.background = 'white';
        btn.style.color = '#0f172a';
    } else {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            mediaRecorder = new MediaRecorder(stream);
            audioChunks = [];

            mediaRecorder.ondataavailable = event => audioChunks.push(event.data);
            mediaRecorder.onstop = () => {
                const audioBlobRaw = new Blob(audioChunks, { type: 'audio/wav' });
                // We need to convert to base64
                const reader = new FileReader();
                reader.readAsDataURL(audioBlobRaw);
                reader.onloadend = () => {
                    // Remove "data:audio/wav;base64," header
                    const base64String = reader.result.split(',')[1];
                    audioBlob = base64String;
                    submitBtn.disabled = false;
                };
            };

            mediaRecorder.start();
            btn.classList.add('recording');
            btn.innerHTML = '<span class="icon">⏹️</span> Stop';
            submitBtn.disabled = true;
            statusBox.style.display = 'none';
        } catch (err) {
            alert("Microphone access denied: " + err);
        }
    }
}

function resetRecordingState() {
    audioBlob = null;
    enrollSubmitBtn.disabled = true;
    loginSubmitBtn.disabled = true;
    enrollRecordBtn.innerHTML = '<span class="icon">🔴</span> Record';
    loginRecordBtn.innerHTML = '<span class="icon">🔴</span> Record';
    enrollRecordBtn.classList.remove('recording');
    loginRecordBtn.classList.remove('recording');
    statusBox.style.display = 'none';
}

enrollRecordBtn.addEventListener('click', () => toggleRecording(enrollRecordBtn, enrollSubmitBtn));
loginRecordBtn.addEventListener('click', () => toggleRecording(loginRecordBtn, loginSubmitBtn));

// API Interaction
async function sendRequest(endpoint, payload) {
    statusBox.style.display = 'block';
    statusTitle.textContent = "Processing...";
    statusMsg.textContent = "Sending audio to server...";
    statusMsg.style.color = "#94a3b8";
    statusJson.textContent = "";

    try {
        const response = await fetch(`${API_URL}/${endpoint}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await response.json();
        statusJson.textContent = JSON.stringify(data, null, 2);

        if (response.ok) {
            statusTitle.textContent = "Success";
            statusTitle.style.color = "#22c55e";

            if (endpoint === 'enroll') {
                statusMsg.textContent = "Voice enrolled successfully!";
            } else {
                if (data.authenticated) {
                    statusMsg.textContent = "Identity Verified! Access Granted.";
                    statusMsg.style.color = "#22c55e";
                } else {
                    statusMsg.textContent = "Authentication Failed. Voice mismatch.";
                    statusMsg.style.color = "#ef4444";
                    statusTitle.style.color = "#ef4444";
                }
            }
        } else {
            throw new Error(data.detail || "Request failed");
        }
    } catch (err) {
        statusTitle.textContent = "Error";
        statusTitle.style.color = "#ef4444";
        statusMsg.textContent = err.message;
        statusMsg.style.color = "#ef4444";
    }
}

enrollSubmitBtn.addEventListener('click', () => {
    const user = document.getElementById('enroll-user').value;
    if (!audioBlob) return;
    sendRequest('enroll', {
        audio_base64: audioBlob,
        metadata: { app_id: 'web_demo', external_user_ref: user }
    });
});

loginSubmitBtn.addEventListener('click', () => {
    if (!audioBlob) return;
    sendRequest('login', {
        audio_base64: audioBlob
    });
});
