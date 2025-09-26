from pydantic import BaseModel, Field
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from modem_sim.encoder import text_to_bitstream, bitstream_to_waveform
from modem_sim.decoder import waveform_to_bitstream, bitstream_to_text
from modem_sim.noise import add_awgn, add_impulse_noise
import numpy as np

app = FastAPI()

class EncodeRequest(BaseModel):
    text: str = Field(..., min_length=1)
    bps: int = Field(..., gt=0)
    sample_rate: int = Field(..., gt=0)
    freq_zero: int = Field(..., gt=0)
    freq_one: int = Field(..., gt=0)
    snr_db: float | None = None
    impulse_noise_enabled: bool = False

class DecodeRequest(BaseModel):
    waveform: list[float]
    bps: int = Field(..., gt=0)
    sample_rate: int = Field(..., gt=0)
    freq_zero: int = Field(..., gt=0)
    freq_one: int = Field(..., gt=0)

@app.post("/api/encode")
def encode_text(request: EncodeRequest):
    bits = text_to_bitstream(request.text)
    waveform = bitstream_to_waveform(
        bits,
        request.bps,
        request.sample_rate,
        request.freq_zero,
        request.freq_one
    )
    
    # ノイズの付加
    if request.snr_db is not None:
        waveform = add_awgn(waveform, request.snr_db)
    if request.impulse_noise_enabled:
        waveform = add_impulse_noise(waveform)

    return {"waveform": waveform.tolist()} # NumPy配列をリストに変換

@app.post("/api/decode")
def decode_waveform(request: DecodeRequest):
    waveform_np = np.array(request.waveform, dtype=np.float64)
    bits = waveform_to_bitstream(
        waveform_np,
        request.bps,
        request.sample_rate,
        request.freq_zero,
        request.freq_one
    )
    text = bitstream_to_text(bits)
    return {"text": text}

@app.get("/api")
def read_root():
    return {"message": "OK"}

app.mount("/", StaticFiles(directory="static", html=True), name="static")

@app.get("/")
def read_root():
    return {"message": "OK"}