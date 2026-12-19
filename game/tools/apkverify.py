#!/usr/bin/env python3
"""Verify zip integrity, 4-byte alignment and the APK Signature Scheme v2 block, reading the file the way Android does."""
import hashlib, struct, sys, zipfile
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

def chunked(sections):
    ds = []
    for s in sections:
        for i in range(0, len(s), 1 << 20):
            c = s[i:i + (1 << 20)]
            ds.append(hashlib.sha256(b"\xa5" + struct.pack("<I", len(c)) + c).digest())
    return hashlib.sha256(b"\x5a" + struct.pack("<I", len(ds)) + b"".join(ds)).digest()

def take(b, o):
    n = struct.unpack_from("<I", b, o)[0]
    return b[o + 4:o + 4 + n], o + 4 + n

p = sys.argv[1]
d = open(p, "rb").read()
z = zipfile.ZipFile(p)
bad = z.testzip()
print("zip testzip:", "OK" if bad is None else "BAD " + bad)
mis = 0
for info in z.infolist():
    if info.compress_type == 0:
        lh = info.header_offset
        nl, el = struct.unpack_from("<HH", d, lh + 26)
        start = lh + 30 + nl + el
        if start % (16384 if info.filename.endswith(".so") else 4):
            mis += 1
print("misaligned stored entries:", mis)
e = d.rfind(b"PK\x05\x06")
cd_off = struct.unpack_from("<I", d, e + 16)[0]
assert d[cd_off - 16:cd_off] == b"APK Sig Block 42", "no signing block"
size = struct.unpack_from("<Q", d, cd_off - 24)[0]
bstart = cd_off - size - 8
assert struct.unpack_from("<Q", d, bstart)[0] == size
o = bstart + 8
found = False
while o < cd_off - 24:
    ln, pid = struct.unpack_from("<QI", d, o)
    val = d[o + 12:o + 8 + ln]
    if pid == 0x7109871A:
        found = True
        signers, _ = take(val, 0)
        signer, _ = take(signers, 0)
        sd, q = take(signer, 0)
        sigs, q = take(signer, q)
        pk, q = take(signer, q)
        digs, r = take(sd, 0)
        dg, _ = take(digs, 0)
        algo = struct.unpack_from("<I", dg, 0)[0]
        digest, _ = take(dg, 4)
        certs, r = take(sd, r)
        cert_der, _ = take(certs, 0)
        sg, _ = take(sigs, 0)
        sig, _ = take(sg, 4)
        cert = x509.load_der_x509_certificate(cert_der)
        assert cert.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo) == pk
        cert.public_key().verify(sig, sd, padding.PKCS1v15(), hashes.SHA256())
        print("v2 signature over signed-data: OK (algo 0x%04x)" % algo)
        eocd = bytearray(d[e:])
        struct.pack_into("<I", eocd, 16, bstart)
        calc = chunked([d[:bstart], d[cd_off:e], bytes(eocd)])
        print("v2 content digest:", "OK" if calc == digest else "MISMATCH")
        print("signer:", cert.subject.rfc4514_string(), "sha256", hashlib.sha256(cert_der).hexdigest()[:24])
    o += 8 + ln
print("v2 block present:", found)
print("v1 META-INF:", [n for n in z.namelist() if n.startswith("META-INF/")][:4])
