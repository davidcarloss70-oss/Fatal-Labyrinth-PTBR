"""Editor de mods em português para Windows e Python 3.11."""
import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path
import mods
import missoes
from paineis import Panels
import mapas

HOME = Path(sys.executable).parent if getattr(sys,"frozen",False) else mods.c.root
FOLDER = HOME/"Edicoes"
BLUE = "#184f59"
GOLD = "#ffcc78"
BG = "#f2f4f3"
INK = "#172e39"
HELP = [
    "Cenas 1 a 4 aparecem antes do título. O epílogo aparece ao reabrir o diário após a última missão. Até 8 linhas.",
    "Cada página usa 4 linhas. Preserve as linhas em branco. A quebra final é automática.",
    "O número à esquerda identifica o item. Equipamentos permitem ajustar o poder base.",
    "Os valores se aplicam ao tipo de monstro em toda a aventura.",
    "O equipamento inicial usa o número da lista de itens. Os níveis exigem experiência crescente.",
    "Altere a mensagem de cada evento. O gatilho, o efeito e os valores dinâmicos continuam os do jogo.",
    "Preserve espaços de alinhamento e abreviações. O jogo completa os títulos com espaços.",
    "Clique ou arraste para desenhar. Clique com o botão direito para apagar. A letra muda no jogo inteiro.",
    "Paleta da tela de títulos de nível. Cada canal do Mega Drive aceita valores de 0 a 7.",
    "Título de até 32 letras. Escolha o objetivo para ativar a etapa. O jogador abre o diário com Start.",
    "Esquerdo abre caminho. Direito apaga. Salas e bordas são fixas. Em ordem fixa, o mapa 01 corresponde ao andar 01.",
    "Arraste para criar salas. Use ordem fixa para itens e monstros. O botão direito remove objetos e salas extras.",
    "Selecione um bloco. Esquerdo pinta, direito apaga. Cores de referência. Os índices reais seguem a paleta do jogo.",
    "As rotas ligam missões a etapas posteriores ou finais. Cada final aceita quatro linhas de 20 caracteres."
]


def label(parent,text,**kw):
    return tk.Label(parent,text=text,bg=kw.pop("bg",BG),fg=kw.pop("fg",INK),
                    font=("Segoe UI",kw.pop("size",10),kw.pop("weight","normal")),**kw)


class Editor(Panels):
    def __init__(self,root,model):
        self.root,self.m = root,model
        self.file = self.active = None
        self.saved = {}
        self.undo_stack = []
        self.redo_stack = []
        self.loading = False
        self.group = 0
        self.pending = False
        root.geometry("1120x790")
        root.minsize(940,670)
        root.configure(bg=BG)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(".",font=("Segoe UI",10))
        style.configure("TButton",background="#e3ebe9",foreground=INK,padding=(10,6),borderwidth=0)
        style.map("TButton",background=[("active","#c2ded9")])
        style.configure("Go.TButton",background=BLUE,foreground="white")
        style.map("Go.TButton",background=[("active","#247483")])
        head = tk.Frame(root,bg=INK,padx=18,pady=12)
        head.pack(fill="x")
        label(head,"FATAL LABYRINTH",bg=INK,fg=GOLD,size=15,weight="bold").pack(side="left")
        label(head,"   /   Editor de mods",bg=INK,fg="white",size=11).pack(side="left")
        for txt,fn in [("Exportar ROM + IPS",self.export),("Conferir ROM",self.inspect_rom),("Salvar como",lambda:self.save(True)),
                       ("Salvar",self.save),("Abrir",self.open),("Novo",self.new)]:
            ttk.Button(head,text=txt,command=fn,style="Go.TButton" if txt.startswith("Exportar") else "TButton").pack(side="right",padx=3)
        self.status = label(root,"",bg="#dce7e5",anchor="w",padx=18,pady=6)
        self.status.pack(side="bottom",fill="x")
        nav = tk.Frame(root,bg="#243f49",width=182)
        nav.pack(side="left",fill="y")
        nav.pack_propagate(False)
        label(nav,"AVENTURA",fg="#a4caca",bg="#243f49",weight="bold",pady=14).pack()
        self.nav = []
        for i,name in enumerate(mods.GROUPS):
            b = tk.Button(nav,text=f"{i+1:02}    {name}",anchor="w",relief="flat",bd=0,padx=12,pady=5,
                          font=("Segoe UI",10),activebackground=BLUE,activeforeground="white",
                          command=lambda j=i:self.switch(j))
            b.pack(fill="x")
            self.nav.append(b)
        for name,fn in [("Refazer   Ctrl+Y",lambda:self.history(True)),("Desfazer   Ctrl+Z",self.history)]:
            tk.Button(nav,text=name,bg="#243f49",fg="white",bd=0,pady=9,command=fn).pack(side="bottom",fill="x")
        mid = tk.Frame(root,bg="white",padx=12,pady=14)
        mid.pack(side="left",fill="y")
        self.query = tk.StringVar()
        label(mid,"Buscar nesta seção",bg="white").pack(anchor="w")
        search = ttk.Entry(mid,textvariable=self.query,width=27)
        search.pack(fill="x",pady=(5,10))
        search.bind("<KeyRelease>",self.filter)
        scroll = ttk.Scrollbar(mid)
        scroll.pack(side="right",fill="y")
        self.list = tk.Listbox(mid,width=28,relief="flat",bd=0,highlightthickness=0,
                               activestyle="none",font=("Segoe UI",11),fg=INK,selectbackground=BLUE,
                               exportselection=False,yscrollcommand=scroll.set)
        self.list.pack(fill="both",expand=True)
        scroll.configure(command=self.list.yview)
        self.list.bind("<<ListboxSelect>>",self.choose)
        pane = tk.Frame(root,bg=BG,padx=20,pady=12)
        pane.pack(fill="both",expand=True)
        self.heading = label(pane,"",size=16,weight="bold")
        self.heading.pack(anchor="w")
        self.hint = label(pane,"",justify="left",wraplength=445,fg="#425c66")
        self.hint.pack(anchor="w",pady=(4,8))
        bottom = tk.Frame(pane,bg=BG)
        bottom.pack(side="bottom",fill="x",pady=5)
        ttk.Button(bottom,text="Restaurar entrada",command=self.reset).pack(side="left")
        ttk.Button(bottom,text="Aplicar alterações",style="Go.TButton",command=self.apply).pack(side="right")
        self.feedback = label(pane,"",wraplength=455,justify="left")
        self.feedback.pack(side="bottom",anchor="w")
        self.body = tk.Frame(pane,bg=BG)
        self.body.pack(fill="both",expand=True)
        for key,fn in [("s",self.save),("o",self.open),("n",self.new),("e",self.export),
                       ("z",self.history),("y",lambda:self.history(True))]:
            root.bind("<Control-"+key+">",lambda e,f=fn:(f(),"break")[1])
        root.protocol("WM_DELETE_WINDOW",self.close)
        self.switch(0)

    def title(self):
        name = self.file.stem if self.file else "Novo projeto"
        count = len(self.m.values)
        self.root.title(("* " if self.pending or self.saved!=self.m.values else "")+name+"  •  Fatal Labyrinth")
        self.status.configure(text=f"{name}     |     {count} campos alterados     |     ROM original verificada    •    CRC32 5F0BD984")

    def caption(self,i):
        g,title,keys = self.m.entries[i]
        s = self.m.get(keys[0])
        if g==9:
            title += "   "+(s["title"] if s["kind"] else "Desligada")
        elif g!=7 and "." in keys[0]:
            title += "   "+s.strip().replace("\n"," ")
        elif g==0 and s:
            title += "   "+s.split("\n")[0]
        elif g==8:
            title += "   "+mods.color(s)
        return ("• " if any(k in self.m.values for k in keys) else "  ")+title[:29]

    def switch(self,g):
        if not self.apply():
            return
        self.active = None
        self.group = g
        self.query.set("")
        for i,b in enumerate(self.nav):
            b.config(bg=GOLD if i==g else "#243f49",fg=INK if i==g else "white")
        self.filter()

    def filter(self,event=None):
        if not self.apply():
            return
        self.ids = [i for i,(g,name,keys) in enumerate(self.m.entries)
                    if g==self.group and self.query.get().casefold() in
                    (name+" "+str(self.m.get(keys[0]))).casefold()]
        self.list.delete(0,"end")
        for i in self.ids:
            self.list.insert("end",self.caption(i))
        self.show(self.ids[0] if self.ids else None)

    def select(self):
        self.list.selection_clear(0,"end")
        if self.active in self.ids:
            n = self.ids.index(self.active)
            self.list.selection_set(n)
            self.list.activate(n)
            self.list.see(n)

    def choose(self,event):
        if not self.list.curselection():
            return
        i = self.ids[self.list.curselection()[0]]
        if i!=self.active:
            if self.apply():
                self.show(i)
            else:
                self.select()

    def show(self,i):
        self.loading = True
        self.active = i
        self.pending = False
        self.select()
        for child in self.body.winfo_children():
            child.destroy()
        self.feedback.config(text="")
        self.title()
        if i is None:
            self.heading.config(text="Nenhum resultado")
            self.hint.config(text="Altere a busca para ver outras entradas.")
            self.loading = False
            return
        g,name,self.keys = self.m.entries[i]
        self.heading.config(text=mods.GROUPS[g]+"   /   "+name)
        self.hint.config(text=("Ao derrotar o monstro indicado, ganhe a recompensa em cada vitória. Regras simultâneas se somam." if self.keys[0].startswith("target") else HELP[g]))
        self.vars = {}
        self.text = self.canvas = None
        key = self.keys[0]
        v = self.m.get(key)
        if key.startswith(("floorplan","sprite","branch")):
            if g==12:
                self.heading.config(text="Sprites   /   "+name,wraplength=470,justify="left")
            self.panel(key,v)
            self.loading=False
            self.preview()
            return
        if key=="modtitle":
            self.hint.config(text="Nome sob APERTE START, em uma linha de até 20 caracteres. Se ficar vazio, o mod usa a primeira linha do prólogo ou MOD.")
        if key.startswith("map"):
            self.maze(key,v)
        elif g==9:
            self.mission(v)
        elif g==7:
            self.rows = bytearray.fromhex(v)
            self.canvas = tk.Canvas(self.body,width=256,height=256,highlightthickness=0)
            self.canvas.pack(pady=8)
            for ev in ("<Button-1>","<B1-Motion>","<Button-3>","<B3-Motion>"):
                self.canvas.bind(ev,lambda e,erase="3" in ev:self.paint(e,erase))
        elif g==8:
            self.canvas = tk.Canvas(self.body,height=94,highlightthickness=0)
            self.canvas.pack(fill="x",pady=8)
            for n,shift in zip(("Vermelho","Verde","Azul"),(1,5,9)):
                var = tk.IntVar(value=(v>>shift)&7)
                self.vars[shift] = var
                tk.Scale(self.body,label=n,from_=0,to=7,orient="horizontal",variable=var,
                         bg=BG,highlightthickness=0,command=self.preview).pack(fill="x")
        else:
            if key not in self.m.ranges:
                self.trailing = v.endswith("\n") and g!=0
                if self.trailing:
                    v = v[:-1]
                height = 4 if key.startswith("final") else 8 if g==0 and key!="modtitle" else min(6,1+v.count("\n"))
                self.text = tk.Text(self.body,font=("Consolas",12),width=30,height=height,
                                    wrap="none",undo=True,relief="flat",padx=8,pady=6)
                sy = ttk.Scrollbar(self.body,command=self.text.yview)
                if height>=6:
                    sy.pack(side="right",fill="y")
                    self.text.config(yscrollcommand=sy.set)
                self.text.pack(fill="x")
                self.text.insert("1.0",v)
                self.text.bind("<KeyRelease>",self.preview)
                self.text.bind("<<Paste>>",lambda e:self.root.after_idle(self.preview))
                self.canvas = tk.Canvas(self.body,height=148 if g in (0,1) else 56,
                                        bg="#10222c",highlightthickness=0)
                self.canvas.pack(fill="x",pady=7)
                self.canvas.bind("<Configure>",self.preview)
                if height>=6:
                    self.text.config(yscrollcommand=lambda a,b:(sy.set(a,b),self.root.after_idle(self.preview)))
            for k in self.keys:
                if k in self.m.ranges:
                    title,low,high = self.m.ranges[k]
                    row = tk.Frame(self.body,bg=BG)
                    row.pack(fill="x",pady=5)
                    label(row,title).pack(side="left")
                    var = tk.StringVar(value=str(self.m.get(k)))
                    self.vars[k] = var
                    ttk.Spinbox(row,from_=low,to=high,width=8,textvariable=var).pack(side="right")
                    var.trace_add("write",self.preview)
            if key=="life" or key.startswith("target"):
                self.weapon = label(self.body,"",fg=BLUE,weight="bold")
                self.weapon.pack(anchor="w",pady=10)
        self.loading = False
        self.preview()



    def maze(self,key,value):
        n = int(key[3:])
        self.locked = mapas.rooms(self.m.rom,n)
        self.basepaths = mapas.paths(self.m.rawmaps,n)
        self.delta = mapas.check(self.locked,value)
        self.cell = max(9,min(14,(self.root.winfo_height()-310)//32))
        size = 32*self.cell
        self.canvas = tk.Canvas(self.body,width=size,height=size,bg=INK,highlightthickness=0)
        self.canvas.pack()
        for j in range(1024):
            self.square(j)
        for ev in ("<Button-1>","<B1-Motion>","<Button-3>","<B3-Motion>"):
            self.canvas.bind(ev,lambda e,erase="3" in ev:self.draw_map(e,erase))
        label(self.body,"Verde • sala     Branco • corredor     Dourado • alteração",size=9).pack()

    def square(self,j):
        n = self.cell
        x,y = j%32*n,j//32*n
        bg = "#348982" if j in self.locked else "#edece1" if j in self.basepaths else INK
        if j in self.delta:
            bg = "#804735" if j in self.basepaths else GOLD
        self.canvas.delete(f"cell{j}")
        self.canvas.create_rectangle(x,y,x+n,y+n,fill=bg,outline="#294752",tags=f"cell{j}")

    def draw_map(self,event,erase):
        x,y = event.x//self.cell,event.y//self.cell
        j = 32*y+x
        if not (0<x<31 and 0<y<31) or j in self.locked:
            return
        if (j in self.basepaths)==erase:
            self.delta.add(j)
        else:
            self.delta.discard(j)
        self.square(j)
        self.preview()

    def mission(self,q):
        self.qvars = {}
        self.qboxes = {}
        self.qt = tk.StringVar(value=q["title"])
        title = ttk.Entry(self.body,textvariable=self.qt,font=("Segoe UI",12,"bold"))
        title.pack(fill="x",pady=(0,4))
        label(self.body,"História no diário   •   até 4 linhas de 32 caracteres").pack(anchor="w")
        self.story = tk.Text(self.body,height=4,width=32,wrap="none",font=("Consolas",11),
                             bg="#132e38",fg="#fff4d8",insertbackground="white",padx=8,pady=4,bd=0)
        self.story.pack(fill="x",pady=(2,4))
        self.story.insert("1.0",q["story"])
        self.story.bind("<KeyRelease>",self.preview)
        self.story.bind("<<Paste>>",lambda e:self.root.after_idle(self.preview))
        self.qt.trace_add("write",self.preview)
        grid = tk.Frame(self.body,bg=BG)
        grid.pack(fill="x")
        grid.columnconfigure((0,1),weight=1,uniform="mission")
        names = dict(kind="Objetivo",target="Monstro",qty="Quantidade",floor="Andar mínimo",
                     level="Nível mínimo",gear="Equipamento",xp="Experiência",power="Força",heal="Cura total")
        choices = dict(kind=missoes.KINDS,heal=("Não","Sim"),
                       target=["Qualquer"]+[f"{i:02}   {self.m.get(f'dbe9.{i+4}')}" for i in range(1,38)],
                       gear=["Sem exigência"]+[f"{i:02}   {self.m.get(f'd1d1.{i-1}')}" for i in range(1,47)])
        for j,k in enumerate(("kind","target","qty","gear","floor","level","xp","power","heal")):
            row,col = divmod(j,2)
            cell = tk.Frame(grid,bg=BG)
            cell.grid(row=row,column=col,sticky="ew",padx=(0,10),pady=2)
            label(cell,names[k],size=9).pack(anchor="w")
            if k in choices:
                box = ttk.Combobox(cell,values=choices[k],state="readonly",width=14)
                box.current(q[k])
                box.bind("<<ComboboxSelected>>",self.preview)
            else:
                lo,hi = missoes.LIMITS[k]
                var = tk.StringVar(value=str(q[k]))
                self.qvars[k] = var
                var.trace_add("write",self.preview)
                box = ttk.Spinbox(cell,from_=lo,to=hi,textvariable=var,width=8)
            box.pack(fill="x")
            self.qboxes[k] = box
        tk.Button(grid,text="Ver diário",bg=BLUE,fg="white",relief="flat",pady=5,
                  command=self.journal).grid(row=4,column=1,sticky="sew",padx=(0,10),pady=2)

    def read_mission(self):
        q = dict(title=self.qt.get().upper(),story=self.story.get("1.0","end-1c").upper())
        for key,box in self.qboxes.items():
            try:
                q[key] = int(self.qvars[key].get()) if key in self.qvars else box.current()
            except ValueError:
                raise ValueError("Preencha os campos numéricos.")
        return q

    def journal(self):
        if not self.apply():
            return
        quests = missoes.active(self.m.get)
        q = self.m.get(self.keys[0])
        if not q["kind"]:
            messagebox.showinfo("Prévia","Escolha o objetivo da etapa para ativá-la.")
            return
        index = sum(self.m.get(f"quest{n}")["kind"]!=0 for n in range(int(self.keys[0][5:])))
        win = tk.Toplevel(self.root)
        win.title("Diário do jogador")
        win.configure(bg=INK)
        for done in (False,True):
            texts = missoes.page(self.m.get,quests,index,done=done)
            tk.Label(win,text="\n".join(row.center(32) for row in texts),fg=GOLD if done else "white",
                     bg=INK,font=("Consolas",11),padx=16,pady=16).pack(side="left")

    def paint(self,e,erase):
        x,y = e.x//32,e.y//32
        if 0<=x<8 and 0<=y<8:
            if erase:
                self.rows[y] &= ~(128>>x)
            else:
                self.rows[y] |= 128>>x
            self.preview()

    def read(self):
        k = self.keys[0]
        if k.startswith(("floorplan","sprite","branch")):
            return {k:self.read_extra()}
        if k.startswith("map"):
            return {k:"".join(f"{j:03x}" for j in sorted(self.delta))}
        if self.group==9:
            return {k:self.read_mission()}
        if self.group==7:
            return {k:self.rows.hex()}
        if self.group==8:
            return {k:sum(var.get()<<s for s,var in self.vars.items())}
        try:
            changes = {key:int(var.get()) for key,var in self.vars.items()}
        except ValueError:
            raise ValueError("Digite um número inteiro.")
        if self.text:
            changes[k] = self.text.get("1.0","end-1c").upper()+("\n" if self.trailing else "")
        return changes

    def preview(self,*args):
        if self.loading or self.active is None:
            return
        self.pending = True
        try:
            changes = self.read()
            k = self.keys[0]
            self.pending = any(v!=self.m.get(key) for key,v in changes.items())
            info = "Alterações pendentes" if self.pending else ""
            if k.startswith("floorplan"):
                info="   •   ".join(f"{name} {len(self.extra[tag])}" for name,tag in [("Salas extras","rooms"),("Monstros","monsters"),("Itens","items")])
            elif k.startswith("sprite"):
                info=f"{len(self.extra)} blocos alterados"
            elif k.startswith("map"):
                info = f"{len(self.delta)} casas alteradas   •   Caminhos conectados"
            elif self.group==9:
                kind = changes[k]["kind"]
                self.qboxes["target"].config(state="readonly" if kind==1 else "disabled")
                self.qboxes["qty"].config(state="normal" if kind==1 else "disabled")
                info = ("Conta ao vencer. Resgate com Start." if kind==1 else
                        "Condições verificadas com Start." if kind else "Etapas desligadas são ignoradas.")
            elif k.startswith("target"):
                n = changes[k]
                self.weapon.config(text=self.m.get(f"dbe9.{n+4}") if 1<=n<=37 else "Regra desligada")
            elif k=="life":
                w = changes["weapon"]
                self.weapon.config(text=self.m.get(f"d1d1.{w-1}") if 1<=w<=24 else "")
            elif self.group==8:
                info = mods.color(changes[k])
                self.canvas.config(bg=info)
            elif self.canvas:
                self.canvas.delete("all")
                if self.group==7:
                    for y,b in enumerate(self.rows):
                        for x in range(8):
                            self.canvas.create_rectangle(x*32,y*32,x*32+32,y*32+32,outline="#3c5560",
                                fill=GOLD if b&(128>>x) else INK)
                else:
                    s = changes[k]
                    lines = s.split("\n")
                    key = k.split(".")[0]
                    width = self.m.width(k)
                    info = f"Linha mais longa   {max(map(len,lines))}/{width}"
                    if key in mods.BASE:
                        left = self.m.limit(key)-len(self.m.block(key))+len(self.m.get(k))-len(s)
                        info += f"     •     Espaço livre no bloco   {left}"
                    z = max(1,min(2,self.canvas.winfo_width()//(8*width)))
                    top = int(self.text.index("@0,0").split(".")[0])-1
                    for i,line in enumerate(lines[top:top+8]):
                        for j,ch in enumerate(line[:width]):
                            glyph = "glyph"+ch
                            if glyph not in self.m.defaults:
                                continue
                            for y,b in enumerate(bytes.fromhex(self.m.get(glyph))):
                                for x in range(8):
                                    if b&(128>>x):
                                        a,h = 6+z*(j*8+x),6+z*(i*8+y)
                                        self.canvas.create_rectangle(a,h,a+z,h+z,fill="#fff4d8",outline="")
            before = self.m.values.copy()
            try:
                self.m.update(changes)
            finally:
                self.m.values = before
            self.feedback.config(text=info,fg=BLUE)
        except ValueError as err:
            self.feedback.config(text=str(err),fg="#b83529")
        self.title()

    def apply(self):
        if self.active is None:
            return True
        try:
            before = self.m.values.copy()
            self.m.update(self.read())
            if before!=self.m.values:
                self.undo_stack.append((self.active,before))
                self.redo_stack.clear()
                self.refresh()
            return True
        except ValueError as err:
            messagebox.showwarning("Revise a entrada",str(err))
            return False

    def refresh(self):
        n = self.ids.index(self.active)
        self.list.delete(n)
        self.list.insert(n,self.caption(self.active))
        self.show(self.active)

    def reset(self):
        if self.active is None:
            return
        before = self.m.values.copy()
        try:
            self.m.update({k:self.m.defaults[k] for k in self.keys})
        except ValueError as err:
            messagebox.showwarning("Não foi possível restaurar",str(err))
            return
        if before!=self.m.values:
            self.undo_stack.append((self.active,before))
            self.redo_stack.clear()
        self.refresh()

    def history(self,redo=False):
        if self.pending:
            self.show(self.active)
            return
        src,dst = (self.redo_stack,self.undo_stack) if redo else (self.undo_stack,self.redo_stack)
        if src:
            i,v = src.pop()
            dst.append((i,self.m.values))
            self.active = None
            self.m.values = v
            self.switch(self.m.entries[i][0])
            self.show(i)

    def confirm(self):
        if self.active is not None:
            try:
                self.pending = any(v!=self.m.get(k) for k,v in self.read().items())
            except ValueError:
                self.pending = True
        if self.pending or self.m.values!=self.saved:
            ok = messagebox.askyesnocancel("Projeto alterado","Salvar o projeto antes de continuar?")
            return ok is False or (ok and self.save())
        return True

    def replace(self,path):
        self.active = None
        self.file = path
        self.saved = self.m.values.copy()
        self.undo_stack.clear()
        self.redo_stack.clear()
        self.switch(0)

    def new(self):
        if self.confirm():
            self.m.values = {}
            self.replace(None)

    def open(self):
        if self.confirm():
            name = filedialog.askopenfilename(initialdir=FOLDER if any(FOLDER.glob("*.flmod")) or not (HOME/"Exemplos").is_dir() else HOME/"Exemplos",filetypes=[("Projeto","*.flmod")])
            if name:
                try:
                    self.m.load(Path(name))
                    self.replace(Path(name))
                except (ValueError,OSError) as err:
                    messagebox.showerror("Erro ao abrir",str(err))

    def save(self,choose=False):
        if not self.apply():
            return False
        path = self.file
        if not path or choose:
            name = filedialog.asksaveasfilename(initialdir=FOLDER,defaultextension=".flmod",
                                               filetypes=[("Projeto","*.flmod")])
            if not name:
                return False
            path = Path(name)
        try:
            if path.suffix.lower()!=".flmod":
                raise ValueError("Salve o projeto com a extensão .flmod.")
            self.m.save(path)
            self.file = path
            self.saved = self.m.values.copy()
            self.title()
            return True
        except (ValueError,OSError) as err:
            messagebox.showerror("Erro ao salvar",str(err))
            return False

    def inspect_rom(self):
        if not self.apply():
            return
        name=filedialog.askopenfilename(initialdir=FOLDER,title="Conferir arquivo com o projeto aberto",
                                        filetypes=[("Mega Drive","*.bin *.md *.gen")])
        if name:
            try:
                path=Path(name)
                if path.stat().st_size>524288:
                    raise ValueError("Selecione uma ROM de 128, 256 ou 512 KiB.")
                messagebox.showinfo("Verificação",str(path)+"\n\n"+self.m.identify(path.read_bytes()))
            except (ValueError,OSError) as err:
                messagebox.showerror("Erro de leitura",str(err))

    def export(self):
        if not self.apply():
            return
        try:
            empty=self.m.build()==self.m.base
        except ValueError as err:
            messagebox.showerror("Confira o projeto",str(err))
            return
        if empty and not messagebox.askyesno(
                "Projeto sem mod","Este projeto gera só a tradução PT-BR. Para jogar o exemplo com missões, abra Exemplos/O-Sino-da-Torre.flmod.\n\nExportar somente a tradução?"):
            return
        name = filedialog.asksaveasfilename(initialdir=FOLDER,initialfile=(self.file.stem if self.file else "Aventura")+".bin",
                                            defaultextension=".bin",filetypes=[("ROM do Mega Drive","*.bin")])
        if not name:
            return
        try:
            path = Path(name)
            patch = path.with_suffix(".ips")
            if path.suffix.lower()!=".bin" or any(p.resolve() in
                    {original.resolve(),(HOME/"ROM/Fatal-Labyrinth-PTBR.bin").resolve(),
                     (HOME/"Patches/Fatal-Labyrinth-PTBR.ips").resolve()} for p in (path,patch)):
                raise ValueError("Escolha outro nome para o arquivo .bin.")
            if patch.exists() and not messagebox.askyesno("Substituir patch?",str(patch)):
                return
            info=self.m.write_export(path)
            messagebox.showinfo("Exportação conferida",f"Abra este arquivo no emulador\n{path}\n\n{info}\n\nO IPS separado serve para a ROM original em inglês.")
        except (ValueError,OSError) as err:
            messagebox.showerror("Erro na exportação",str(err))

    def close(self):
        if self.confirm():
            self.root.destroy()


def main():
    global original
    root = tk.Tk()
    root.withdraw()
    original = HOME/"ROM"/mods.c.source.name
    while True:
        try:
            FOLDER.mkdir(exist_ok=True)
            if original.is_file():
                model = mods.Mod(original.read_bytes())
                break
        except (ValueError,OSError) as err:
            messagebox.showerror("Não foi possível iniciar",str(err))
            if not FOLDER.is_dir():
                return
        name = filedialog.askopenfilename(title="Selecione a ROM original • USA, Europe • CRC32 5F0BD984",
                                           filetypes=[("Mega Drive","*.md *.bin *.gen"),("Todos","*.*")])
        if not name:
            return
        original = Path(name)
    app = Editor(root,model)
    if "--verificar" in sys.argv:
        for i in range(len(mods.GROUPS)):
            app.switch(i)
            root.update()
            assert app.group==i
        assert model.build()==model.base
        root.destroy()
        return
    root.deiconify()
    root.mainloop()


if __name__=="__main__":
    main()
