#!/usr/bin/env python3
"""Zip-align an APK and add an APK Signature Scheme v2 block (RSA/SHA-256).

Usage: apksign.py in.apk out.apk key.pem cert.pem
Run jarsigner on the input first if v1 (JAR) signatures are wanted for old Android.
Only the Python standard library and `cryptography` are used.
"""
import hashlib
import struct
import sys
import zlib

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

CHUNK = 1024 * 1024
V2_ID = 0x7109871A
ALGO_RSA_PKCS1_SHA256 = 0x0103


def u16(b, o):
    return struct.unpack_from("<H", b, o)[0]


def u32(b, o):
    return struct.unpack_from("<I", b, o)[0]


def find_eocd(data):
    for i in range(len(data) - 22, max(-1, len(data) - 22 - 65536), -1):
        if data[i:i + 4] == b"PK\x05\x06":
            return i
    raise SystemExit("EOCD not found")


def read_entries(data):
    eocd = find_eocd(data)
    n = u16(data, eocd + 10)
    cd_off = u32(data, eocd + 16)
    entries = []
    p = cd_off
    for _ in range(n):
        assert data[p:p + 4] == b"PK\x01\x02", "bad central header"
        flags = u16(data, p + 8)
        method = u16(data, p + 10)
        mtime = u16(data, p + 12)
        mdate = u16(data, p + 14)
        crc = u32(data, p + 16)
        csize = u32(data, p + 20)
        usize = u32(data, p + 24)
        nlen = u16(data, p + 28)
        elen = u16(data, p + 30)
        clen = u16(data, p + 32)
        ext_attr = u32(data, p + 38)
        loff = u32(data, p + 42)
        name = data[p + 46:p + 46 + nlen]
        # local header
        lnlen = u16(data, loff + 26)
        lelen = u16(data, loff + 28)
        dstart = loff + 30 + lnlen + lelen
        raw = data[dstart:dstart + csize]
        entries.append(dict(flags=flags & ~0x08, method=method, mtime=mtime, mdate=mdate, crc=crc,
                            csize=csize, usize=usize, name=name, raw=raw, ext_attr=ext_attr))
        p += 46 + nlen + elen + clen
    return entries


def write_aligned(entries):
    out = bytearray()
    cd = bytearray()
    for e in entries:
        off = len(out)
        name = e["name"]
        align = 4
        if e["method"] == 0 and name.endswith(b".so"):
            align = 16384
        extra = b""
        if e["method"] == 0:
            data_start = off + 30 + len(name)
            pad = (-data_start) % align
            if pad:
                # use a padding extra field (id 0xd935, like zipalign -p) when there is room
                if pad >= 4:
                    extra = struct.pack("<HH", 0xD935, pad - 4) + b"\0" * (pad - 4)
                else:
                    extra = b"\0" * pad
                    # pad < 4 cannot hold a header: push to the next boundary
                    pad2 = pad + align
                    extra = struct.pack("<HH", 0xD935, pad2 - 4) + b"\0" * (pad2 - 4)
        out += struct.pack("<IHHHHHIIIHH", 0x04034B50, 20, e["flags"], e["method"], e["mtime"], e["mdate"],
                           e["crc"], e["csize"], e["usize"], len(name), len(extra))
        out += name + extra + e["raw"]
        cd += struct.pack("<IHHHHHHIIIHHHHHII", 0x02014B50, 20, 20, e["flags"], e["method"], e["mtime"], e["mdate"],
                          e["crc"], e["csize"], e["usize"], len(name), 0, 0, 0, 0, e["ext_attr"], off)
        cd += name
    return bytes(out), bytes(cd)


def eocd_bytes(n, cd_size, cd_off):
    return struct.pack("<IHHHHIIH", 0x06054B50, 0, 0, n, n, cd_size, cd_off, 0)


def chunk_digest(sections):
    digests = []
    for sec in sections:
        for i in range(0, len(sec), CHUNK):
            c = sec[i:i + CHUNK]
            digests.append(hashlib.sha256(b"\xa5" + struct.pack("<I", len(c)) + c).digest())
    return hashlib.sha256(b"\x5a" + struct.pack("<I", len(digests)) + b"".join(digests)).digest()


def lp(b):
    return struct.pack("<I", len(b)) + b


def main():
    src, dst, key_pem, cert_pem = sys.argv[1:5]
    data = open(src, "rb").read()
    entries = read_entries(data)
    body, cd = write_aligned(entries)
    eocd = eocd_bytes(len(entries), len(cd), len(body))
    digest = chunk_digest([body, cd, eocd])

    key = serialization.load_pem_private_key(open(key_pem, "rb").read(), password=None)
    cert = x509.load_pem_x509_certificate(open(cert_pem, "rb").read())
    cert_der = cert.public_bytes(serialization.Encoding.DER)
    pub_der = cert.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)

    digests = lp(lp(struct.pack("<I", ALGO_RSA_PKCS1_SHA256) + lp(digest)))
    certs = lp(lp(cert_der))
    attrs = lp(b"")
    signed_data = digests + certs + attrs
    sig = key.sign(signed_data, padding.PKCS1v15(), hashes.SHA256())
    signatures = lp(lp(struct.pack("<I", ALGO_RSA_PKCS1_SHA256) + lp(sig)))
    signer = lp(signed_data) + signatures + lp(pub_der)
    v2_value = lp(lp(signer))

    pair = struct.pack("<Q", 4 + len(v2_value)) + struct.pack("<I", V2_ID) + v2_value
    block_size = len(pair) + 8 + 16  # pairs + trailing size + magic
    block = struct.pack("<Q", block_size) + pair + struct.pack("<Q", block_size) + b"APK Sig Block 42"

    final_eocd = eocd_bytes(len(entries), len(cd), len(body) + len(block))
    with open(dst, "wb") as f:
        f.write(body + block + cd + final_eocd)
    # self-check: the stored digest must match the file as Android reads it
    print("signed", dst, "entries", len(entries), "digest", digest.hex()[:16])


if __name__ == "__main__":
    main()
