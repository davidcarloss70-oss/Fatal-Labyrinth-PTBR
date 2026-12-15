"""Mapas de corredores e salas de Fatal Labyrinth."""
import struct


def unpack(d,a):
 w=bytearray(4096);i=4078;o=bytearray()
 end=a+2+int.from_bytes(d[a:a+2],"big")
 a+=2
 while a<end:
  b=d[a];a+=1
  for j in range(8):
   if a>=end:break
   if b&(128>>j):
    w[i]=d[a];o.append(d[a]);i=(i+1)&4095;a+=1
   else:
    v=d[a]*256+d[a+1];a+=2
    for k in range((v&15)+3):
     w[i]=w[((v>>4)+k)&4095];o.append(w[i]);i=(i+1)&4095
 return bytes(o)
def rooms(d,n):
 a=65536+int.from_bytes(d[0x10452+2*n:0x10454+2*n],"big")
 s=set()
 while d[a]!=255:
  x,y,w,h=d[a:a+4];a+=4
  s.update(i+j*32 for j in range(y,y+h)for i in range(x,x+w))
 return s
def reach(s):
 q=[min(s)];r=set(q)
 for i in q:
  for j in [i+32,i-32,i+1,i-1]:
   if j in s and j not in r and abs(i%32-j%32)<2:
    q.append(j);r.add(j)
 return r


def check(s,delta):
    if len(delta)%3 or len(delta)>3072 or any(c not in "0123456789abcdef" for c in delta):
        raise ValueError("Dados de mapa inválidos.")
    cells = {int(delta[i:i+3],16) for i in range(0,len(delta),3)}
    if any(not (1<=i%32<=30 and 1<=i//32<=30) or i in s for i in cells):
        raise ValueError("As bordas e as salas são fixas.")
    return cells


def paths(raw,n):
    return {i for i in range(1024) if raw[n*128+i//8] & (128>>(i%8))}


def validate(raw,n,s,delta):
    opened = s | (paths(raw,n)^check(s,delta))
    if len(opened)!=len(reach(opened)):
        raise ValueError("Há trechos isolados. Ligue os caminhos antes de aplicar.")


def install(out,get,raw):
    # Após expandir os mapas originais, atualiza apenas os modelos editados.
    data = 0x26000
    routine = bytearray.fromhex("4eb9 00000640 48e7 80c0")
    for i in range(30):
        delta = get(f"map{i}")
        if not delta:
            continue
        bitmap = bytearray(raw[128*i:128*i+128])
        for j in check(rooms(out,i),delta):
            bitmap[j//8] ^= 128>>(j%8)
        if out[data:data+128]!=b"\xff"*128:
            raise ValueError("Área de mapas ocupada.")
        out[data:data+128] = bitmap
        routine.extend(bytes.fromhex(f"41f9 {data:08x} 43f9 {0xff6000+i*128:08x} 701f 22d8 51c8 fffc"))
        data += 128
    if data!=0x26000:
        routine.extend(bytes.fromhex("4cdf 0301 4e75"))
        if out[0xede0:0xede6]!=routine[:6] or out[0x27000:0x27000+len(routine)]!=b"\xff"*len(routine):
            raise ValueError("Rotina de mapas incompatível.")
        out[0x27000:0x27000+len(routine)] = routine
        out[0xede0:0xede6] = bytes.fromhex("4eb9 00027000")
    if get("fixed"):
        # Mantém os modelos especiais 10, 30 e 31 nos andares previstos.
        if out[0xee0c:0xee12]!=bytes.fromhex("7401 7e08 6104"):
            raise ValueError("Ordem de mapas incompatível.")
        out[0xee0c:0xee12] = bytes.fromhex("4ef9 00027400")
        code = bytes.fromhex("43f9 00027420 701e 10d9 51c8 fffc 4e75")
        out[0x27400:0x27400+len(code)] = code
        out[0x27420:0x2743f] = bytes(range(1,32))
