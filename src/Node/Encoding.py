# pypurs: raw
import base64


def byteLengthImpl(s, enc):
    e = enc.lower().replace("-", "")
    if e in ("utf8", "utf_8"):
        return len(s.encode("utf-8"))
    if e in ("ascii", "latin1", "binary"):
        return len(s)
    if e in ("utf16le", "ucs2"):
        return len(s.encode("utf-16-le", "surrogatepass"))
    if e == "hex":
        return len(s) // 2
    if e in ("base64", "base64url"):
        pad = "=" * ((4 - (len(s) % 4)) % 4)
        dec = base64.urlsafe_b64decode(s + pad) if e == "base64url" else base64.b64decode(s + pad)
        return len(dec)
    return len(s.encode("utf-8"))
