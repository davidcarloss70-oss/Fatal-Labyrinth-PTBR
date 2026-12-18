"""Modelo do editor de Fatal Labyrinth. Projetos só armazenam diferenças."""
import json
import struct
import sys
import hashlib
import unicodedata
from pathlib import Path
import compilar as c
import missoes
import mapas
import sprites, andares, rotas

CATALOG = Path(sys._MEIPASS)/"Textos/pt-BR.json" if getattr(sys,"frozen",False) else c.catalog
BASE = json.loads(CATALOG.read_text(encoding="utf8"))
CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 !?,.-:" + "".join(c.SLOTS)
LEVELS = [k for k in BASE if 0xfbd3 <= int(k,16) <= 0xfc5c]
GROUPS = ["Prólogo", "Vila e final", "Itens", "Monstros", "Herói e níveis",
          "Eventos", "Menus e créditos", "Fonte 8 × 8", "Paleta", "Missões", "Mapas", "Salas e objetos", "Sprites", "Rotas e finais"]
LABELS = {"d187":"Categoria", "d492":"Ação", "d4b0":"Cor", "d506":"Tipo",
          "d513":"Tipo", "d525":"Objeto", "db83":"Inventário", "dbe9":"Pontos"}
FORMAT = "FatalLabyrinthMod/1"


def letter(ch):
    return 0x198e0 + 8*(ord(c.SLOTS.get(ch,ch))-32)


def encode(s):
    return s.translate(str.maketrans(c.SLOTS)).encode("ascii")


def title_screen(out,name):
    # O jogo já monta APERTE START e o crédito com a fonte de sprites.
    # Usa a mesma rotina em outra linha, com até 20 sprites por varredura.
    addr=0x27800
    old=bytes.fromhex("323c 0140 343c 0158")
    raw=encode(name)
    if not 1<=len(raw)<=20:
        raise ValueError("O título do mod deve ter de 1 a 20 caracteres.")
    x=128+104-4*len(raw)
    code=bytes.fromhex(f"323c 0130 343c {x:04x} 43f9 00027840 4eb9 00000fc8")+old+bytes.fromhex("4e75")
    if out[0xfa4:0xfac]!=old or out[addr:addr+96]!=b"\xff"*96:
        raise ValueError("Tela de título incompatível.")
    out[addr:addr+len(code)]=code
    out[addr+64]=len(raw)-1
    out[addr+65:addr+65+len(raw)]=raw
    out[0xfa4:0xfac]=bytes.fromhex("4eb9 00027800 4e71")


def word(d, a):
    return int.from_bytes(d[a:a+2], "big")


def color(n):
    return "#" + "".join(f"{round(((n >> k)&7)*255/7):02x}" for k in (1,5,9))


def intro(emit, ctrl, data, rom, pages):
    # Após os créditos, antes da inicialização normal, com vídeo desligado.
    # As letras usam a mesma matriz de pixels que o jogo.
    ctrl(0xc0000000)
    data(0x200)
    data(0xeee)
    ctrl(0x40200000)
    for ch in CHARS:
        for row in rom[letter(ch):letter(ch)+8]:
            emit(f"26bc {row:08b}")
    for page in pages:
        lines = page.split("\n")
        for i,line in enumerate(lines):
            addr = (14-len(lines)+2*i)*32 + (32-len(line))//2
            ctrl(0x40000003 | (addr*2 << 16))
            for ch in line:
                data(0 if ch == " " else CHARS.index(ch)+1)
        # 300 quadros de vídeo por página, com espera pelo intervalo vertical.
        emit("38bc 8144 303c 012b 3214 0801 0003 66f8 3214 0801 0003 67f8 51c8 ffee 38bc 8104")
        ctrl(0x40000003)
        emit("303c 037f 36bc 0000 51c8 fffa")
    for addr,count in [(0x40200000,len(CHARS)*16),(0xc0000000,2)]:
        ctrl(addr)
        emit(f"303c {count-1:04x} 36bc 0000 51c8 fffa")



def rewards(out,get,rom):
    # A1 aponta para o monstro abatido. O jogo usa o tipo em +$30,
    # a experiência em +$34 e o andar em $FF9413.
    code = bytearray.fromhex("3029 0034")
    for i in range(3):
        target,floor,bonus,heal = (get(f"{name}{i}") for name in ("target","floor","bonus","heal"))
        if not target or not (bonus or heal):
            continue
        body = bytearray()
        if bonus:
            body.extend(bytes.fromhex(f"0640 {bonus:04x}"))
        if heal:
            body.extend(bytes.fromhex("31f8 940e 9410"))
        if floor:
            body = bytearray.fromhex(f"0c38 {floor:04x} 9413 66{len(body):02x}")+body
        code.extend(bytes.fromhex(f"0c69 {target-1:04x} 0030 66{len(body):02x}")+body)
    code.extend(missoes.kills(get))
    if len(code)==4 and not any(get(f"xp{i}")!=word(rom,0xa170+i*2) for i in range(37)):
        return
    # Impede que o total ultrapasse a sentinela $7fff da tabela de níveis.
    code.extend(bytes.fromhex("d078 9422 0c40 7ffe 6304 303c 7ffe 31c0 9422 4e75"))
    addr = 0x28000
    if out[addr:addr+len(code)]!=b"\xff"*len(code) or out[0x512e:0x5136]!=bytes.fromhex("3029 0034 d178 9422"):
        raise ValueError("Área da rotina de recompensas incompatível.")
    out[addr:addr+len(code)] = code
    out[0x512e:0x5136] = bytes.fromhex("4eb9 00028000 4e71")

class Mod:
    def __init__(self, rom):
        self.rom = rom
        self.base = c.build(rom, BASE)
        self.defaults, self.ranges, self.entries = {}, {}, []
        self.values = {}
        def number(key, name, value, low, high):
            self.defaults[key] = value
            self.ranges[key] = (name,low,high)
            return key
        def entry(group, name, *keys):
            self.entries.append((group, name, keys))
        self.defaults["modtitle"] = ""
        entry(0,"Nome do mod","modtitle")
        for i in range(4):
            key = f"page{i}"
            self.defaults[key] = ""
            entry(0, f"Cena {i+1}", key)
        self.defaults["pageEnd"] = ""
        entry(0,"Epílogo do diário","pageEnd")
        for i in range(3):
            entry(5,f"Recompensa {i+1}",
                  number(f"target{i}","Monstro • 0 desliga a regra",0,0,37),
                  number(f"floor{i}","Andar • 0 para todos",0,0,31),
                  number(f"bonus{i}","Experiência extra",0,0,1000),
                  number(f"heal{i}","Cura total • 1 sim, 0 não",0,0,1))
        entry(4,"Início da aventura",number("life","Vida inicial",50,1,9999),
              number("strength","Força inicial",2,1,99),
              number("weapon","Equipamento inicial • nº 1 a 24",1,1,24))
        self.defaults["pause.0"] = "PAUSA "
        entry(6,"Pausa","pause.0")
        for k,(size,text) in BASE.items():
            for i,s in enumerate(text.split("|")):
                key = f"{k}.{i}"
                self.defaults[key] = s.replace("/", "\n")
                a = int(k,16)
                if k == "d1d1":
                    keys = [key]
                    if i < 46 or i >= 86:
                        keys.append(number(f"item{i}","Poder base",rom[0xcc4d+3*i],0,99))
                    entry(2,f"{i+1:02}",*keys)
                elif k == "dbe9" and i >= 5:
                    j = i-5
                    entry(3,f"{j+1:02}",key,
                          number(f"hp{j}","Vida",word(rom,0xa126+2*j),1,9999),
                          number(f"xp{j}","Experiência concedida",word(rom,0xa170+2*j),0,1024),
                          number(f"hit{j}","Combate • fator de acerto",rom[0xa1bb+2*j],1,127))
                elif k in LEVELS:
                    j = LEVELS.index(k)
                    keys = [key]
                    if j:
                        keys.append(number(f"level{j}", "Experiência acumulada",
                                           word(rom,0x5316+2*j),1,32766))
                    entry(4,f"Nível {j+1:02}",*keys)
                elif 0x2000 < a < 0x6000:
                    entry(1,"Vila" if a<0x5000 else "Final",key)
                elif k in ("d62d","db83"):
                    entry(5,"Mensagem" if k=="d62d" else "Inventário",key)
                else:
                    entry(6,LABELS.get(k,"Créditos" if a<0xf000 and a>0xe000 else "Tela"),key)
        for ch in CHARS.replace(" ",""):
            key = "glyph"+ch
            self.defaults[key] = self.base[letter(ch):letter(ch)+8].hex()
            entry(7,"Letra "+ch,key)
        for i in range(64):
            key = f"color{i}"
            self.defaults[key] = word(rom,0xfc68+2*i)
            entry(8,f"Banco {i//16+1}   •   Cor {i%16:02}",key)

        for i in range(missoes.COUNT):
            key = f"quest{i}"
            self.defaults[key] = missoes.DEFAULT.copy()
            entry(9,f"Etapa {i+1}",key)

        self.rawmaps = mapas.unpack(rom,0x10918)
        entry(10,"Ordem dos mapas",number("fixed","Ordem fixa • 1 sim, 0 sorteio",0,0,1))
        for i in range(30):
            key = f"map{i}"
            self.defaults[key] = ""
            entry(10,f"Mapa {i+1:02}",key)

        for i in range(30):
            key=f"floorplan{i}"
            self.defaults[key]={k:[] for k in andares.EMPTY}
            entry(11,f"Andar {i+1:02}",key)
        self.tiles={p:sprites.decode(rom,p) for p in sprites.banks(rom)}
        for i,name in enumerate(sprites.labels(self)):
            self.defaults[f"sprite{i}"]={}
            entry(12,name,f"sprite{i}")
        for i in range(8):
            self.defaults[f"branch{i}"]=rotas.DEFAULT.copy()
            entry(13,f"Após etapa {i+1}",f"branch{i}")
        for i in range(1,5):
            self.defaults[f"final{i}"]=""
            entry(13,f"Final {i}",f"final{i}")

    def get(self,key):
        return self.values.get(key,self.defaults[key])

    def block(self,k):
        return "|".join(self.get(f"{k}.{i}").replace("\n","/")
                        for i in range(BASE[k][1].count("|")+1))

    def limit(self,k):
        size,_ = BASE[k]
        return size - int(k in ("d492","d1d1","d525"))

    def width(self,key):
        if key.startswith("page"):
            return 28
        k = key.split(".")[0]
        if k=="pause":
            return 6
        if k in LEVELS or k.startswith("ed") or k.startswith("ec") or k in ("fff","f98e","f9a0"):
            return BASE[k][0]
        return {"d1d1":13,"dbe9":12,"d187":8,"d492":6,"d4b0":8}.get(k,20)

    def validate(self):
        for key,v in self.values.items():
            if key not in self.defaults or type(v)!=type(self.defaults[key]):
                raise ValueError("Campo de projeto inválido.")
            if key.startswith("floorplan"):
                andares.check(self,int(key[9:]),v)
            elif key.startswith("sprite"):
                sprites.restore(list(self.tiles.values())[int(key[6:])],v)
            elif key.startswith("branch"):
                rotas.validate(v,int(key[6:]),CHARS)
            elif key.startswith("final"):
                if len(v.split("\n"))>4 or max(map(len,v.split("\n")))>20 or set(v)-set(CHARS+"\n"):
                    raise ValueError("Use até quatro linhas de 20 letras do jogo.")
            elif key.startswith("map"):
                n = int(key[3:])
                mapas.validate(self.rawmaps,n,mapas.rooms(self.rom,n),v)
            elif key.startswith("quest"):
                missoes.validate(v,CHARS)
            elif key in self.ranges:
                name,low,high = self.ranges[key]
                if not low<=v<=high:
                    raise ValueError(f"{name} deve ficar entre {low} e {high}.")
            elif key.startswith("glyph"):
                if len(v)!=16 or any(x not in "0123456789abcdef" for x in v):
                    raise ValueError("Desenho inválido.")
            elif key.startswith("color"):
                if v & ~0xeee:
                    raise ValueError("Cor inválida.")
            else:
                bad = set(v)-set(CHARS+"\n")
                if bad:
                    raise ValueError(f"Caractere indisponível na fonte: {min(bad)!r}")
                if max(map(len,v.split("\n")))>self.width(key):
                    raise ValueError(f"Use até {self.width(key)} caracteres por linha.")
                if key=="modtitle":
                    if "\n" in v or (v and not v.strip()):
                        raise ValueError("Digite o título em uma linha ou deixe o campo vazio.")
                    continue
                if key.startswith("page"):
                    if v.count("\n")>=8:
                        raise ValueError("Cada cena aceita até 8 linhas.")
                    continue
                orig = self.defaults[key]
                if not v.strip() and orig.strip():
                    raise ValueError("Preencha o texto.")
                if v.count("\n")!=orig.count("\n") or v.endswith("\n")!=orig.endswith("\n"):
                    raise ValueError("Mantenha as quebras de linha e o final do bloco.")
                k = key.split(".")[0]
                if k=="pause":
                    continue
                if len(self.block(k))>self.limit(k):
                    raise ValueError(f"Bloco {k} sem espaço. Reduza {len(self.block(k))-self.limit(k)} caractere(s).")
        xp = [self.get(f"level{i}") for i in range(1,17)]
        if any(a>=b for a,b in zip(xp,xp[1:])):
            raise ValueError("A experiência precisa aumentar a cada nível.")

    def update(self,changes):
        before = self.values.copy()
        try:
            self.values.update(changes)
            self.validate()
            self.values = {k:v for k,v in self.values.items() if v!=self.defaults[k]}
        except Exception:
            self.values = before
            raise

    def save(self,path):
        self.validate()
        raw = json.dumps({"formato":FORMAT,"mudancas":self.values},ensure_ascii=False,indent=2)
        tmp = path.with_suffix(".flmod.tmp")
        tmp.write_text(raw,encoding="utf8")
        tmp.replace(path)

    def load(self,path):
        obj = json.loads(path.read_text("utf8"))
        if not isinstance(obj,dict) or obj.get("formato")!=FORMAT or not isinstance(obj.get("mudancas"),dict):
            raise ValueError("Este arquivo não é um projeto do editor.")
        before,self.values = self.values,{}
        try:
            self.update(obj["mudancas"])
        except Exception:
            self.values = before
            raise

    def build(self):
        self.validate()
        texts = {}
        for k,(n,s) in BASE.items():
            text = self.block(k)
            if k in LEVELS or k in ("fff","f98e","f9a0") or 0xec00<=int(k,16)<0xee00:
                text = text.ljust(n)
            texts[k] = (n,text)
        out = bytearray(c.build(self.rom,texts))
        for key,v in self.values.items():
            if key.startswith("glyph"):
                a = letter(key[-1])
                out[a:a+8] = bytes.fromhex(v)
            elif key.startswith("color"):
                struct.pack_into(">H",out,0xfc68+2*int(key[5:]),v)
            elif key in self.ranges and key not in ("life","weapon","strength"):
                for prefix,addr,step,fmt in [("level",0x5316,2,">H"),("hp",0xa126,2,">H"),
                                             ("xp",0xa170,2,">H"),("hit",0xa1bb,2,"B"),
                                             ("item",0xcc4d,3,"B")]:
                    if key.startswith(prefix):
                        struct.pack_into(fmt,out,addr+step*int(key[len(prefix):]),v)
                        break
        c.pause(out,self.get("pause.0"))
        out[0x4a9c] = int(str(self.get("strength")),16)
        out[0x4aa3] = self.get("strength")
        life = bytes.fromhex(f"{self.get('life'):04}")
        out[0x4a8e:0x4a92] = life*2
        w = self.get("weapon")
        out[0x4a86:0x4a89] = bytes([128+w,w,out[0xcc4a+3*w]])
        pages = [self.get(f"page{i}") for i in range(4) if self.get(f"page{i}").strip()]
        if pages:
            out[0x20000:0x24000] = b"\xff"*0x4000
            start = int.from_bytes(self.rom[4:8],"big")+0x84
            out[start:start+6] = self.rom[start:start+6]
            c.credito.aplicar(out,0x20000,lambda *args:intro(*args,out,pages))
        if any(k.startswith(("floorplan","sprite","branch","final")) for k in self.values):
            out.extend(b"\xff"*0x40000)
            struct.pack_into(">I",out,0x1a4,len(out)-1)
            andares.install(out,self.get)
            sprites.install(out,self)
        mapas.install(out,self.get,self.rawmaps)
        rewards(out,self.get,self.rom)
        missoes.install(out,self.get)
        struct.pack_into(">H",out,398,c.checksum(out))
        if out!=self.base or self.get("modtitle"):
            caption=next((line.strip() for s in pages for line in s.splitlines() if line.strip()),"MOD")
            caption=self.get("modtitle").strip() or caption[:20].strip()
            title_screen(out,caption)
            struct.pack_into(">H",out,398,c.checksum(out))
            ascii_name=unicodedata.normalize("NFKD",caption).encode("ascii","ignore")[:24]
            code=hashlib.sha256(out).hexdigest()[:6].upper().encode("ascii")
            name=(b"FATAL LABYRINTH - "+ascii_name[:23]+b" "+code).ljust(48)
            out[0x120:0x180]=name*2
        return bytes(out)

    def identify(self, data):
        if data == self.rom:
            return "ROM original em inglês."
        if data == self.base:
            return "Tradução PT-BR sem mod. Vida inicial 50. Start mostra PAUSA."
        if len(data) not in (262144,524288) or data[256:272]!=self.base[256:272]:
            return "Arquivo incompatível ou com tamanho incorreto."
        if word(data,398)!=c.checksum(data):
            return "Checksum incorreto. Exporte novamente o mod."
        expected=self.build()
        if data==expected:
            match="Corresponde exatamente ao projeto aberto."
        elif data[:0x120]+data[0x180:]==expected[:0x120]+expected[0x180:]:
            match="Mesmo jogo do projeto aberto. Só o título interno mudou."
        else:
            match="O conteúdo difere do projeto aberto."
        name=data[0x150:0x180].decode("ascii","replace").strip()
        diary=data[0x3da4:0x3daa] in (bytes.fromhex("4eb9 0002a000"),bytes.fromhex("4eb9 0004e000"))
        return "\n".join([match,name,"Vida inicial "+data[0x4a8e:0x4a90].hex().lstrip("0"),
                          "Start na masmorra abre o diário." if diary else "Sem diário de missões."])

    def write_export(self, path):
        patch=path.with_suffix(".ips")
        out,ips=self.export()
        path.write_bytes(out)
        patch.write_bytes(ips)
        if path.read_bytes()!=out or patch.read_bytes()!=ips:
            raise OSError("Os arquivos gravados diferem do mod gerado.")
        return self.identify(out)

    def export(self):
        out = self.build()
        return out,c.ips(self.rom+bytes(b^255 for b in out[len(self.rom):]),out)
