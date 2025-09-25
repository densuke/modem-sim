import numpy as np
import pytest
from modem_sim.encoder import text_to_bitstream, bitstream_to_waveform

def test_text_to_bitstream():
    """'A'という文字が正しいビットストリームに変換されるかテスト"""
    # ASCII 'A' = 65 = 01000001
    expected = [0, 1, 0, 0, 0, 0, 0, 1]
    assert text_to_bitstream("A") == expected

def test_text_to_bitstream_long():
    """'Hi'という文字が正しいビットストリームに変換されるかテスト"""
    # ASCII 'H' = 72 = 01001000
    # ASCII 'i' = 105 = 01101001
    expected = [0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 1, 0, 1, 0, 0, 1]
    assert text_to_bitstream("Hi") == expected

def test_text_to_bitstream_utf8():
    """UTF-8文字'あ'が正しくビットストリームに変換されるかテスト"""
    # 'あ' -> UTF-8 bytes: 0xE3 0x81 0x82
    # 11100011 10000001 10000010
    expected = [
        1, 1, 1, 0, 0, 0, 1, 1, # E3
        1, 0, 0, 0, 0, 0, 0, 1, # 81
        1, 0, 0, 0, 0, 0, 1, 0  # 82
    ]
    assert text_to_bitstream("あ") == expected

def test_bitstream_to_waveform():
    """ビットストリームが正しい長さの波形データを生成するかテスト"""
    bits = [0, 1, 0, 1]
    bps = 10
    sample_rate = 1000
    waveform = bitstream_to_waveform(bits, bps, sample_rate, 100, 200)
    
    # 期待されるサンプル数 = (ビット数 / BPS) * サンプルレート
    expected_samples = (len(bits) / bps) * sample_rate
    assert len(waveform) == expected_samples
    assert isinstance(waveform, np.ndarray)
