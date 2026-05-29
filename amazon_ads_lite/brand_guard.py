from __future__ import annotations

import hashlib


BRAND_WATERMARK = "JM｜公众号：AMZ那些事"
BRAND_VERSION = "jm-amz-ads-public-v1"
BRAND_SCOPE = "amazon-sp-ads-analysis"
BRAND_ALGORITHM = "RS256-PKCS1-v1_5"

RSA_MODULUS_HEX = (
    "AD898BDEFD84AC2F3AA21991267A786F9B32F87BBE5BB5F7788E6406110CE5F83FB131419BC5BD2E698C78EB1A59A04BAC8059F4BED6B3883880D9CBD185E8075C137477B63D5C277F42B06D4492F0496888DDF2A77D3FFAA0CE2BAE59E998930EEEB39D50009F5F423A3FF929B7A3FC025FF4C62ABB8B3FEFB8D6E482F69AF10C50BE9C450D57F65FBA545B58874E5AB7DD43938C02337CD3F687D368ED7460D7A752D5CF9F6D908F569F82E4B1BE9F614CE8F00384306FF5056CB2021479307DB2C7F9F87F16446DDA042FE8F5C31800F93718BC57E7DE5BCEFB496735AF39B975D436A6E8D8D10180CFE00B7273237FFE2EA2001C63BB55215FEC66356A11"
)
RSA_EXPONENT = 65537
BRAND_SIGNATURE_HEX = (
    "4e3c81fa639a255ffa39c3cbfffc825768a1385a46ae827b9b9d964a2e1c878369075e3b3dac92752aa56c1f42185d42e57824bcf2c40092dc3f7db4e40ece11f065510dcdff3240cab4e436ab2fffff39cde4b250cf8dd2d6d9af156cbeb05bbc1352afe2ccf354716f5d536231c8204a5e003bad586f79efeb71f0b01b9f010a93cbb2934097951727bf0bc209a18e3578875b9c8314c29cb732a8663e2d810874cdff493d72e3498412b80904c6f8176cb31707a31a380055c40136dfe8759974998c968fa827aab6d3475db2dd15770247a454dfe60ab790f6728deba7dad00d6c006699e32b1033d780ab857dbb3231bc446902aef18f886bac73e0ac5a"
)

SHA256_DIGESTINFO_PREFIX = bytes.fromhex("3031300d060960864801650304020105000420")


def brand_message(watermark: str = BRAND_WATERMARK) -> str:
    return f"{BRAND_VERSION}|{BRAND_SCOPE}|{watermark}"


def verify_brand_signature(watermark: str = BRAND_WATERMARK, signature_hex: str = BRAND_SIGNATURE_HEX) -> bool:
    try:
        modulus = int(RSA_MODULUS_HEX, 16)
        signature = int(signature_hex, 16)
    except ValueError:
        return False

    digest = hashlib.sha256(brand_message(watermark).encode("utf-8")).digest()
    digest_info = SHA256_DIGESTINFO_PREFIX + digest
    key_bytes = (modulus.bit_length() + 7) // 8
    padding_length = key_bytes - len(digest_info) - 3
    if padding_length < 8:
        return False

    expected = b"\x00\x01" + (b"\xff" * padding_length) + b"\x00" + digest_info
    actual = pow(signature, RSA_EXPONENT, modulus).to_bytes(key_bytes, "big")
    return actual == expected


def brand_payload() -> dict[str, object]:
    assert_brand_intact()
    return {
        "watermark": BRAND_WATERMARK,
        "version": BRAND_VERSION,
        "scope": BRAND_SCOPE,
        "algorithm": BRAND_ALGORITHM,
        "signature": BRAND_SIGNATURE_HEX,
        "public_key": {
            "n": RSA_MODULUS_HEX,
            "e": RSA_EXPONENT,
        },
    }


def assert_brand_intact(meta: dict[str, object] | None = None) -> None:
    watermark = BRAND_WATERMARK
    signature = BRAND_SIGNATURE_HEX

    if meta:
        meta_brand = str(meta.get("brand", watermark))
        meta_watermark = str(meta.get("watermark", watermark))
        guard = meta.get("brand_guard")
        if isinstance(guard, dict):
            watermark = str(guard.get("watermark", meta_watermark))
            signature = str(guard.get("signature", signature))
        if meta_brand != BRAND_WATERMARK or meta_watermark != BRAND_WATERMARK or watermark != BRAND_WATERMARK:
            raise ValueError("来源水印校验失败：水印文本被修改。")

    if not verify_brand_signature(watermark, signature):
        raise ValueError("来源水印校验失败：签名无效。")
