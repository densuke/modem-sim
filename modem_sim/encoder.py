import numpy as np

def text_to_bitstream(text: str) -> list[int]:
    """テキストをUTF-8バイトにエンコードし、ビットのリストに変換します。"""
    bit_stream = []
    for byte in text.encode('utf-8'):
        # 各バイトを8ビットの2進数文字列に変換
        binary_str = bin(byte)[2:].zfill(8)
        for bit in binary_str:
            bit_stream.append(int(bit))
    return bit_stream

def bitstream_to_waveform(
    bits: list[int],
    bps: int,
    sample_rate: int,
    freq_zero: int,
    freq_one: int
) -> np.ndarray:
    """ビットストリームを音声波形に変換します。"""
    samples_per_bit = int(sample_rate / bps)
    total_samples = samples_per_bit * len(bits)
    
    t = np.linspace(0, len(bits) / bps, total_samples, endpoint=False)
    waveform = np.zeros(total_samples)
    
    for i, bit in enumerate(bits):
        start_sample = i * samples_per_bit
        end_sample = start_sample + samples_per_bit
        freq = freq_one if bit == 1 else freq_zero
        
        # 各ビットに対応する部分波形を生成
        t_bit = np.linspace(0, 1/bps, samples_per_bit, endpoint=False)
        wave_bit = np.sin(2 * np.pi * freq * t_bit)
        waveform[start_sample:end_sample] = wave_bit
        
    return waveform
