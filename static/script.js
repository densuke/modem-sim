document.addEventListener('DOMContentLoaded', () => {
    // --- Element Selectors ---
    const textInput = document.getElementById('text-input');
    const encodeBtn = document.getElementById('encode-btn');
    const playBtn = document.getElementById('play-btn');
    const stopBtn = document.getElementById('stop-btn');
    const decodeBtn = document.getElementById('decode-btn');
    const outputEl = document.getElementById('output');
    const decodedTextEl = document.getElementById('decoded-text');
    const consistencyCheckEl = document.getElementById('consistency-check');
    const toggleFreqBtn = document.getElementById('toggle-freq-btn');
    const freqSettings = document.getElementById('freq-settings');

    const paramInputs = [
        document.getElementById('text-input'),
        document.getElementById('bps'),
        document.getElementById('sample-rate'),
        document.getElementById('freq-zero'),
        document.getElementById('freq-one'),
        document.getElementById('snr-db'),
        document.getElementById('impulse-noise'),
        document.getElementById('error-correction'),
    ];

    // --- App State ---
    let waveform = null;
    let audioContext = null;
    let audioSource = null;

    // --- UI State Functions ---
    function updateButtonStates({ decode, play }) {
        decodeBtn.disabled = !decode;
        playBtn.disabled = !play;
        if (!play) {
            stopBtn.disabled = true;
        }
    }

    function handleParameterChange() {
        updateButtonStates({ decode: false, play: false });
    }

    function toggleFrequencySettings() {
        freqSettings.classList.toggle('hidden');
    }

    // --- Audio Functions ---
    function initAudioContext() {
        if (!audioContext) {
            try {
                audioContext = new (window.AudioContext || window.webkitAudioContext)();
            } catch (e) {
                alert('Web Audio API is not supported in this browser');
                console.error(e);
            }
        }
    }

    // --- Event Listeners ---
    paramInputs.forEach(input => {
        input.addEventListener('input', handleParameterChange);
    });

    toggleFreqBtn.addEventListener('click', toggleFrequencySettings);

    encodeBtn.addEventListener('click', async () => {
        initAudioContext();
        const payload = {
            text: textInput.value,
            bps: parseInt(document.getElementById('bps').value, 10),
            sample_rate: parseInt(document.getElementById('sample-rate').value, 10),
            freq_zero: parseInt(document.getElementById('freq-zero').value, 10),
            freq_one: parseInt(document.getElementById('freq-one').value, 10),
            impulse_noise_enabled: document.getElementById('impulse-noise').checked,
            error_correction: document.getElementById('error-correction').value,
        };
        const snrDb = document.getElementById('snr-db').value;
        if (snrDb) {
            payload.snr_db = parseFloat(snrDb);
        }

        outputEl.textContent = 'Encoding...';
        updateButtonStates({ decode: false, play: false });
        decodedTextEl.textContent = '';
        consistencyCheckEl.textContent = '';

        try {
            const response = await fetch('/api/encode', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload),
            });
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(`Encoding failed: ${JSON.stringify(errorData.detail)}`);
            }
            const data = await response.json();
            waveform = data.waveform;
            outputEl.textContent = `Encoding successful. Waveform has ${waveform.length} samples.`;
            updateButtonStates({ decode: true, play: true });
        } catch (error) {
            outputEl.textContent = `Error: ${error.message}`;
            console.error('Encoding error:', error);
        }
    });

    decodeBtn.addEventListener('click', async () => {
        if (!waveform) return;
        decodedTextEl.textContent = 'Decoding...';
        consistencyCheckEl.textContent = '';
        const decodePayload = {
            waveform: waveform,
            bps: parseInt(document.getElementById('bps').value, 10),
            sample_rate: parseInt(document.getElementById('sample-rate').value, 10),
            freq_zero: parseInt(document.getElementById('freq-zero').value, 10),
            freq_one: parseInt(document.getElementById('freq-one').value, 10),
            error_correction: document.getElementById('error-correction').value,
        };
        try {
            const response = await fetch('/api/decode', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(decodePayload),
            });
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(`Decoding failed: ${JSON.stringify(errorData.detail)}`);
            }
            const data = await response.json();
            decodedTextEl.textContent = data.text;
            const originalText = textInput.value;
            if (originalText === data.text) {
                consistencyCheckEl.textContent = 'OK: Decoded text matches original text.';
                consistencyCheckEl.style.color = 'green';
            } else {
                consistencyCheckEl.textContent = 'NG: Decoded text does not match original text.';
                consistencyCheckEl.style.color = 'red';
            }
        } catch (error) {
            decodedTextEl.textContent = `Error: ${error.message}`;
            console.error('Decoding error:', error);
        }
    });

    playBtn.addEventListener('click', () => {
        if (!waveform || !audioContext) return;
        if (audioSource) audioSource.stop();

        const audioBuffer = audioContext.createBuffer(1, waveform.length, audioContext.sampleRate);
        audioBuffer.getChannelData(0).set(waveform);

        audioSource = audioContext.createBufferSource();
        audioSource.buffer = audioBuffer;
        audioSource.connect(audioContext.destination);
        audioSource.start(0);

        playBtn.disabled = true;
        stopBtn.disabled = false;

        audioSource.onended = () => {
            // Only re-enable play if decode is also enabled (i.e., no param change occurred)
            if (!decodeBtn.disabled) {
                playBtn.disabled = false;
            }
            stopBtn.disabled = true;
            audioSource = null;
        };
    });

    stopBtn.addEventListener('click', () => {
        if (audioSource) {
            audioSource.stop(0);
        }
    });

    // --- Initial State Setup ---
    handleParameterChange(); // Set initial button states
});