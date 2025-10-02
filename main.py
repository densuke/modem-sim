from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from starlette.staticfiles import StaticFiles
import os
import webbrowser
from contextlib import asynccontextmanager

from modem_sim.encoder import text_to_bitstream, bitstream_to_waveform
from modem_sim.decoder import waveform_to_bitstream, bitstream_to_text
from modem_sim.noise import add_awgn, add_impulse_noise
from modem_sim.error_correction import (
    hamming_encode,
    hamming_decode,
    v42_encode,
    v42_decode,
    v42_fec_encode,
    v42_fec_decode,
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # On startup
    if os.getenv("AUTO_OPEN_BROWSER", "true").lower() != "false":
        webbrowser.open("http://127.0.0.1:8000")
    yield
    # On shutdown (if needed)

app = FastAPI(lifespan=lifespan)

class EncodeRequest(BaseModel):
    text: str
    bps: int
    sample_rate: int
    freq_zero: float
    freq_one: float
    # make snr_db optional; None means "no AWGN"
    snr_db: Optional[float] = None
    # make impulse noise flag optional with default False
    impulse_noise_enabled: Optional[bool] = False
    error_correction: Optional[str] = None

class DecodeRequest(BaseModel):
    waveform: List[float]
    bps: int
    sample_rate: int
    freq_zero: float
    freq_one: float
    error_correction: Optional[str] = None

@app.post("/api/encode")
async def encode_data(request: EncodeRequest):
    # バリデーション
    if request.bps <= 0:
        raise HTTPException(status_code=400, detail="bps must be greater than 0")
    if request.sample_rate <= 0:
        raise HTTPException(status_code=400, detail="sample_rate must be greater than 0")
    
    # テキストをビットストリームに変換
    bitstream = text_to_bitstream(request.text)

    # エラー訂正符号化
    if request.error_correction == "hamming":
        bitstream = hamming_encode(bitstream)
    elif request.error_correction == "v42":
        # use FEC-wrapped v42 encode to improve noise tolerance
        bitstream = v42_fec_encode(bitstream)

    # ビットストリームを波形に変換
    waveform = bitstream_to_waveform(
        bitstream,
        request.bps,
        request.sample_rate,
        request.freq_zero,
        request.freq_one
    )

    # ノイズ付加
    # add AWGN only when an SNR value is provided; None means no AWGN
    if request.snr_db is not None:
        waveform = add_awgn(waveform, float(request.snr_db))
    if request.impulse_noise_enabled:
        waveform = add_impulse_noise(waveform)

    # convert numpy arrays to native Python types for JSON serialization
    try:
        waveform_out = waveform.tolist()
    except Exception:
        # fallback: attempt to cast to list
        waveform_out = list(waveform)

    return {"waveform": waveform_out}

@app.post("/api/decode")
async def decode_data(request: DecodeRequest):
    # バリデーション
    if request.bps <= 0:
        raise HTTPException(status_code=400, detail="bps must be greater than 0")
    if request.sample_rate <= 0:
        raise HTTPException(status_code=400, detail="sample_rate must be greater than 0")
    
    # 波形をビットストリームに変換
    bitstream = waveform_to_bitstream(
        request.waveform,
        request.bps,
        request.sample_rate,
        request.freq_zero,
        request.freq_one
    )

    # エラー訂正復号
    decoded_text = ""
    if request.error_correction == "hamming":
        decoded_bitstream = hamming_decode(bitstream)
        decoded_text = bitstream_to_text(decoded_bitstream)
    elif request.error_correction == "v42":
        # try FEC-wrapped decode first
        try:
            decoded_bitstream, error_detected = v42_fec_decode(bitstream)
        except Exception:
            # fallback to plain v42 decode if input wasn't FEC-wrapped
            decoded_bitstream, error_detected = v42_decode(bitstream)

        if error_detected:
            decoded_text = "(CRC Error: Corrupted data)"
        else:
            decoded_text = bitstream_to_text(decoded_bitstream)
    else:
        decoded_text = bitstream_to_text(bitstream)

    return {"text": decoded_text}

@app.get("/api")
def read_root():
    return {"message": "OK"}

app.mount("/", StaticFiles(directory="static", html=True), name="static")