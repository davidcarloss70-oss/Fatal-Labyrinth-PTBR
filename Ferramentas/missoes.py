"""Diário de missões para a ROM USA/EU. Rotinas de 68000 e páginas do VDP."""
import struct
from compilar import SLOTS

KINDS = ("Desligada","Derrotar monstros","Chegar ao andar","Atingir nível","Equipar item","Possuir item")
COUNT = 8
DEFAULT = dict(kind=0,title="",story="",target=0,qty=1,floor=1,level=1,gear=0,xp=0,heal=0,power=0)
LIMITS = dict(kind=(0,5),target=(0,37),qty=(1,9),floor=(1,31),level=(1,17),
              gear=(0,46),xp=(0,1000),heal=(0,1),power=(0,9))


def validate(q,chars):
    if type(q)!=dict or q.keys()!=DEFAULT.keys():
        raise ValueError("Formato de missão inválido.")
    for key,(lo,hi) in LIMITS.items():
        if type(q[key])!=int or not lo<=q[key]<=hi:
            raise ValueError(f"Revise o campo {key} ({lo} a {hi}).")
    for k,n in (("title",1),("story",4)):
        text = q[k]
        if type(text)!=str or set(text)-set(chars+"\n"):
            raise ValueError("Use letras da fonte do jogo na missão.")
        if len(text.split("\n"))>n or max(map(len,text.split("\n")))>32:
            raise ValueError(f"Use até {n} linha(s) de 32 caracteres.")
    if q["kind"] and not q["title"].strip():
        raise ValueError("Dê um título à missão.")
    if q["kind"] in (4,5) and not q["gear"]:
        raise ValueError("Escolha o item da missão.")


def active(get):
    return [q for i in range(COUNT) if (q:=get(f"quest{i}"))["kind"]]


def page(get,qs,i,progress=0,done=False):
    q = qs[i]
    lines = [""]*16
    lines[0] = f"MISSÃO {i+1} DE {len(qs)}"
    lines[1] = q["title"]
    for j,line in enumerate(q["story"].split("\n")):
        lines[3+j] = line
    name = get(f"dbe9.{4+q['target']}") if q["target"] else "MONSTROS"
    gear = get(f"d1d1.{q['gear']-1}") if q["gear"] else ""
    lines[8] = ("",f"DERROTE {name}   {progress} DE {q['qty']}",
                f"CHEGUE AO ANDAR {q['floor']}",f"ALCANCE O NÍVEL {q['level']}",
                f"EQUIPE {gear}",f"TENHA {gear}")[q["kind"]]
    cond = []
    if q["floor"]>1 and q["kind"]!=2:
        cond.append(f"ANDAR MÍN. {q['floor']}")
    if q["level"]>1 and q["kind"]!=3:
        cond.append(f"NÍVEL MÍN. {q['level']}")
    lines[9] = "  ".join(cond)
    if gear and q["kind"] not in (4,5):
        lines[10] = "USE "+gear
    prizes = []
    if q["xp"]:
        prizes.append(f"{q['xp']} EXP")
    if q["power"]:
        prizes.append(f"{q['power']} FORÇA")
    if q["heal"]:
        prizes.append("CURA")
    lines[12] = "PRÊMIO RECEBIDO" if done else "RECOMPENSA"
    lines[13] = "   ".join(prizes) or "AVANÇO NA HISTÓRIA"
    lines[15] = "START PARA CONTINUAR"
    if done:
        lines[8:11] = ["MISSÃO CONCLUÍDA","",("A SEGUIR: "+qs[i+1]["title"])[:32] if i+1<len(qs) else "FIM DA HISTÓRIA"]
    return lines


def conditions(q):
    # Cada par contém uma comparação e o desvio para condição falsa.
    checks = []
    if q["floor"]>1:
        checks.append((f"0c38 {q['floor']:04x} 9413","65"))
    if q["level"]>1:
        checks.append((f"0c38 {q['level']-1:04x} 9414","65"))
    if q["gear"]:
        # Cada entrada do inventário tem quatro bytes. Os 32 primeiros
        # espaços correspondem às quatro categorias de equipamento.
        mask = 127 if q["kind"]==5 else 255
        wanted = q["gear"] if mask==127 else q["gear"]+128
        scan = ("48e7 6080 41f8 9440 721f 1410 "
                f"0202 {mask:04x} 0c02 {wanted:04x} 6706 5848 51c9 fff0 4cdf 0106")
        checks.append((scan,"66"))
    return checks


def guarded(checks,body):
    for test,branch in reversed(checks):
        body = bytes.fromhex(test+f" {branch}00 {len(body)+2:04x}")+body
    return body


def kills(get):
    # FF943B: quatro bits para a etapa, quatro para o contador de vitórias.
    # A rotina de abate usa A1 para o monstro e D0 para a experiência.
    code = bytearray()
    for i,q in enumerate(active(get)):
        if q["kind"]!=1:
            continue
        a = 16*i
        checks = [(f"0c38 {a:04x} 943b","65"),(f"0c38 {a+q['qty']:04x} 943b","64")]
        if q["target"]:
            checks.append((f"0c69 {q['target']-1:04x} 0030","66"))
        code.extend(guarded(checks+conditions(q),bytes.fromhex("5238 943b")))
    return code


def award(q,i):
    code = bytearray.fromhex(f"11fc {(i+1)*16:04x} 943b")
    if q["xp"]:
        # Mantém o total abaixo da sentinela 7FFF e recalcula o nível.
        code.extend(bytes.fromhex(f"303c {q['xp']:04x} d078 9422 0c40 7ffe 6304 303c 7ffe 31c0 9422 4eb9 000052dc"))
    if q["power"]:
        # O jogo mantém a força em binário e em decimal compactado.
        code.extend(bytes.fromhex(f"7400 1438 941e 0642 {q['power']:04x} 0c42 0063 6302 7463 11c2 941e 4eb9 0000b450 11c2 9418"))
    if q["heal"]:
        code.extend(bytes.fromhex("31f8 940e 9410"))
    return code


def install(out,get):
    import rotas
    qs = active(get)
    if not qs:
        return
    # Entrada exclusiva da pausa durante o jogo. Uma confirmação por Start.
    hook = 0x3da4
    old = bytes.fromhex("11fc 0014 ff81")
    if out[hook:hook+6]!=old:
        raise ValueError("Ponto de pausa incompatível.")
    pc,ptr = 0x2a000,0x2bc00
    if len(out)>0x40000:
        pc=0x4e000
    code = bytearray.fromhex("48e7 fffe")
    jumps = []

    def picture(rows):
        nonlocal ptr
        if len(rows)!=16 or any(len(line)>32 for line in rows):
            raise ValueError("A página excede os limites do diário.")
        text = "".join(line.center(32) for line in rows)
        raw = text.translate(str.maketrans(SLOTS)).encode("ascii")
        data = struct.pack(">512H",*(0x802d+x for x in raw))
        if ptr==0x40000:
            ptr=0x54000
        if out[ptr:ptr+1024]!=b"\xff"*1024:
            raise ValueError("Espaço insuficiente para o diário.")
        out[ptr:ptr+1024] = data
        ptr += 1024
        return bytes.fromhex(f"43f9 {ptr-1024:08x}")

    def option(checks,body):
        code.extend(guarded(checks,body+bytes.fromhex("6000 0000")))
        jumps.append(len(code)-2)

    for i,q in enumerate(qs):
        a = i*16
        count = q["qty"] if q["kind"]==1 else 0
        for n in range(count):
            option([(f"0c38 {a+n:04x} 943b","66")],picture(page(get,qs,i,n)))
        match = [(f"0c38 {a+count:04x} 943b","66")]
        completed=page(get,qs,i,done=True)
        route=rotas.choose(get,i,completed,option,picture)
        option(match+([] if count else conditions(q)),award(q,i)+route+picture(completed))
        if not count:
            option(match,picture(page(get,qs,i)))
    rotas.endings(out,get,option,picture)
    end = [""]*16
    end[1] = "HISTÓRIA CONCLUÍDA"
    end[3] = qs[-1]["title"]
    end[6] = "TODAS AS MISSÕES CUMPRIDAS!"
    end[10] = "A AVENTURA CONTINUA."
    if get("pageEnd").strip():
        end[3:14] = [""]*11
        for j,line in enumerate(get("pageEnd").split("\n")):
            end[4+j] = line
    end[15] = "START PARA CONTINUAR"
    code.extend(picture(end))
    for j in jumps:
        struct.pack_into(">h",code,j,len(code)-j)
    # Plano da pausa, 32 colunas centrais por 16 linhas. A6 = controle VDP.
    code.extend(bytes.fromhex("40e7 46fc 2700 4df9 00c00004 303c b188 721f 740f 4eb9 0000c6a8 4eb9 0000c960 46df 4cdf 7fff"))
    code.extend(old+bytes.fromhex("4e75"))
    if len(code)>(0x3e00 if pc>0x40000 else 0x1c00) or out[pc:pc+len(code)]!=b"\xff"*len(code):
        raise ValueError("Área de missões ocupada.")
    out[pc:pc+len(code)] = code
    out[hook:hook+6] = bytes.fromhex(f"4eb9 {pc:08x}")
