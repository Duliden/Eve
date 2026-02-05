document.addEventListener('DOMContentLoaded', () => {
    const chatArea = document.getElementById('chat-area');
    const userInput = document.getElementById('user-input');
    const sendBtn = document.getElementById('send-btn');
    const micBtn = document.getElementById('mic-btn');

    let mediaRecorder;
    let audioChunks = [];
    let isRecording = false;

    // Mic Button Handler
    micBtn.addEventListener('click', async () => {
        if (!isRecording) {
            startRecording();
        } else {
            stopRecording();
        }
    });

    async function startRecording() {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            mediaRecorder = new MediaRecorder(stream);
            audioChunks = [];

            mediaRecorder.ondataavailable = event => {
                audioChunks.push(event.data);
            };

            mediaRecorder.onstop = sendVoiceMessage;

            mediaRecorder.start();
            isRecording = true;
            micBtn.classList.add('recording');
            micBtn.style.color = '#ff4444'; // Visual indicator
        } catch (err) {
            console.error("Error accessing microphone:", err);
            alert("Could not access microphone.");
        }
    }

    function stopRecording() {
        if (mediaRecorder && isRecording) {
            mediaRecorder.stop();
            isRecording = false;
            micBtn.classList.remove('recording');
            micBtn.style.color = '';
        }
    }

    async function sendVoiceMessage() {
        const audioBlob = new Blob(audioChunks, { type: 'audio/ogg; codecs=opus' });
        const formData = new FormData();
        formData.append('audio', audioBlob, 'recording.ogg');

        addMessage("🎤 Voice Message sent", 'user');

        try {
            const response = await fetch('/api/voice', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) throw new Error('Network response was not ok');
            const data = await response.json();

            handleResponse(data);

        } catch (error) {
            console.error('Error sending voice:', error);
            addMessage("Sorry, I couldn't process the audio.", 'system');
        }
    }


    // Auto-resize textarea
    userInput.addEventListener('input', function () {
        this.style.height = 'auto';
        this.style.height = (this.scrollHeight) + 'px';
        if (this.value === '') {
            this.style.height = 'auto';
        }
    });

    // Send message on Enter (but Shift+Enter for newline)
    userInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    sendBtn.addEventListener('click', sendMessage);

    async function sendMessage() {
        const text = userInput.value.trim();
        if (!text) return;

        // Clear input
        userInput.value = '';
        userInput.style.height = 'auto';

        // Add User Message
        addMessage(text, 'user');

        // Show loading/typing indicator (optional)
        // ...

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ message: text })
            });

            if (!response.ok) {
                throw new Error('Network response was not ok');
            }

            const data = await response.json();
            handleResponse(data);

        } catch (error) {
            console.error('Error:', error);
            addMessage("Sorry, I couldn't connect to the server.", 'system');
        }
    }

    function handleResponse(data) {
        addMessage(data.reply, 'ai');
        if (data.audio_url) {
            playAudio(data.audio_url);
        }
    }

    function playAudio(url) {
        console.log('Attempting to play audio:', url);
        const audio = new Audio(url);
        audio.play()
            .then(() => {
                console.log('Audio playback started successfully');
            })
            .catch(e => {
                console.error("Audio play failed:", e);
                // If autoplay is blocked, show a play button
                if (e.name === 'NotAllowedError') {
                    console.warn('Autoplay blocked by browser. User interaction required.');
                    addPlayButton(url);
                }
            });
    }

    function addPlayButton(url) {
        const playBtn = document.createElement('button');
        playBtn.textContent = '🔊 Play Response';
        playBtn.style.cssText = 'margin: 10px 0; padding: 8px 16px; background: #4CAF50; color: white; border: none; border-radius: 4px; cursor: pointer;';
        playBtn.onclick = () => {
            const audio = new Audio(url);
            audio.play();
            playBtn.remove();
        };
        chatArea.appendChild(playBtn);
        chatArea.scrollTop = chatArea.scrollHeight;
    }

    function addMessage(text, sender) {
        const msgDiv = document.createElement('div');
        msgDiv.classList.add('message', `${sender}-message`);

        const bubble = document.createElement('div');
        bubble.classList.add('bubble');

        // Simple markdown parsing for code blocks could go here, for now just text
        bubble.textContent = text;

        msgDiv.appendChild(bubble);
        chatArea.appendChild(msgDiv);

        // Scroll to bottom
        chatArea.scrollTop = chatArea.scrollHeight;
    }
});
