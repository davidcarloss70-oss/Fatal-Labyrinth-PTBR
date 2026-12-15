from pathlib import Path
import json, struct, hashlib
import credito
from rom import checksum, ips

root=Path(__file__).resolve().parents[1]
source=root/'ROM/Fatal Labyrinth (USA, Europe).md'
target=root/'ROM/Fatal-Labyrinth-PTBR.bin'
patch=root/'Patches/Fatal-Labyrinth-PTBR.ips'
catalog=root/'Textos/pt-BR.json'

def build(d, texts):
    if hashlib.sha256(d).hexdigest()!='671782a5b25d7abac07e084a7efe0d02a1248f5fb894713a34b3f8b05d637695':
        raise ValueError('Use a ROM original CRC32 5F0BD984')
    out=bytearray(d+b'\xff'*len(d))
    for key,(size,text) in texts.items():
        a=int(key,16)
        raw=text.encode('ascii').replace(b'|',b'\0').replace(b'/',b'\xff')
        old=d[a:a+size]
        if len(raw)>size or old.strip(b'\0').count(0)!=raw.count(0):
            raise ValueError(key)
        if a<0x6000 and (raw.count(255)!=old.count(255) or max(map(len,raw.split(b'\xff')))>20):
            raise ValueError(key)
        out[a:a+size]=raw.ljust(size,b'\0')
    struct.pack_into('>I',out,0x1a4,len(out)-1)
    credito.aplicar(out,0x20000)
    struct.pack_into('>H',out,398,checksum(out))
    return bytes(out)

if __name__=='__main__':
    d=source.read_bytes()
    out=build(d,json.loads(catalog.read_text(encoding='utf8')))
    target.write_bytes(out)
    patch.parent.mkdir(exist_ok=True)
    patch.write_bytes(ips(d+bytes(x^255 for x in out[len(d):]),out))
    print(hashlib.sha256(out).hexdigest())