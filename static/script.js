document.addEventListener('DOMContentLoaded', () => {
    const encodeBtn = document.getElementById('encode-btn');
    const playBtn = document.getElementById('play-btn');
    const stopBtn = document.getElementById('stop-btn');
    const decodeBtn = document.getElementById('decode-btn');
    const outputEl = document.getElementById('output');
    const decodedTextEl = document.getElementById('decoded-text');
    const consistencyCheckEl = document.getElementById('consistency-check');

    let waveform = null;
    let audioContext = null;
    let audioSource = null;

    // Function to initialize AudioContext on user gesture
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

    encodeBtn.addEventListener('click', async () => {
        initAudioContext(); // Initialize on first user interaction
        const textInput = document.getElementById('text-input').value;
        const bps = parseInt(document.getElementById('bps').value, 10);
        const sampleRate = parseInt(document.getElementById('sample-rate').value, 10);
        const freqZero = parseInt(document.getElementById('freq-zero').value, 10);
        const freqOne = parseInt(document.getElementById('freq-one').value, 10);
        const snrDb = document.getElementById('snr-db').value;
        const impulseNoiseEnabled = document.getElementById('impulse-noise').checked;

        outputEl.textContent = 'Encoding...';
        playBtn.disabled = true;
        stopBtn.disabled = true;
        decodeBtn.disabled = true;
        decodedTextEl.textContent = '';
        consistencyCheckEl.textContent = '';

        try {
            const payload = {
                text: textInput,
                bps: bps,
                sample_rate: sampleRate,
                freq_zero: freqZero,
                freq_one: freqOne,
                impulse_noise_enabled: impulseNoiseEnabled,
            };
            if (snrDb) {
                payload.snr_db = parseFloat(snrDb);
            }

            const response = await fetch('/api/encode', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(payload),
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(`Encoding failed: ${JSON.stringify(errorData.detail)}`);
            }

            const data = await response.json();
            waveform = data.waveform;
            outputEl.textContent = `Encoding successful. Waveform has ${waveform.length} samples.`;
            playBtn.disabled = false;
            decodeBtn.disabled = false;

        } catch (error) {
            outputEl.textContent = `Error: ${error.message}`;
            console.error('Encoding error:', error);
        }
    });

    decodeBtn.addEventListener('click', async () => {
        if (!waveform) {
            alert('Please encode some text first.');
            return;
        }

        decodedTextEl.textContent = 'Decoding...';
        consistencyCheckEl.textContent = '';

        const bps = parseInt(document.getElementById('bps').value, 10);
        const sampleRate = parseInt(document.getElementById('sample-rate').value, 10);
        const freqZero = parseInt(document.getElementById('freq-zero').value, 10);
        const freqOne = parseInt(document.getElementById('freq-one').value, 10);

        try {
            const response = await fetch('/api/decode', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    waveform: waveform,
                    bps: bps,
                    sample_rate: sampleRate,
                    freq_zero: freqZero,
                    freq_one: freqOne,
                }),
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(`Decoding failed: ${JSON.stringify(errorData.detail)}`);
            }

            const data = await response.json();
            const decodedText = data.text;
            decodedTextEl.textContent = decodedText;

            // Consistency Check
            const originalText = document.getElementById('text-input').value;
            if (originalText === decodedText) {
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

        // Stop any previous sound
        if (audioSource) {
            audioSource.stop();
        }

        const audioBuffer = audioContext.createBuffer(1, waveform.length, audioContext.sampleRate);
        const bufferChannel = audioBuffer.getChannelData(0);
        
        // Copy our waveform data to the audio buffer
        for (let i = 0; i < waveform.length; i++) {
            bufferChannel[i] = waveform[i];
        }

        audioSource = audioContext.createBufferSource();
        audioSource.buffer = audioBuffer;
        audioSource.connect(audioContext.destination);
        audioSource.start(0);

        playBtn.disabled = true;
        stopBtn.disabled = false;

        audioSource.onended = () => {
            playBtn.disabled = false;
            stopBtn.disabled = true;
            audioSource = null;
        };
    });

    stopBtn.addEventListener('click', () => {
        if (audioSource) {
            audioSource.stop(0);
        }
    });
});
