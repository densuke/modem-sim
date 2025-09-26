import numpy as np

def add_awgn(waveform: np.ndarray, snr_db: float) -> np.ndarray:
    """指定されたSN比に基づいて、波形にAWGNを加算します。"""
    # 信号のパワーを計算
    signal_power = np.mean(waveform ** 2)
    
    # SN比（dB）を線形スケールに変換
    snr_linear = 10 ** (snr_db / 10)
    
    # 必要なノイズのパワーを計算
    noise_power = signal_power / snr_linear
    
    # 指定されたパワーを持つガウスノイズを生成
    noise = np.random.normal(0, np.sqrt(noise_power), len(waveform))
    
    return waveform + noise

def add_impulse_noise(waveform: np.ndarray, probability: float = 0.01, amplitude: float = 5.0) -> np.ndarray:
    """波形にインパルスノイズを重畳させます。"""
    noise = np.zeros_like(waveform)
    
    # ランダムな位置にスパイクを生成
    for i in range(len(noise)):
        if np.random.rand() < probability:
            noise[i] = (np.random.rand() - 0.5) * 2 * amplitude # -amp to +amp
            
    return waveform + noise
