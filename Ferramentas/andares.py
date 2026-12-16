"""Salas extras e reservas de posições por andar."""
import mapas
import sprites
from missoes import guarded
from struct import pack

EMPTY={"rooms":[],"monsters":[],"items":[]}


def area(rect):
    x,y,w,h=rect
    return {32*j+i for i in range(x,x+w) for j in range(y,y+h)}


def check(m,n,v):
    if type(v)!=dict or v.keys()!=EMPTY.keys() or any(type(x)!=list for x in v.values()):
        raise ValueError("Dados do andar inválidos.")
    base=mapas.rooms(m.rom,n)
    paths=mapas.paths(m.rawmaps,n)^mapas.check(base,m.get(f"map{n}"))
    occupied={sprites.word(m.rom,0x108be+2*n)}
    for div,addr in [(3,0x108f8),(4,0x1090a)]:
        if (n+1)%div==0:
            occupied.add(sprites.word(m.rom,addr+2*((n+1)//div-1)))
    if len(v["rooms"])>8:
        raise ValueError("Use até oito salas extras.")
    for rect in v["rooms"]:
        if type(rect)!=list or len(rect)!=4 or any(type(a)!=int for a in rect):
            raise ValueError("Sala inválida.")
        x,y,w,h=rect
        if min(x,y)<1 or min(w,h)<2 or max(x+w,y+h)>31:
            raise ValueError("Desenhe uma sala de pelo menos 2 × 2 dentro da borda.")
        cells=area(rect)
        if cells & (base|occupied):
            raise ValueError("A sala invade outra sala ou uma passagem especial.")
        base |= cells
    if len(base)>890 or mapas.reach(base|paths)!=base|paths:
        raise ValueError("Ligue todas as salas e use até 890 casas de sala.")
    for k,allowed in [("items",range(1,92)),("monsters",sprites.creatures(m.rom,n))]:
        if not v[k]:
            continue
        if n>=29 or not m.get("fixed"):
            raise ValueError("Ative a ordem fixa. Posições manuais usam andares de 1 a 29.")
        if len(v[k])>5:
            raise ValueError("Até cinco itens e cinco monstros por andar.")
        for pair in v[k]:
            if type(pair)!=list or len(pair)!=2 or any(type(x)!=int for x in pair):
                raise ValueError("Posição inválida.")
            pos,ident=pair
            if pos not in base or pos in occupied or ident not in allowed:
                raise ValueError("Escolha uma casa livre de sala e um tipo válido para o andar.")
            occupied.add(pos)


def category(item):
    for last,cat in [(15,0),(20,2),(25,1),(32,3),(39,4),(46,5),(56,6),
                     (68,7),(76,8),(86,9),(91,10)]:
        if item<=last:
            return cat


def install(out,get):
    # Cada rotina repete as instruções substituídas e volta ao fluxo do jogo.
    # O código novo e as listas de retângulos ocupam o banco expandido.
    B=bytes.fromhex
    def jmp(addr):
        return B(f"4ef9 {addr:08x}")
    def gate(i,body):
        return guarded([(f"0c38 {i+1:04x} 9413","66")],body)
    def avoid(positions,reg,addr):
        return b"".join(B(f"0c4{reg} {pos:04x} 6606")+jmp(addr) for pos in positions)
    rooms=bytearray()
    hero=bytearray()
    drop=bytearray()
    subtype=bytearray()
    spawn=bytearray()
    kinds=bytearray()
    reject=bytearray()
    ptr=0x40000
    for i in range(30):
        v=get(f"floorplan{i}")
        if v["rooms"]:
            pos=0x10000+sprites.word(out,0x10452+i*2)
            end=pos
            while out[end]!=255:
                end+=4
            data=out[pos:end]+b"".join(bytes(rect) for rect in v["rooms"])+b"\xff\x00"
            out[ptr:ptr+len(data)]=data
            rooms.extend(B(f"0c43 {2*i:04x} 660c 41f9 {ptr:08x}")+jmp(0xeeac))
            ptr+=len(data)
        items,monsters=v["items"],v["monsters"]
        reserved=[x for x,_ in items+monsters]
        if not reserved:
            continue
        hero.extend(gate(i,avoid(reserved,5,0xf240)))
        slots=bytearray()
        subs=bytearray()
        for j,(cell,item) in enumerate(items):
            slots.extend(B(f"0c47 {j:04x} 660c 343c {cell:04x} 70{category(item):02x}")+jmp(0xf42e))
            subs.extend(B(f"0c47 {j:04x} 6606 157c {item:04x} 000d"))
        drop.extend(gate(i,slots+avoid(reserved,2,0xf3e0)))
        if subs:
            subtype.extend(gate(i,subs))
        if items:
            reject.extend(gate(i,avoid([x for x,_ in items],1,0x9dd4)))
        if monsters:
            coord=bytearray()
            ids=bytearray()
            for j,(cell,kind) in enumerate(monsters):
                addr=0x8610+j*64
                coord.extend(B(f"b0fc {addr:04x} 660e 45e9 {2*j+2:04x} 323c {cell:04x}")+jmp(0x9dea))
                ids.extend(B(f"b0fc {addr:04x} 6602 70{kind:02x}"))
            spawn.extend(gate(i,coord))
            kinds.extend(gate(i,ids))
    cursor=0x41000
    def hook(site,original,code,trailer):
        nonlocal cursor
        if not code:
            return
        raw=B(original)
        if out[site:site+len(raw)]!=raw:
            raise ValueError(f"Rotina de andar incompatível em {site:x}.")
        payload=code+trailer
        if cursor+len(payload)>0x4e000:
            raise ValueError("Limite de posições excedido.")
        out[cursor:cursor+len(payload)]=payload
        out[site:site+len(raw)]=jmp(cursor)+B("4e71")*((len(raw)-6)//2)
        cursor+=len(payload)
    hook(0xee9c,"41f9 00010452",rooms,B("41f9 00010452")+jmp(0xeea2))
    hook(0xf258,"31c5 801e 48c5",hero,B("31c5 801e 48c5")+jmp(0xf25e))
    hook(0xf3f2,"0831 0006 2000",drop,B("0831 0006 2000")+jmp(0xf3f8))
    if subtype:
        hook(0xf45c,"6118 45ea 0010",B("4eb9 0000f476")+subtype,B("45ea 0010")+jmp(0xf462))
    hook(0x9dc6,"45d1 0c38 001f 9413",spawn,B("45d1 0c38 001f 9413")+jmp(0x9dce))
    if reject:
        hook(0x9dd4,"4e43 82d3 4841 d241 3233 1002",B("4e43 82d3 4841 d241 3233 1002")+reject,jmp(0x9de0))
    hook(0x9e56,"41e8 0030 30c0",kinds,B("41e8 0030 30c0")+jmp(0x9e5c))
