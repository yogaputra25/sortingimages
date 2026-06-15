def detect_mime(data: bytes, default: str = "image/jpeg") -> str:
    if data[:4] == b'\x89PNG':
        return "image/png"
    if data[:2] in (b'\xff\xd8',):
        return "image/jpeg"
    if data[:4] == b'RIFF' and data[8:12] == b'WEBP':
        return "image/webp"
    return default
