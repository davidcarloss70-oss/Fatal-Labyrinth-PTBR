"""Testes do editor sem dependência de emulador."""
import sys
import tempfile
import unittest
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/"Ferramentas"))
import mods

def apply_ips(d,patch):
    assert patch.startswith(b"PATCH") and patch.endswith(b"EOF")
    out = bytearray(d)
    i = 5
    while i<len(patch)-3:
        a = int.from_bytes(patch[i:i+3],"big")
        n = int.from_bytes(patch[i+3:i+5],"big")
        assert n and a<=len(out) and i+5+n<=len(patch)-3
        out[a:a+n] = patch[i+5:i+5+n]
        i += 5+n
    assert i==len(patch)-3
    return bytes(out)


class TestMod(unittest.TestCase):
    def setUp(self):
        self.m = mods.Mod(mods.c.source.read_bytes())

    def test_original(self):
        out,patch = self.m.export()
        self.assertEqual(out,self.m.base)
        self.assertEqual(out,apply_ips(self.m.rom,patch))
        nomes=out[0x24000:0x24900].split(b"\0")
        self.assertEqual(nomes[22],b"MACHADO DE GUERRA")
        self.assertEqual(nomes[92:97],[b"EQUIPAR",b"USAR",b"JOGAR",b"LARGAR",b"VESTIR"])
        self.assertEqual(out[0x25000:0x25100].split(b"\0")[2],b"CAJADO AZUL")
        self.assertEqual(out[0xd491],0)
        self.assertEqual(out[0xd55f],0)
        self.assertEqual(len(self.m.entries),515)

    def test_projeto(self):
        self.m.load(root/"Exemplos/Torre-de-Gelo.flmod")
        out,patch = self.m.export()
        self.assertEqual(out,apply_ips(self.m.rom,patch))
        self.assertEqual(len(out),262144)
        self.assertEqual(mods.word(out,398),mods.c.checksum(out))
        self.assertEqual(out[0x4a8e:0x4a92],bytes.fromhex("01250125"))
        self.assertEqual(out[0x4a86:0x4a89],b"\x82\x02\x08")
        self.assertEqual(out[0x512e:0x5134],bytes.fromhex("4eb900028000"))
        self.assertEqual(mods.word(out,0xa128),1)
        self.assertEqual(mods.word(out,0xa172),4)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"teste.flmod"
            self.m.save(p)
            self.m.values.clear()
            self.m.load(p)
            self.assertEqual(self.m.build(),out)
            p.write_text('{"formato":"FatalLabyrinthMod/1","mudancas":{"999":1}}')
            with self.assertRaises(ValueError):
                self.m.load(p)
            self.assertEqual(self.m.build(),out)

    def test_limites(self):
        for k,v in [("d492.4","VESTIR"),("life",0),("weapon",25),("hp0",False),
                    ("level2",1),("color5",15),("target0",38),("glyphA","00"),
                    ("d1d1.0","|"),("dbe9.5","ABCDE!"*2),("page0","X"*29),
                    ("2c94.0","SEM QUEBRAS"),("d1d1.1","X"*14)]:
            with self.subTest(k=k),self.assertRaises(ValueError):
                self.m.update({k:v})
            self.assertFalse(self.m.values)

    def test_desenho(self):
        self.m.update({"glyphÁ":"ff"*8,"color3":0x6ec,"pause.0":"PAROU",
                       "page0":"Á","page1":"É","page2":"Í","page3":"Ó"})
        out = self.m.build()
        start = mods.letter("Á")
        self.assertEqual(out[start:start+8],b"\xff"*8)
        self.assertEqual(mods.word(out,0xfc6e),0x6ec)
        self.assertEqual(mods.word(out,0xb63e),0x802d+ord("A"))


    def test_diario(self):
        import missoes
        m = self.m
        m.load(root/"Exemplos/O-Sino-da-Torre.flmod")
        qs = missoes.active(m.get)
        self.assertEqual(len(qs),4)
        self.assertEqual(m.get("map0"),"0900b0")
        out,ips = m.export()
        self.assertEqual(out,apply_ips(m.rom,ips))
        self.assertEqual(out[0x3da4:0x3daa],bytes.fromhex("4eb9 0002a000"))
        self.assertEqual(out[0x27420:0x2743f],bytes(range(1,32)))
        self.assertEqual(out[0x26012],m.rawmaps[18]^128)
        self.assertEqual(out[0x26016],m.rawmaps[22]^128)
        self.assertIn("ASA",missoes.page(m.get,qs,0)[8])
        self.assertFalse(any(len(x)>32 for x in missoes.page(m.get,qs,0,done=True)))
        for v in [{"kind":1},{"gear":47},{"kind":4,"title":"TESTE"},
                  {"qty":0},{"floor":32},{"level":18},{"xp":1001},{"story":"A\n"*4}]:
            with self.assertRaises(ValueError):
                m.update({"quest0":dict(missoes.DEFAULT,**v)})

    def test_oito_etapas(self):
        import missoes
        m = self.m
        q = dict(missoes.DEFAULT,kind=1,title="X"*32,story="\n".join(["Ç"*32]*4),
                 floor=31,level=17,gear=46,qty=9,target=37,xp=1000,heal=1,power=9)
        m.update({f"quest{i}":q.copy() for i in range(8)})
        m.update({f"page{i}":"\n".join(["Á"*28]*8) for i in range(4)})
        m.update({"map0":"0900b0","fixed":1})
        out,ips = m.export()
        self.assertEqual(out,apply_ips(m.rom,ips))
        self.assertEqual(len(out),262144)
        self.assertEqual(mods.word(out,398),mods.c.checksum(out))

    def test_corredores(self):
        import mapas
        m = self.m
        for i in range(30):
            mapas.validate(m.rawmaps,i,mapas.rooms(m.rom,i),"")
        for delta in ("000","fff","041","035","fff000","x"):
            with self.assertRaises(ValueError):
                m.update({"map0":delta})
        self.assertEqual(m.build(),m.base)

    def test_exportacao_da_interface(self):
        import editor
        from unittest.mock import patch
        rootwin=editor.tk.Tk()
        rootwin.withdraw()
        self.addCleanup(rootwin.destroy)
        app=editor.Editor(rootwin,self.m)
        with patch.object(editor.messagebox,"askyesno",return_value=False) as warning:
            app.export()
            warning.assert_called_once()
        source=root/"Exemplos/O-Sino-da-Torre.flmod"
        with patch.object(editor.filedialog,"askopenfilename",return_value=str(source)):
            app.open()
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"Jogar.bin"
            with patch.object(editor,"original",mods.c.source,create=True), \
                 patch.object(editor.filedialog,"asksaveasfilename",return_value=str(path)), \
                 patch.object(editor.messagebox,"showinfo") as info:
                app.export()
                info.assert_called_once()
            out=path.read_bytes()
            self.assertIn(b"O SINO DA TORRE",out[0x150:0x180])
            self.assertEqual(out,apply_ips(self.m.rom,path.with_suffix(".ips").read_bytes()))
            self.assertIn("exatamente",self.m.identify(out))
            self.assertIn("sem mod",self.m.identify(self.m.base))
            self.assertIn("Checksum incorreto",self.m.identify(out[:-1]+b"\0"))
            self.m.load(root/"Exemplos/Torre-de-Gelo.flmod")
            self.assertIn("difere",self.m.identify(out))
            self.assertIn("Sem diário",self.m.identify(self.m.build()))

    def test_titulo_e_dialogos(self):
        m=self.m
        m.update({"modtitle":"A MISSÃO DO DRAGÃO 2"})
        out=m.build()
        self.assertEqual(out[0x27840],19)
        self.assertEqual(out[0x27841:0x27855],mods.encode(m.get("modtitle")))
        for bad in ["A"*21,"X\nY","   "]:
            with self.assertRaises(ValueError):
                m.update({"modtitle":bad})
        scenes=[k+".0" for k in mods.BASE if 0x2000<int(k,16)<0x6000]
        self.assertEqual(len(scenes),24)
        m.load(root/"Exemplos/Torre-de-Gelo.flmod")
        frost={k:m.get(k) for k in scenes}
        m.load(root/"Exemplos/O-Sino-da-Torre.flmod")
        for k in scenes:
            self.assertEqual(len({m.defaults[k],m.get(k),frost[k]}),3)

    def test_expansao(self):
        m=self.m
        m.load(root/"Exemplos/As-Duas-Chaves.flmod")
        out,ips=m.export()
        self.assertEqual(len(out),524288)
        self.assertEqual(out,apply_ips(m.rom,ips))
        self.assertEqual(mods.word(out,398),mods.c.checksum(out))
        self.assertEqual(int.from_bytes(out[420:424],"big"),len(out)-1)
        self.assertIn("abre o diário",m.identify(out))
        self.assertIn(mods.encode("A FONTE RENASCEU."),out[0x52080:0x52100])
        self.assertIn(mods.encode("O PORTÃO SE ABRIU."),out[0x52100:0x52180])
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"novo.flmod"
            m.save(p)
            m.load(p)
            self.assertEqual(m.build(),out)

    def test_sprites(self):
        import sprites
        for pixels in self.m.tiles.values():
            self.assertEqual(pixels,sprites.decode(sprites.encode(pixels),0))
        for v in [{"0":"a"*63},{"999":"b"*64},{"1":"x"*64}]:
            with self.assertRaises(ValueError):
                self.m.update({"sprite0":v})

    def test_salas(self):
        m=self.m
        m.update({"fixed":1})
        valid={"rooms":[[5,4,3,3]],"monsters":[[165,1]],"items":[[167,10]]}
        m.update({"floorplan0":valid})
        for change in [dict(rooms=[[0,0,2,2]]),dict(items=[[165,1]]),dict(monsters=[[165,33]]),
                       dict(rooms=[[1,2,2,2]]),dict(items=[[167,92]])]:
            with self.assertRaises(ValueError):
                m.update({"floorplan0":dict(valid,**change)})
        with self.assertRaises(ValueError):
            m.update({"fixed":0})
        self.assertEqual(m.get("floorplan0"),valid)

    def test_escolhas(self):
        import rotas
        m=self.m
        m.load(root/"Exemplos/As-Duas-Chaves.flmod")
        self.assertEqual(rotas.destination(m.get,3),32)
        self.assertEqual(rotas.destination(m.get,-2),162)
        for change in [dict(a=1),dict(a=2,b=2),dict(a=2,b=3)]:
            with self.assertRaises(ValueError):
                m.update({"branch0":dict(rotas.DEFAULT,**change)})
        m.update({"final2":""})
        with self.assertRaises(ValueError):
            m.build()

    def test_interface(self):
        import editor
        from unittest.mock import patch
        root = editor.tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        with patch.object(editor.messagebox,"showwarning",side_effect=AssertionError):
            app = editor.Editor(root,self.m)
            for group in range(len(mods.GROUPS)):
                app.switch(group)
                root.update()
                for i in app.ids:
                    app.show(i)
                    self.assertFalse(app.pending)
                    self.assertTrue(app.apply())
                root.update()
            app.switch(2)
            app.text.insert("end","S")
            app.apply()
            app.history()
            self.assertEqual(self.m.get("d1d1.0"),"FACA")
            app.history(True)
            self.assertEqual(self.m.get("d1d1.0"),"FACAS")


if __name__=="__main__":
    unittest.main()
