"""Ferramentas visuais de salas, gráficos e escolhas."""
from copy import deepcopy
import tkinter as tk
from tkinter import ttk
import andares, mapas, sprites, rotas

BG="#f2f4f3"
INK="#172e39"
GOLD="#ffcc78"
TOOLS=("Sala","Monstro","Item","Borracha")
PALETTE=("#172e39","#16131c","#683934","#aa5342","#cb6f40","#faa66c","#ffdb8d","#ffefcd",
         "#463785","#6452b4","#5894da","#8cd5ff","#4ab982","#c7cec7","#ece9ec","#ffffff")


def note(parent,text):
    w=tk.Label(parent,text=text,font=("Segoe UI",10),bg=BG,fg=INK,anchor="w",justify="left",wraplength=450)
    w.pack(fill="x",pady=3)
    return w


class Panels:
    def panel(self,key,value):
        self.extra=deepcopy(value)
        self.field=key
        if key.startswith("floorplan"):
            self.floor_editor(int(key[9:]))
        elif key.startswith("sprite"):
            self.sprite_editor(int(key[6:]))
        else:
            self.route_editor(int(key[6:]))

    def read_extra(self):
        if self.field.startswith("branch"):
            return dict(left=self.opts[0].get().upper(),right=self.opts[1].get().upper(),
                        a=self.dests[self.links[0].current()],b=self.dests[self.links[1].current()])
        return deepcopy(self.extra)

    def route_editor(self,n):
        m=self.m
        self.dests=[0,*range(n+2,9),-1,-2,-3,-4]
        names=["Sequência normal"]+[f"Etapa {j}    {m.get(f'quest{j-1}')['title'] or '(desligada)'}"
                                      for j in range(n+2,9)]+[f"Final {i}    {m.get(f'final{i}')[:25].split(chr(10))[0]}" for i in range(1,5)]
        note(self.body,"Missão de origem   •   "+(m.get(f"quest{n}")["title"] or "Desligada"))
        self.opts=[]
        self.links=[]
        for i,(key,dest) in enumerate([("left","a"),("right","b")]):
            note(self.body,["Esquerda  •  primeira opção","Direita  •  segunda opção"][i])
            var=tk.StringVar(value=self.extra[key])
            self.opts.append(var)
            ttk.Entry(self.body,textvariable=var).pack(fill="x",pady=2)
            var.trace_add("write",self.preview)
            box=ttk.Combobox(self.body,state="readonly",values=names if not i else ["Sem escolha adicional"]+names[1:])
            box.pack(fill="x",pady=(2,10))
            box.current(self.dests.index(self.extra[dest]))
            box.bind("<<ComboboxSelected>>",self.preview)
            self.links.append(box)
        note(self.body,"Só um destino segue direto. Para oferecer uma escolha, dê nome às duas opções e escolha destinos diferentes. Edite os textos em Final 1 a Final 4 nesta lista.")

    def floor_editor(self,n):
        self.floor_num=n
        self.base_rooms=mapas.rooms(self.m.rom,n)
        self.corridors=mapas.paths(self.m.rawmaps,n)^mapas.check(self.base_rooms,self.m.get(f"map{n}"))
        self.allowed=sprites.creatures(self.m.rom,n)
        self.anchor=None
        bar=tk.Frame(self.body,bg=BG)
        bar.pack(fill="x",pady=3)
        self.tool=ttk.Combobox(bar,state="readonly",values=TOOLS,width=11)
        self.tool.pack(side="left")
        self.tool.current(0)
        self.tool.bind("<<ComboboxSelected>>",self.tool_change)
        self.pick=ttk.Combobox(bar,state="readonly",width=18)
        self.pick.pack(side="left",fill="x",expand=True,padx=5)
        ttk.Button(bar,text="Voltar",command=self.back_floor).pack(side="right")
        self.floor_history=[]
        self.tile=max(8,min(13,(self.root.winfo_height()-348)//32))
        self.board=tk.Canvas(self.body,width=32*self.tile,height=32*self.tile,bg=INK,highlightthickness=0)
        self.board.pack(pady=(5,0))
        self.board.bind("<Button-1>",self.begin_room)
        self.board.bind("<B1-Motion>",self.outline)
        self.board.bind("<ButtonRelease-1>",self.place)
        self.board.bind("<Button-3>",lambda e:self.place(e,True))
        self.board.bind("<Motion>",self.hover)
        self.position=note(self.body,"Azul • sala nova     Vermelho • monstro     Dourado • item")
        self.tool_change()
        self.board_refresh()

    def hover(self,e):
        c=e.x//self.tile+32*(e.y//self.tile)
        s=f"X {c%32:02}    Y {c//32:02}"
        for k in ("monsters","items"):
            for a,t in self.extra[k]:
                if a==c:
                    s+="    •    "+self.m.get(f"dbe9.{5+t}" if k=="monsters" else f"d1d1.{t-1}")
        self.position.config(text=s)

    def tool_change(self,event=None):
        i=self.tool.current()
        if i==1:
            values=[self.m.get(f"dbe9.{5+n}") for n in self.allowed]
        elif i==2:
            values=[f"{n+1:02}  {self.m.get(f'd1d1.{n}')}" for n in range(91)]
        else:
            values=["Arraste um retângulo" if not i else "Clique para remover"]
        self.pick.config(values=values,state="readonly" if i in (1,2) else "disabled")
        self.pick.current(0)

    def board_refresh(self):
        b,t=self.board,self.tile
        b.delete("all")
        for cells,fill in [(self.corridors,"#deddd3"),(self.base_rooms,"#348982")]+[(andares.area(r),"#528fd3") for r in self.extra["rooms"]]:
            for c in cells:
                x,y=c%32*t,c//32*t
                b.create_rectangle(x,y,x+t,y+t,fill=fill,outline="#24424c")
        for tag,fill in (("monsters","#ff674e"),("items",GOLD)):
            for c,_ in self.extra[tag]:
                x,y=c%32*t,c//32*t
                b.create_oval(x,y,x+t,y+t,fill=fill,outline="#030b1e")

    def begin_room(self,e):
        self.anchor=e.x//self.tile,e.y//self.tile

    def outline(self,e):
        if self.anchor and self.tool.current()==0:
            self.board.delete("rect")
            t=self.tile
            self.board.create_rectangle(self.anchor[0]*t,self.anchor[1]*t,e.x,e.y,outline=GOLD,width=2,tags="rect")

    def back_floor(self):
        if self.floor_history:
            self.extra=self.floor_history.pop()
            self.board_refresh()
            self.preview()

    def place(self,e,erase=False):
        x,y=e.x//self.tile,e.y//self.tile
        c=x+32*y
        mode=3 if erase else self.tool.current()
        result=deepcopy(self.extra)
        self.board.delete("rect")
        if mode==0 and self.anchor:
            u,v=self.anchor
            result["rooms"].append([min(x,u),min(y,v),1+abs(x-u),1+abs(y-v)])
        elif mode==3:
            for k in ("items","monsters","rooms"):
                old=len(result[k])
                result[k]=[a for a in result[k] if not (c in andares.area(a) if k=="rooms" else c==a[0])]
                if old!=len(result[k]):
                    break
        elif mode==1:
            result["monsters"].append([c,self.allowed[self.pick.current()]])
        elif mode==2:
            result["items"].append([c,self.pick.current()+1])
        self.anchor=None
        try:
            andares.check(self.m,self.floor_num,result)
        except ValueError as err:
            self.feedback.config(text=str(err),fg="#b83529")
            return
        self.floor_history.append(self.extra)
        self.extra=result
        self.board_refresh()
        self.preview()

    def sprite_editor(self,n):
        self.pixel_source=list(self.m.tiles.values())[n]
        self.current=0
        self.ink=5
        self.px=max(17,min(28,(self.root.winfo_height()-480)//8))
        self.gridview=tk.Canvas(self.body,height=164,width=288,highlightthickness=0,bg=INK)
        self.gridview.pack(pady=3)
        self.gridview.bind("<Button-1>",self.pick_sprite)
        controls=tk.Frame(self.body,bg=BG)
        controls.pack()
        size=self.px*8
        self.zoom=tk.Canvas(controls,width=size,height=size,bg=INK,highlightthickness=0)
        self.zoom.pack(side="left")
        for ev in ("<Button-1>","<B1-Motion>","<Button-3>","<B3-Motion>"):
            self.zoom.bind(ev,lambda e,off="3" in ev:self.draw_pixel(e,off))
        self.zoom.bind("<Button-2>",self.sample)
        side=tk.Frame(controls,bg=BG)
        side.pack(side="left",padx=8)
        self.swatches=tk.Canvas(side,width=120,height=120,bg=INK,highlightthickness=0)
        self.swatches.pack()
        self.swatches.bind("<Button-1>",self.ink_select)
        self.counter=note(side,"")
        ttk.Button(side,text="Repor bloco",command=self.clear_tile).pack()
        self.refresh_tiles()

    def ink_select(self,e):
        self.ink=min(15,e.y//30*4+e.x//30)
        self.redraw_pixel()

    def pixels(self,j):
        return self.extra.get(str(j),self.pixel_source[j*64:j*64+64])

    def refresh_tiles(self):
        self.gridview.delete("all")
        self.sheet=tk.PhotoImage(width=144,height=81)
        for j in range(len(self.pixel_source)//64):
            self.sheet_tile(j)
        self.display=self.sheet.zoom(2)
        self.gridview.create_image(0,0,image=self.display,anchor="nw")
        self.redraw_pixel()

    def sheet_tile(self,j):
        pixels=self.pixels(j)
        self.sheet.put(" ".join("{"+" ".join(PALETTE[int(c,16)] for c in pixels[y:y+8])+"}" for y in range(0,64,8)),to=(j%16*9,j//16*9))

    def pick_sprite(self,e):
        j=e.x//18+16*(e.y//18)
        if j<len(self.pixel_source)//64:
            self.current=j
            self.redraw_pixel()

    def redraw_pixel(self):
        self.gridview.delete("sel")
        x,y=self.current%16*18,self.current//16*18
        self.gridview.create_rectangle(x,y,x+16,y+16,outline=GOLD,tags="sel")
        self.counter.config(text=f"Bloco {self.current+1}   Cor {self.ink}")
        for canvas,pixels,cols,t,colors in [(self.zoom,self.pixels(self.current),8,self.px,False),
                                             (self.swatches,"0123456789abcdef",4,30,True)]:
            canvas.delete("all")
            for j,c in enumerate(pixels):
                x,y=j%cols*t,j//cols*t
                canvas.create_rectangle(x,y,x+t,y+t,fill=PALETTE[int(c,16)],outline="white" if colors and j==self.ink else "#34505a")
                if colors:
                    canvas.create_text(x+t//2,y+t//2,text=c.upper(),fill="white" if j in (0,1,2,3,8,9) else "black")

    def sample(self,e):
        self.ink=int(self.pixels(self.current)[e.x//self.px+8*(e.y//self.px)],16)
        self.redraw_pixel()

    def clear_tile(self):
        self.extra.pop(str(self.current),None)
        self.refresh_tiles()
        self.preview()

    def draw_pixel(self,e,off):
        x,y=e.x//self.px,e.y//self.px
        if not (0<=x<8 and 0<=y<8):
            return
        j=self.current
        v=list(self.pixels(j))
        v[x+8*y]=format(0 if off else self.ink,"x")
        self.extra[str(j)]="".join(v)
        if self.extra[str(j)]==self.pixel_source[64*j:64*j+64]:
            del self.extra[str(j)]
        self.sheet_tile(j)
        self.display=self.sheet.zoom(2)
        self.gridview.delete("all")
        self.gridview.create_image(0,0,image=self.display,anchor="nw")
        self.redraw_pixel()
        self.preview()
