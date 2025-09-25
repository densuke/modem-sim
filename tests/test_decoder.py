import numpy as np
import pytest
from modem_sim.encoder import bitstream_to_waveform, text_to_bitstream
from modem_sim.decoder import waveform_to_bitstream, bitstream_to_text

@pytest.fixture
def sample_params():
    return {
        "bps": 1200,
        "sample_rate": 22050,
        "freq_zero": 1070,
        "freq_one": 1270
    }

def test_waveform_to_bitstream(sample_params):
    """既知の波形が正しくビットストリームにデコードされるかテスト"""
    original_bits = [0, 1, 0, 0, 0, 0, 0, 1] # 'A'
    waveform = bitstream_to_waveform(original_bits, **sample_params)
    
    decoded_bits = waveform_to_bitstream(waveform, **sample_params)
    
    assert decoded_bits == original_bits

def test_bitstream_to_text():
    """ビットストリームが正しくテキストに変換されるかテスト"""
    bits = [0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 1, 0, 1, 0, 0, 1] # "Hi"
    assert bitstream_to_text(bits) == "Hi"

def test_full_cycle_utf8(sample_params):
    """UTF-8文字がエンコード・デコードを経て復元されるかテスト"""
    original_text = "こんにちは"
    
    # Encode
    bits = text_to_bitstream(original_text)
    waveform = bitstream_to_waveform(bits, **sample_params)
    
    # Decode
    decoded_bits = waveform_to_bitstream(waveform, **sample_params)
    decoded_text = bitstream_to_text(decoded_bits)
    
    assert decoded_text == original_text
