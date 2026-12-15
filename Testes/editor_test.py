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
        self.assertEqual(out[0xd4af:0xd4b5],b"\0RUBRO")
        self.assertEqual(out[0xd491],0)
        self.assertEqual(out[0xd55f],0)
        self.assertEqual(len(self.m.entries),412)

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

    def test_interface(self):
        import editor
        from unittest.mock import patch
        root = editor.tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        with patch.object(editor.messagebox,"showwarning",side_effect=AssertionError):
            app = editor.Editor(root,self.m)
            for group in range(9):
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
