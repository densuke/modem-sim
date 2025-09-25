import numpy as np

def waveform_to_bitstream(
    waveform: np.ndarray,
    bps: int,
    sample_rate: int,
    freq_zero: int,
    freq_one: int
) -> list[int]:
    """音声波形をビットストリームに変換します。"""
    samples_per_bit = int(sample_rate / bps)
    bits = []
    
    t_bit = np.linspace(0, 1/bps, samples_per_bit, endpoint=False)
    ref_wave_zero = np.sin(2 * np.pi * freq_zero * t_bit)
    ref_wave_one = np.sin(2 * np.pi * freq_one * t_bit)

    num_bits = len(waveform) // samples_per_bit
    
    for i in range(num_bits):
        start = i * samples_per_bit
        end = start + samples_per_bit
        chunk = waveform[start:end]
        
        # 参照波形との相関を計算
        corr_zero = np.corrcoef(chunk, ref_wave_zero)[0, 1]
        corr_one = np.corrcoef(chunk, ref_wave_one)[0, 1]

        if corr_one > corr_zero:
            bits.append(1)
        else:
            bits.append(0)
            
    return bits

def bitstream_to_text(bits: list[int]) -> str:
    """ビットストリームをバイトに変換し、UTF-8テキストとしてデコードします。"""
    byte_list = []
    for i in range(0, len(bits), 8):
        byte_bits = bits[i:i+8]
        if len(byte_bits) == 8:
            byte_str = "".join(map(str, byte_bits))
            byte_val = int(byte_str, 2)
            byte_list.append(byte_val)
    try:
        return bytes(byte_list).decode('utf-8')
    except UnicodeDecodeError:
        return "(Decode Error: Invalid UTF-8 sequence)"
