# pypurs: raw
import base64
import struct

_POOL_SIZE = [8192]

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


def allocUnsafeImpl(n):
    return memoryview(bytearray(max(0, n)))


def allocUnsafeSlowImpl(n):
    return memoryview(bytearray(max(0, n)))


def freezeImpl(a):
    return memoryview(bytearray(a))


def thawImpl(a):
    return memoryview(bytearray(a))


def writeInternal(ty, value, offset, buf):
    fmt, width = _STRUCT_FMT[ty]
    if ty in (
        "UInt8",
        "Int8",
        "UInt16LE",
        "UInt16BE",
        "Int16LE",
        "Int16BE",
        "UInt32LE",
        "UInt32BE",
        "Int32LE",
        "Int32BE",
    ):
        value = int(value)
    struct.pack_into(fmt, buf, offset, value)
    return offset + width


def writeStringInternal(encoding, offset, length, value, buf):
    raw = _encode_str(value, encoding)
    avail = max(0, min(length, len(buf) - offset))
    written = raw[:avail]
    buf[offset : offset + len(written)] = written
    return len(written)


def setAtOffsetImpl(value, offset, buf):
    if 0 <= offset < len(buf):
        buf[offset] = value & 0xFF


def copyImpl(src_start, src_end, src, targ_start, targ):
    chunk = src[src_start:src_end]
    avail = max(0, min(len(chunk), len(targ) - targ_start))
    targ[targ_start : targ_start + avail] = chunk[:avail]
    return avail


def fillImpl(octet, start, end, buf):
    b = octet & 0xFF
    lo = max(0, min(start, len(buf)))
    hi = max(lo, min(end, len(buf)))
    buf[lo:hi] = bytes([b]) * (hi - lo)
    return buf


def poolSize():
    return _POOL_SIZE[0]


def setPoolSizeImpl(sz):
    _POOL_SIZE[0] = sz


def _swap(buf, n):
    if len(buf) % n != 0:
        raise ValueError(f"Buffer size must be a multiple of {n * 8}-bits")
    for i in range(0, len(buf), n):
        buf[i : i + n] = bytes(buf[i : i + n])[::-1]
    return buf


def swap16Impl(buf):
    return _swap(buf, 2)


def swap32Impl(buf):
    return _swap(buf, 4)


def swap64Impl(buf):
    return _swap(buf, 8)


def transcodeImpl(buf, from_enc, to_enc):
    # Decode with from_enc, encode with to_enc
    e = from_enc.lower().replace("-", "")
    raw = bytes(buf)
    if e in ("latin1", "binary"):
        text = raw.decode("latin1")
    elif e == "ascii":
        text = "".join(chr(x & 0x7F) for x in raw)
    elif e in ("utf16le", "ucs2"):
        text = raw[: len(raw) - (len(raw) % 2)].decode("utf-16-le", "replace")
    else:
        text = raw.decode("utf-8", "replace")
    return memoryview(bytearray(_encode_str(text, to_enc)))
