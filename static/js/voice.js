// Voice functionality - Speech Recognition and Text-to-Speech
class VoiceService {
    constructor() {
        this.recognition = null;
        this.synthesis = window.speechSynthesis;
        this.isRecording = false;
        this.transcript = '';

        this.initializeSpeechRecognition();
    }

    initializeSpeechRecognition() {
        // Check for browser support
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

        if (!SpeechRecognition) {
            console.error('Speech recognition not supported');
            return;
        }

        this.recognition = new SpeechRecognition();
        this.recognition.continuous = true;
        this.recognition.interimResults = true;

        // Set language based on current app language
        this.updateLanguage();

        // Event handlers
        this.recognition.onresult = (event) => {
            let interimTranscript = '';
            let finalTranscript = '';

            for (let i = event.resultIndex; i < event.results.length; i++) {
                const transcript = event.results[i][0].transcript;
                if (event.results[i].isFinal) {
                    finalTranscript += transcript + ' ';
                } else {
                    interimTranscript += transcript;
                }
            }

            this.transcript = finalTranscript || interimTranscript;

            // Trigger custom event
            const voiceEvent = new CustomEvent('voiceTranscript', {
                detail: {
                    transcript: this.transcript,
                    isFinal: finalTranscript.length > 0
                }
            });
            document.dispatchEvent(voiceEvent);
        };

        this.recognition.onerror = (event) => {
            console.error('Speech recognition error:', event.error);
            this.stopRecording();

            if (event.error === 'not-allowed') {
                medclinic.showNotification('Microphone access denied', 'error');
            } else {
                medclinic.showNotification('Voice recognition error', 'error');
            }
        };

        this.recognition.onend = () => {
            if (this.isRecording) {
                // Restart if still supposed to be recording
                this.recognition.start();
            }
        };
    }

    updateLanguage() {
        if (!this.recognition) return;

        const langMap = {
            'en': 'en-US',
            'hi': 'hi-IN',
            'ta': 'ta-IN',
            'te': 'te-IN',
            'es': 'es-ES'
        };

        const currentLang = medclinic?.state?.currentLanguage || 'en';
        this.recognition.lang = langMap[currentLang] || 'en-US';
    }

    startRecording() {
        if (!this.recognition) {
            medclinic.showNotification('Speech recognition not supported', 'error');
            return;
        }

        try {
            this.transcript = '';
            this.isRecording = true;
            this.updateLanguage();
            this.recognition.start();

            // Trigger start event
            document.dispatchEvent(new CustomEvent('voiceRecordingStart'));
        } catch (error) {
            console.error('Error starting recording:', error);
            this.isRecording = false;
        }
    }

    stopRecording() {
        if (!this.recognition || !this.isRecording) return;

        try {
            this.isRecording = false;
            this.recognition.stop();

            // Trigger stop event
            document.dispatchEvent(new CustomEvent('voiceRecordingStop', {
                detail: { transcript: this.transcript }
            }));
        } catch (error) {
            console.error('Error stopping recording:', error);
        }
    }

    toggleRecording() {
        if (this.isRecording) {
            this.stopRecording();
        } else {
            this.startRecording();
        }
    }

    // Text-to-Speech
    speak(text, lang = null) {
        if (!this.synthesis) {
            console.error('Speech synthesis not supported');
            return;
        }

        // Cancel any ongoing speech
        this.synthesis.cancel();

        const utterance = new SpeechSynthesisUtterance(text);

        // Set language
        const langMap = {
            'en': 'en-US',
            'hi': 'hi-IN',
            'ta': 'ta-IN',
            'te': 'te-IN',
            'es': 'es-ES'
        };

        const currentLang = lang || medclinic?.state?.currentLanguage || 'en';
        utterance.lang = langMap[currentLang] || 'en-US';

        // Set voice properties
        utterance.rate = 0.9;
        utterance.pitch = 1;
        utterance.volume = 1;

        // Get available voices and select appropriate one
        const voices = this.synthesis.getVoices();
        const voice = voices.find(v => v.lang.startsWith(utterance.lang.split('-')[0]));
        if (voice) {
            utterance.voice = voice;
        }

        // Event handlers
        utterance.onstart = () => {
            document.dispatchEvent(new CustomEvent('voiceSpeakStart'));
        };

        utterance.onend = () => {
            document.dispatchEvent(new CustomEvent('voiceSpeakEnd'));
        };

        utterance.onerror = (event) => {
            console.error('Speech synthesis error:', event);
        };

        this.synthesis.speak(utterance);
    }

    stopSpeaking() {
        if (this.synthesis) {
            this.synthesis.cancel();
        }
    }

    getAvailableVoices() {
        if (!this.synthesis) return [];
        return this.synthesis.getVoices();
    }
}

// Initialize voice service
const voiceService = new VoiceService();

// Wait for voices to load
if (window.speechSynthesis) {
    window.speechSynthesis.onvoiceschanged = () => {
        voiceService.getAvailableVoices();
    };
}

// Export for use in other files
if (typeof window !== 'undefined') {
    window.voiceService = voiceService;
}

// Helper function to set up voice controls in UI
function setupVoiceControls(buttonId, outputId) {
    const button = document.getElementById(buttonId);
    const output = document.getElementById(outputId);

    if (!button || !output) return;

    button.addEventListener('click', () => {
        voiceService.toggleRecording();
    });

    // Update button state
    document.addEventListener('voiceRecordingStart', () => {
        button.classList.add('recording');
        button.innerHTML = '<span>⏹</span>';
        button.title = medclinic.t('voice_stop');
    });

    document.addEventListener('voiceRecordingStop', () => {
        button.classList.remove('recording');
        button.innerHTML = '<span>🎤</span>';
        button.title = medclinic.t('voice_start');
    });

    // Update output with transcript
    document.addEventListener('voiceTranscript', (event) => {
        if (output.tagName === 'INPUT' || output.tagName === 'TEXTAREA') {
            output.value = event.detail.transcript;
        } else {
            output.textContent = event.detail.transcript;
        }
    });
}

// Helper function to add text-to-speech to elements
function addTextToSpeech(elementId, textSource = null) {
    const element = document.getElementById(elementId);
    if (!element) return;

    const speakButton = document.createElement('button');
    speakButton.className = 'btn btn-sm btn-outline';
    speakButton.innerHTML = '🔊 Speak';
    speakButton.onclick = () => {
        const text = textSource ? textSource() : element.textContent;
        voiceService.speak(text);
    };

    element.appendChild(speakButton);
}
