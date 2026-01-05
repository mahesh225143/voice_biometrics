let mediaRecorder;
let audioChunks = [];
const API_BASE = '/api/v1/voice';

// --- TABS ---
function switchTab(tab) {
    document.querySelectorAll('.view').forEach(el => el.classList.add('hidden'));
    document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));

    document.getElementById(`${tab}-view`).classList.remove('hidden');
    // Find button that calls this function (rough heuristic)
    const btns = document.querySelectorAll('.tab-btn');
    if (tab === 'login') btns[0].classList.add('active');
    else btns[1].classList.add('active');
}

// --- RECORDING LOGIC ---
async function startRecording(btnId, ringClass) {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorder = new MediaRecorder(stream);
    audioChunks = [];

    const btn = document.getElementById(btnId);
    const ring = document.querySelector(ringClass);

    btn.classList.add('recording');
    ring.classList.add('active');

    // Change icon
    btn.innerHTML = '<i class="fa-solid fa-stop"></i>';

    mediaRecorder.ondataavailable = event => {
        audioChunks.push(event.data);
    };

    mediaRecorder.start();
}

function stopRecording(btnId, ringClass) {
    return new Promise(resolve => {
        const btn = document.getElementById(btnId);
        const ring = document.querySelector(ringClass);

        btn.classList.remove('recording');
        ring.classList.remove('active');
        btn.innerHTML = btnId.includes('login') ? '<i class="fa-solid fa-microphone"></i>' : '<i class="fa-solid fa-microphone-lines"></i>';

        mediaRecorder.onstop = () => {
            const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
            resolve(audioBlob);
        };

        mediaRecorder.stop();
        mediaRecorder.stream.getTracks().forEach(track => track.stop());
    });
}

function blobToBase64(blob) {
    return new Promise((resolve, _) => {
        const reader = new FileReader();
        reader.onloadend = () => resolve(reader.result.split(',')[1]);
        reader.readAsDataURL(blob);
    });
}

// --- LOGIN FLOW ---
let isLoginRecording = false;
document.getElementById('login-mic-btn').addEventListener('click', async () => {
    const statusEl = document.getElementById('login-status');
    const resultEl = document.getElementById('login-result');
    resultEl.classList.add('hidden');

    if (!isLoginRecording) {
        statusEl.textContent = "Listening...";
        isLoginRecording = true;
        await startRecording('login-mic-btn', '#login-view .visualizer-ring');
    } else {
        isLoginRecording = false;
        statusEl.textContent = "Processing...";
        const blob = await stopRecording('login-mic-btn', '#login-view .visualizer-ring');

        try {
            const base64Audio = await blobToBase64(blob);
            const response = await fetch(`${API_BASE}/login`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ audio_base64: base64Audio })
            });
            const data = await response.json();

            resultEl.classList.remove('hidden');
            if (data.authenticated) {
                resultEl.className = 'result-card success';
                resultEl.innerHTML = `<i class="fa-solid fa-check-circle"></i> Authenticated<br><small>${data.voice_id.substring(0, 8)}... (${(data.confidence * 100).toFixed(1)}%)</small>`;
                statusEl.textContent = "Access Granted";
            } else {
                resultEl.className = 'result-card error';
                resultEl.innerHTML = `<i class="fa-solid fa-times-circle"></i> Denied<br><small>${data.reason || 'Low confidence'}</small>`;
                statusEl.textContent = "Try again";
            }
        } catch (e) {
            statusEl.textContent = "Error during login";
            console.error(e);
        }
    }
});

// --- ENROLL FLOW ---
let isEnrollRecording = false;
document.getElementById('enroll-mic-btn').addEventListener('click', async () => {
    const statusEl = document.getElementById('enroll-status');
    const resultEl = document.getElementById('enroll-result');
    const username = document.getElementById('username').value;

    if (!username) {
        alert("Please enter a User Ref ID first");
        return;
    }

    resultEl.classList.add('hidden');

    if (!isEnrollRecording) {
        statusEl.textContent = "Recording (Speak for 5s)...";
        isEnrollRecording = true;
        await startRecording('enroll-mic-btn', '#enroll-view .visualizer-ring');
    } else {
        isEnrollRecording = false;
        statusEl.textContent = "Enrolling...";
        const blob = await stopRecording('enroll-mic-btn', '#enroll-view .visualizer-ring');

        try {
            const base64Audio = await blobToBase64(blob);
            const response = await fetch(`${API_BASE}/enroll`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    audio_base64: base64Audio,
                    metadata: { external_user_ref: username }
                })
            });
            const data = await response.json();

            resultEl.classList.remove('hidden');
            if (response.ok) {
                resultEl.className = 'result-card success';
                resultEl.innerHTML = `<i class="fa-solid fa-user-check"></i> Enrolled!<br><small>ID: ${data.voice_id.substring(0, 8)}...</small>`;
                statusEl.textContent = "Ready to Login";
            } else {
                resultEl.className = 'result-card error';
                resultEl.innerHTML = `<i class="fa-solid fa-exclamation-triangle"></i> Enrollment Failed<br><small>${data.detail || 'Unknown error'}</small>`;
                statusEl.textContent = "Failed";
            }
        } catch (e) {
            statusEl.textContent = "Network Error";
            console.error(e);
        }
    }
});
