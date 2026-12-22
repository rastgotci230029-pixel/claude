"""Decoder for the CC0 MakeHuman-derived character packs (npm: ara3d-data)."""
import gzip, json, struct, numpy as np
T={'Float32Array':np.float32,'Uint32Array':np.uint32,'Uint16Array':np.uint16,'Int16Array':np.int16,'Uint8Array':np.uint8}
def load(p):
    b=open(p,'rb').read()
    if b[:2]==b'\x1f\x8b': b=gzip.decompress(b)
    n=struct.unpack('<I',b[4:8])[0]; h=json.loads(b[8:8+n]); a=b[8+n:]
    return h['meta'],{e['name']:np.frombuffer(a,T[e['type']],e['length'],e['offset']) for e in h['arrays']}
