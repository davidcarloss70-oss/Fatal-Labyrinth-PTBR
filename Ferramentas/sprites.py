"""Blocos gráficos Nemesis. O projeto guarda apenas pixels alterados."""
import struct


def word(d,p):
    return int.from_bytes(d[p:p+2],"big")


def decode(d,p):
    head=word(d,p)
    p+=2
    table={}
    while d[p]!=255:
        b=d[p];p+=1
        if b&128:
            ink=b&15
            continue
        length=b&15
        table[f"{d[p]:0{length}b}"]=format(ink,"x")*((b>>4)+1)
        p+=1
    p+=1
    size=(head&32767)*64
    bits="".join(format(n,"08b") for n in d[p:p+size*2+16])
    pixels=[]
    i=n=0
    while n<size:
        if bits[i:i+6]=="111111":
            s=format(int(bits[i+9:i+13],2),"x")*(int(bits[i+6:i+9],2)+1)
            i+=13
        else:
            for j in range(1,9):
                s=table.get(bits[i:i+j])
                if s:
                    i+=j
                    break
            else:
                raise ValueError("Código de gráfico desconhecido.")
        pixels.append(s)
        n+=len(s)
    rows="".join(pixels)
    if head&32768:
        acc=0
        result=[]
        for i in range(0,size,8):
            acc^=int(rows[i:i+8],16)
            result.append(f"{acc:08x}")
        rows="".join(result)
    return rows[:size]


def encode(rows):
    # Códigos de cinco bits para pixels individuais. A área expandida
    # permite usar uma tabela fixa, sem diminuir a resolução.
    out=bytearray(struct.pack(">H",len(rows)//64))
    for c in range(16):
        out.extend((128+c,5,c))
    out.append(255)
    for i in range(0,len(rows),8):
        v=0
        for c in rows[i:i+8]:
            v=(v<<5)|int(c,16)
        out.extend(v.to_bytes(5,"big"))
    out.extend(b"\0\0\0")
    return bytes(out)


def banks(rom):
    return list(dict.fromkeys([0x1a42a,0x1bb74,0x12a64,0x12752,0x1fd8a,0x19edc]+[0x10000+word(rom,a) for a in range(0x9f6c,0x9ff9,4)]))


def restore(orig,changes):
    data=list(orig)
    if not isinstance(changes,dict):
        raise ValueError("Conjunto de sprites inválido.")
    for k,v in changes.items():
        if not k.isdecimal() or len(k)>4 or int(k)>=len(orig)//64 or not isinstance(v,str) or len(v)!=64 or set(v)-set("0123456789abcdef"):
            raise ValueError("Bloco de sprite inválido.")
        start=int(k)*64
        data[start:start+64]=v
    return "".join(data)


def install(out,m):
    cursor=0x60000
    code=bytearray()
    for i,(p,orig) in enumerate(m.tiles.items()):
        changes=m.get(f"sprite{i}")
        if not changes:
            continue
        data=encode(restore(orig,changes))
        if cursor+len(data)>len(out):
            raise ValueError("Espaço de sprites esgotado.")
        out[cursor:cursor+len(data)]=data
        if i<6:
            for a in range(0x3ee0,0x3f26,6):
                if int.from_bytes(out[a:a+4],"big")==p:
                    struct.pack_into(">I",out,a,cursor)
            if p in (0x1a42a,0x1bb74,0x19edc):
                struct.pack_into(">I",out,{0x1a42a:0xc5c,0x1bb74:0xc6e,0x19edc:0xc4a}[p],cursor)
        else:
            code.extend(bytes.fromhex(f"0c81 {p:08x} 6606 223c {cursor:08x}"))
        cursor+=len(data)
    if code:
        code.extend(bytes.fromhex("2041 4eb8 fa70 4e75"))
        out[0x53000:0x53000+len(code)]=code
        assert out[0x9d3a:0x9d40]==bytes.fromhex("2041 4eb8 fa70")
        out[0x9d3a:0x9d40]=bytes.fromhex("4eb9 00053000")

def labels(m):
    names=["Herói","Efeitos","Animações","Objetos","Painel","Molduras"]
    for p in list(m.tiles)[6:]:
        users=set()
        for f in range(30):
            for j,n in enumerate(creatures(m.rom,f)):
                if word(m.rom,word(m.rom,0x9f4a+2*(f//2))+4*j+2)==p-65536:
                    users.add(m.get(f"dbe9.{5+n}"))
        names.append(", ".join(sorted(users)) or ("Dragão" if p==0x13162 else "Especiais"))
    return names


def creatures(d,n):
    pos=word(d,0x9ea6+(n//2)*2)
    return list(d[pos:pos+4])
