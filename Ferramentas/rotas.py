"""Rotas do diário e despedidas da campanha."""
from compilar import SLOTS
from missoes import guarded

DEFAULT=dict(left="",right="",a=0,b=0)
B=bytes.fromhex


def validate(v,source,chars):
    if set(v)!=set(DEFAULT):
        raise ValueError("Rota inválida.")
    for k in ("left","right"):
        t=v[k]
        if type(t)!=str or len(t)>22 or set(t)-set(chars):
            raise ValueError("Use até 22 caracteres da fonte por escolha.")
    for k in ("a","b"):
        n=v[k]
        if type(n)!=int or n not in [-4,-3,-2,-1,0,*range(source+2,9)]:
            raise ValueError("Escolha uma etapa posterior ou um final.")
    if v["b"] and (not v["a"] or v["b"]==v["a"] or not v["left"].strip() or not v["right"].strip()):
        raise ValueError("Defina duas opções com nomes e destinos diferentes.")


def sequence(get):
    return [i for i in range(8) if get(f"quest{i}")["kind"]]


def destination(get,num):
    if num<0:
        if not get(f"final{-num}").strip():
            raise ValueError(f"Escreva o final {-num} antes de exportar.")
        return 0xa0-num
    stages=sequence(get)
    if num-1 not in stages:
        raise ValueError(f"Ative a missão {num} ou altere a rota.")
    return 16*stages.index(num-1)


def state(n):
    return B(f"11fc {n:04x} 943b")


def choose(get,i,rows,option,picture):
    src=sequence(get)[i]
    route=get(f"branch{src}")
    if not route["a"]:
        return b""
    a=destination(get,route["a"])
    if not route["b"]:
        rows[10]="PRÓXIMA ETAPA" if a<128 else "FIM DA HISTÓRIA"
        return state(a)
    b=destination(get,route["b"])
    pending=0x90+i
    check=[(f"0c38 {pending:04x} 943b","66")]
    rows[8:12]=["ESCOLHA AO REABRIR O DIÁRIO","ESQ. "+route["left"],"DIR. "+route["right"],"SEGURE A DIREÇÃO E USE START"]
    for bit,dest,title in [(2,a,route["left"]),(3,b,route["right"])]:
        result=[""]*16
        result[2]="CAMINHO ESCOLHIDO"
        result[5]=title
        result[9]="REABRA O DIÁRIO PARA LER"
        result[10]="O FINAL." if dest>128 else "A PRÓXIMA MISSÃO."
        result[15]="START PARA CONTINUAR"
        option(check+[(f"0838 {bit:04x} ff8e","67")],state(dest)+picture(result))
    option(check,picture(rows))
    return state(pending)


def endings(out,get,option,picture):
    # O índice original em 9620 também é usado na vila. Só substitui
    # o ponteiro da despedida 5CB4, com o final já conquistado.
    code=bytearray.fromhex("2c78 9620 3c76 0000")
    for i in range(1,5):
        text=get(f"final{i}")
        if not text.strip():
            continue
        rows=[""]*16
        rows[2]=f"FINAL {i}"
        for j,line in enumerate(text.split("\n")):
            rows[5+j*2]=line
        rows[15]="START PARA CONTINUAR"
        check=[(f"0c38 {160+i:04x} 943b","66")]
        option(check,picture(rows))
        ptr=0x52000+128*i
        raw=(text+"\n"*(4-text.count("\n"))).translate(str.maketrans(SLOTS)).encode("ascii").replace(b"\n",b"\xff")+b"\0"
        out[ptr:ptr+len(raw)]=raw
        code.extend(guarded([("bdfc 00005cb4","66")]+check,B(f"4df9 {ptr:08x}")))
    if len(code)>8:
        code.extend(B("4e75"))
        if out[0x26c4:0x26cc]!=code[:8]:
            raise ValueError("Rotina de final incompatível.")
        out[0x51e00:0x51e00+len(code)]=code
        out[0x26c4:0x26cc]=B("4eb9 00051e00 4e71")
