# pypurs: raw
import base64
import struct

_STRUCT_FMT = {
    "UInt8": ("<B", 1),
    "Int8": ("<b", 1),
    "UInt16LE": ("<H", 2),
    "UInt16BE": (">H", 2),
    "Int16LE": ("<h", 2),
    "Int16BE": (">h", 2),
    "UInt32LE": ("<I", 4),
    "UInt32BE": (">I", 4),
    "Int32LE": ("<i", 4),
    "Int32BE": (">i", 4),
    "FloatLE": ("<f", 4),
    "FloatBE": (">f", 4),
    "DoubleLE": ("<d", 8),
    "DoubleBE": (">d", 8),
}


def _encode_str(s: str, enc: str) -> bytes:
    e = enc.lower().replace("-", "")
    if e in ("utf8", "utf_8"):
        return s.encode("utf-8")
    if e == "ascii":
        return bytes(ord(c) & 0x7F for c in s)
    if e in ("latin1", "binary"):
        return bytes(ord(c) & 0xFF for c in s)
    if e in ("utf16le", "ucs2"):
        return s.encode("utf-16-le", "surrogatepass")
    if e == "hex":
        clean = s[: len(s) - (len(s) % 2)]
        return bytes.fromhex(clean)
    if e == "base64":
        pad = "=" * ((4 - (len(s) % 4)) % 4)
        return base64.b64decode(s + pad)
    if e == "base64url":
        pad = "=" * ((4 - (len(s) % 4)) % 4)
        return base64.urlsafe_b64decode(s + pad)
    return s.encode("utf-8")


def _decode_bytes(b: bytes | bytearray, enc: str) -> str:
    raw = bytes(b)
    e = enc.lower().replace("-", "")
    if e in ("utf8", "utf_8"):
        return raw.decode("utf-8", "replace")
    if e == "ascii":
        return "".join(chr(x & 0x7F) for x in raw)
    if e in ("latin1", "binary"):
        return raw.decode("latin1")
    if e in ("utf16le", "ucs2"):
        trimmed = raw[: len(raw) - (len(raw) % 2)]
        return trimmed.decode("utf-16-le", "replace")
    if e == "hex":
        return raw.hex()
    if e == "base64":
        return base64.b64encode(raw).decode("ascii")
    if e == "base64url":
        return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")
    return raw.decode("utf-8", "replace")


def showImpl(buf):
    shown = " ".join(f"{b:02x}" for b in buf[:50])
    extra = f" ... {len(buf) - 50} more bytes" if len(buf) > 50 else ""
    return f"<Buffer {shown}{extra}>" if shown else "<Buffer >"


def eqImpl(a, b):
    return bytes(a) == bytes(b)


def compareImpl(a, b):
    ba, bb = bytes(a), bytes(b)
    if ba < bb:
        return -1
    if ba > bb:
        return 1
    return 0


def comparePartsImpl(src, target, targetStart, targetEnd, sourceStart, sourceEnd):
    ba = bytes(src[sourceStart:sourceEnd])
    bb = bytes(target[targetStart:targetEnd])
    if ba < bb:
        return -1
    if ba > bb:
        return 1
    return 0


def alloc(n):
    return memoryview(bytearray(max(0, n)))


def fromArray(octets):
    return memoryview(bytearray(x & 0xFF for x in octets))


def size(buf):
    return len(buf)


def toArray(buf):
    return list(buf)


def toArrayBuffer(buf):
    return memoryview(bytearray(buf))


def fromArrayBuffer(ab):
    return memoryview(bytearray(ab))


def fromStringImpl(s, enc):
    return memoryview(bytearray(_encode_str(s, enc)))


def readImpl(ty, offset, buf):
    fmt, width = _STRUCT_FMT[ty]
    return struct.unpack_from(fmt, buf, offset)[0]


def readStringImpl(enc, start, end, buf):
    return _decode_bytes(buf[start:end], enc)


def getAtOffsetImpl(offset, buf):
    if 0 <= offset < len(buf):
        return buf[offset]
    return None


def toStringImpl(enc, buf):
    return _decode_bytes(buf, enc)


def toStringSubImpl(enc, start, end, buf):
    return _decode_bytes(buf[start:end], enc)


def sliceImpl(start, end, buf):
    return memoryview(buf)[start:end]


def concat(bufs):
    out = bytearray()
    for b in bufs:
        out.extend(b)
    return memoryview(out)


def concatToLength(bufs, total_length):
    out = bytearray()
    for b in bufs:
        if len(out) >= total_length:
            break
        need = total_length - len(out)
        out.extend(b[:need])
    if len(out) < total_length:
        out.extend(bytes(total_length - len(out)))
    return memoryview(out)
