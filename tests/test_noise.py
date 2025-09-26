import numpy as np
import pytest
from modem_sim.noise import add_awgn, add_impulse_noise

@pytest.fixture
def clean_signal():
    """テスト用のクリーンな信号を生成"""
    sample_rate = 22050
    duration = 0.1
    frequency = 1000
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
    return np.sin(2 * np.pi * frequency * t)

def test_add_awgn(clean_signal):
    """AWGNが付加されると信号のパワーが増加することをテスト"""
    signal_power = np.mean(clean_signal ** 2)
    snr_db = 20
    
    noisy_signal = add_awgn(clean_signal, snr_db)
    
    noisy_power = np.mean(noisy_signal ** 2)
    
    assert noisy_power > signal_power
    # ノイズが付加されているので、元の信号とは異なるはず
    assert not np.array_equal(noisy_signal, clean_signal)

def test_add_impulse_noise(clean_signal):
    """インパルスノイズが付加されると信号の最大振幅が増加することをテスト"""
    original_max = np.max(np.abs(clean_signal))
    
    noisy_signal = add_impulse_noise(clean_signal, probability=0.1, amplitude=5.0)
    
    new_max = np.max(np.abs(noisy_signal))
    
    assert new_max > original_max
