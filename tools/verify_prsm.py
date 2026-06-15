#!/usr/bin/env python3
"""Verify a PRSM document's Ed25519 signature.

Usage:  python3 verify_prsm.py file.prsm
Exits 0 if VALID, 1 if UNSIGNED/INVALID. Requires `cryptography` (pip install cryptography).

Scheme (see SPEC.md → Signing): the signed message is the *canonical* document —
the whole HTML with the <script id="prsm-signature"> element removed. The block
carries raw Ed25519 publicKey (32 B) and signature (64 B), base64-encoded.
This proves INTEGRITY (file unchanged since signing) and that the holder of the
key signed it; the identity (author) is self-asserted — compare the key
fingerprint out-of-band to confirm who.
"""
import sys, re, json, base64, hashlib, pathlib

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.exceptions import InvalidSignature
except ImportError:
    sys.exit("This verifier needs `cryptography`:  pip install cryptography")

SIG_RE = re.compile(r'<script[^>]*id=["\']prsm-signature["\'][^>]*>.*?</script>', re.S | re.I)
BLOCK_RE = re.compile(r'id=["\']prsm-signature["\'][^>]*>(.*?)</script>', re.S | re.I)

def canonical(html: str) -> str:
    return SIG_RE.sub("", html)

def fingerprint(pub: bytes) -> str:
    hx = hashlib.sha256(pub).hexdigest()[:16].upper()
    return " ".join(hx[i:i+4] for i in range(0, 16, 4))

def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    raw = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
    m = BLOCK_RE.search(raw)
    if not m:
        print("UNSIGNED — no prsm-signature block."); sys.exit(1)
    obj = json.loads(m.group(1).replace("<\\/", "</"))
    pub_raw = base64.b64decode(obj["publicKey"])
    sig = base64.b64decode(obj["signature"])
    msg = canonical(raw).encode("utf-8")
    try:
        Ed25519PublicKey.from_public_bytes(pub_raw).verify(sig, msg)
    except InvalidSignature:
        print("INVALID — signature does not match (the document was modified after signing)."); sys.exit(1)
    print(f"VALID — signed by {obj.get('author','?')!r}  ·  key {fingerprint(pub_raw)}")
    print("Integrity OK: the file is unchanged since it was signed. Identity is self-asserted.")

if __name__ == "__main__":
    main()
