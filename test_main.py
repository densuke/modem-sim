from fastapi.testclient import TestClient
import pytest

# main.py が存在しないため、このインポートは失敗するはず
from main import app

@pytest.fixture
def client():
    return TestClient(app)

def test_read_main(client: TestClient):
    """ヘルスチェックエンドポイントのテスト"""
    response = client.get("/api")
    assert response.status_code == 200
    assert response.json() == {"message": "OK"}

def test_encode_endpoint(client: TestClient):
    """/api/encode エンドポイントのテスト"""
    request_data = {
        "text": "A",
        "bps": 1200,
        "sample_rate": 22050,
        "freq_zero": 1070,
        "freq_one": 1270
    }
    response = client.post("/api/encode", json=request_data)
    assert response.status_code == 200
    response_data = response.json()
    assert "waveform" in response_data
    assert isinstance(response_data["waveform"], list)
    # 'A' (8 bits) at 1200 bps should produce (8/1200)*22050 = 147 samples
    assert len(response_data["waveform"]) == 144

def test_encode_endpoint_invalid_input(client: TestClient):
    """/api/encode エンドポイントの不正な入力に対するテスト"""
    # bpsが0
    request_data = {
        "text": "A",
        "bps": 0,
        "sample_rate": 22050,
        "freq_zero": 1070,
        "freq_one": 1270
    }
    response = client.post("/api/encode", json=request_data)
    assert response.status_code == 422  # Unprocessable Entity

    assert response.status_code == 422

def test_decode_endpoint(client: TestClient):
    """/api/decode エンドポイントのテスト"""
    # 'A' をエンコードしてテスト用の波形を生成
    from modem_sim.encoder import text_to_bitstream, bitstream_to_waveform
    original_text = "A"
    params = {
        "bps": 1200,
        "sample_rate": 22050,
        "freq_zero": 1070,
        "freq_one": 1270
    }
    bits = text_to_bitstream(original_text)
    waveform = bitstream_to_waveform(bits, **params)

    request_data = {
        "waveform": waveform.tolist(),
        **params
    }

    response = client.post("/api/decode", json=request_data)
    assert response.status_code == 200
    response_data = response.json()
    assert response_data["text"] == original_text

def test_encode_with_noise(client: TestClient):
    """ノイズパラメータを指定してエンコードするテスト"""
    base_request = {
        "text": "A",
        "bps": 1200,
        "sample_rate": 22050,
        "freq_zero": 1070,
        "freq_one": 1270
    }
    
    # ノイズなし
    response_clean = client.post("/api/encode", json=base_request)
    clean_waveform = response_clean.json()['waveform']

    # ノイズあり
    noisy_request = {**base_request, "snr_db": 20, "impulse_noise_enabled": True}
    response_noisy = client.post("/api/encode", json=noisy_request)
    noisy_waveform = response_noisy.json()['waveform']

    assert response_noisy.status_code == 200
    assert clean_waveform != noisy_waveform




