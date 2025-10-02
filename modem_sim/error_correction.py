def hamming_encode(bits: list[int]) -> list[int]:
    """ハミング符号(7,4)でビットストリームを符号化します。"""
    encoded_bits = []
    for i in range(0, len(bits), 4):
        data_chunk = bits[i : i + 4]
        if len(data_chunk) < 4:
            data_chunk.extend([0] * (4 - len(data_chunk)))

        d3, d2, d1, d0 = data_chunk

        p0 = d3 ^ d2 ^ d0
        p1 = d3 ^ d1 ^ d0
        p2 = d2 ^ d1 ^ d0

        # 符号語: p0 p1 d3 p2 d2 d1 d0
        codeword = [p0, p1, d3, p2, d2, d1, d0]
        encoded_bits.extend(codeword)

    return encoded_bits


def hamming_decode(encoded_bits: list[int]) -> list[int]:
    """ハミング符号(7,4)で符号化されたビットストリームを復号・訂正します。"""
    decoded_data_bits = []

    # シンドローム値 (1..7) はエラー位置の1-indexed表現なので
    # 0ベースのインデックスに変換するには (syndrome_val - 1) を使う。
    # 以前のハードコードされたマッピングは誤っていたため削除。

    for i in range(0, len(encoded_bits), 7):
        codeword = encoded_bits[i : i + 7]
        if len(codeword) < 7:
            # パディングされた部分を考慮して処理を終了
            break

        # シンドローム計算
        # 符号語: c0 c1 c2 c3 c4 c5 c6
        # c0=p0, c1=p1, c2=d3, c3=p2, c4=d2, c5=d1, c6=d0
        r0, r1, r2, r3, r4, r5, r6 = codeword

        s0 = r0 ^ r2 ^ r4 ^ r6  # p0のチェック
        s1 = r1 ^ r2 ^ r5 ^ r6  # p1のチェック
        s2 = r3 ^ r4 ^ r5 ^ r6  # p2のチェック

        syndrome = [s2, s1, s0]  # s2 s1 s0 の順でバイナリ値として解釈
        syndrome_val = int("".join(map(str, syndrome)), 2)

        if syndrome_val != 0:
            # シンドローム値を0ベースのインデックスに変換して反転
            # syndrome_val は 1..7 のはずなので -1 で安全にインデックス化する
            error_pos_0_indexed = syndrome_val - 1
            if 0 <= error_pos_0_indexed < len(codeword):
                codeword[error_pos_0_indexed] = (
                    1 - codeword[error_pos_0_indexed]
                )  # ビット反転

        # データビットを取り出す
        # 符号語: p0 p1 d3 p2 d2 d1 d0
        # データ: d3 d2 d1 d0
        decoded_data_bits.extend([codeword[2], codeword[4], codeword[5], codeword[6]])

    return decoded_data_bits


def _bits_to_bytes(bits: list[int]) -> tuple[bytes, int]:
    """ビット列(MSB-first per byte)をバイト列に変換し、元のビット長を返す。
    返り値: (bytes, original_bit_length)
    最後のバイトは必要なら0でパディングされる。
    """
    orig_len = len(bits)
    pad = (-orig_len) % 8
    bits_padded = bits + [0] * pad
    out = bytearray()
    for i in range(0, len(bits_padded), 8):
        byte = 0
        for b in bits_padded[i : i + 8]:
            byte = (byte << 1) | (b & 1)
        out.append(byte)
    return bytes(out), orig_len


def _bytes_to_bits(data: bytes) -> list[int]:
    """バイト列をビット列に変換 (MSB-first per byte)。"""
    bits: list[int] = []
    for byte in data:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    return bits


def _crc16_ccitt(data: bytes, init: int = 0xFFFF) -> int:
    """CRC-16-CCITT (poly=0x1021, init=0xFFFF, no reflect, xorout=0x0000)."""
    crc = init & 0xFFFF
    for b in data:
        crc ^= (b << 8) & 0xFFFF
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) & 0xFFFF) ^ 0x1021
            else:
                crc = (crc << 1) & 0xFFFF
    return crc & 0xFFFF


def v42_encode(data_bits: list[int]) -> list[int]:
    """V.42 用のエンコード: 入力ビット列に CRC-16-CCITT を付加して返す。

    - data_bits: MSB-first per byte のビット列
    - 返り値: 元の（必要なら0でパディングされた）ビット列の末尾に 16 ビットの CRC を付加したビット列
    """
    data_bytes, orig_len = _bits_to_bytes(data_bits)
    crc = _crc16_ccitt(data_bytes)
    crc_high = (crc >> 8) & 0xFF
    crc_low = crc & 0xFF
    crc_bytes = bytes([crc_high, crc_low])
    crc_bits = _bytes_to_bits(crc_bytes)

    # data_bits をバイト境界までパディングしたものに CRC ビットを追加して返す
    pad = (-orig_len) % 8
    padded_data_bits = data_bits + [0] * pad
    return padded_data_bits + crc_bits


def v42_decode(encoded_bits: list[int]) -> tuple[list[int], bool]:
    """V.42 用のデコード: 受信ビット列から CRC を検証し、(data_bits_without_crc, error_detected) を返す。

    - error_detected: CRC 検証が失敗した場合 True を返す（訂正は行わない）
    """
    if len(encoded_bits) < 16:
        raise ValueError("encoded_bits must be at least 16 bits long (CRC)")

    data_bits = encoded_bits[:-16]
    crc_bits = encoded_bits[-16:]

    data_bytes, orig_len = _bits_to_bytes(data_bits)
    computed_crc = _crc16_ccitt(data_bytes)
    # 受信 CRC を整数化 (MSB-first)
    recv_crc = 0
    for b in crc_bits:
        recv_crc = (recv_crc << 1) | (b & 1)

    error_detected = computed_crc != recv_crc

    # _bits_to_bytes で得られた orig_len を使って、data_bits を元の長さにトリミング
    return data_bits[:orig_len], error_detected


def v42_fec_encode(data_bits: list[int]) -> list[int]:
    """V.42 with simple FEC: append CRC-16 then protect entire payload with Hamming(7,4).

    This is a lightweight enhancement: it applies Hamming(7,4) to the (padded) data bits plus
    the 16-bit CRC. The receiver will first Hamming-decode, then check CRC and return the
    original data bits (trimmed to original length) and let the CRC indicate any remaining errors.
    """
    # create CRC bits as before
    data_bytes, orig_len = _bits_to_bytes(data_bits)
    crc = _crc16_ccitt(data_bytes)
    crc_high = (crc >> 8) & 0xFF
    crc_low = crc & 0xFF
    crc_bytes = bytes([crc_high, crc_low])
    crc_bits = _bytes_to_bits(crc_bytes)

    pad = (-orig_len) % 8
    padded_data_bits = data_bits + [0] * pad
    full = padded_data_bits + crc_bits

    # protect with Hamming(7,4)
    fec_bits = hamming_encode(full)
    return fec_bits


def v42_fec_decode(encoded_bits: list[int]) -> tuple[list[int], bool]:
    """Decode payload produced by `v42_fec_encode`.

    Returns (original_data_bits_trimmed, error_detected)
    """
    # first correct with Hamming
    try:
        h_decoded = hamming_decode(encoded_bits)
    except Exception:
        raise ValueError("Invalid Hamming-coded input length")

    if len(h_decoded) < 16:
        raise ValueError("decoded payload too short to contain CRC")

    data_bits = h_decoded[:-16]
    crc_bits = h_decoded[-16:]

    data_bytes, orig_len = _bits_to_bytes(data_bits)
    computed_crc = _crc16_ccitt(data_bytes)

    recv_crc = 0
    for b in crc_bits:
        recv_crc = (recv_crc << 1) | (b & 1)

    error_detected = computed_crc != recv_crc

    return data_bits[:orig_len], error_detected
