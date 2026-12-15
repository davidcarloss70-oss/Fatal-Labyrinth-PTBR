from pathlib import Path
import json, sys, struct
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Ferramentas'))
import compilar as c

d=c.source.read_bytes()
t=json.loads(c.catalog.read_text(encoding='utf8'))
out=c.build(d,t)
b=c.patch.read_bytes()
assert b.startswith(b'PATCH')
pos=5
copy=bytearray(d)
while b[pos:pos+3]!=b'EOF':
    a=int.from_bytes(b[pos:pos+3],'big')
    n=int.from_bytes(b[pos+3:pos+5],'big')
    pos+=5
    assert n and a<=len(copy) and pos+n<=len(b)
    copy[a:a+n]=b[pos:pos+n]
    pos+=n
assert pos+3==len(b) and copy==out
assert struct.unpack_from('>H',out,398)[0]==c.checksum(out)
assert struct.unpack_from('>I',out,420)[0]==len(out)-1
if c.target.exists():
    assert c.target.read_bytes()==out
print('OK',len(t),'blocos, checksum, tamanho e IPS.')
