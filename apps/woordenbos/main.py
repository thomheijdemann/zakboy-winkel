"""WOORDENBOS: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    laag, eenheid = True, " s"
    T = {"BOS": "BOOM EGEL TAK BLAD SPECHT VOS MOS HERT UIL BRAAM EIKEL PAD", "ZEE": "SCHIP GOLF VIS KRAB STRAND ANKER WALVIS ZEIL SCHELP HAAI ZOUT", "RUIMTE": "RAKET PLANEET MAAN STER KOMEET ZON MARS ROBOT HELM ASTRONAUT", "SPORT": "VOETBAL TENNIS JUDO SCHAATS HOCKEY ZWEMMEN DOEL BEKER RENNEN", "SCHOOL": "PEN JUF MEESTER REKENEN TAAL BORD GYM PAUZE TAS SCHRIFT", "MUZIEK": "GITAAR DRUM PIANO FLUIT ZANG BAND NOOT VIOOL RITME"}
    def begin(self):
        B, H = 13, 10
        while True:
            self.th = kies(list(self.T)); w = random.sample(self.T[self.th].split(), 7); self.v, self.w = {}, {}
            for q in sorted(w, key=len, reverse=True):
                for _ in range(300):
                    a, b = kies([(1, 0), (0, 1), (1, 1), (1, -1), (-1, 0), (0, -1)]); x, y = random.randrange(B), random.randrange(H); p = [(x + i * a, y + i * b) for i in range(len(q))]
                    if 0 <= p[-1][0] < B and 0 <= p[-1][1] < H and all(self.v.get(c, l) == l for c, l in zip(p, q)): self.v.update(zip(p, q)); self.w[q] = p; break
            if len(self.w) == 7: break
        for x in range(B):
            for y in range(H): self.v.setdefault((x, y), kies("AEIOUNRSTDLKGMBPVWH"))
        self.c, self.b, self.heb, self.t = [0, 0], None, [], 0.0
    def stap(self, dt, nieuw):
        self.t += dt
        for k in nieuw:
            self.loop(k, self.c, 13, 10); p = tuple(self.c)
            if k == "b": self.b = None
            if k == "a":
                if not self.b: self.b = p; self.piep(400, .05, "sinus"); continue
                g = next((q for q, r in self.w.items() if q not in self.heb and {r[0], r[-1]} == {self.b, p}), None); self.b = None
                if g: self.heb.append(g); self.piep(500, .25, "sinus", 1000); self.boem(p[0] * 17 + 14, p[1] * 20 + 34, GROEN, 12)
                else: self.piep(150, .1)
                if len(self.heb) == 7: self.score = int(self.t); return self.af("ALLES GEVONDEN", True)
    def teken(self, d):
        d.vul((34, 56, 40)); d.blok(4, 22, 225, 204, (230, 236, 210)); f = lambda p: (p[0] * 17 + 14, p[1] * 20 + 34)
        for i, q in enumerate(self.heb): d.lijn(*f(self.w[q][0]), *f(self.w[q][-1]), meng(KLEUREN[i % 8], WIT, .4), 13)
        if self.b: d.lijn(*f(self.b), *f(self.c), (250, 220, 110), 13); d.rond(*f(self.b), 8, GEEL)
        x, y = f(self.c); d.rand(x - 9, y - 10, 18, 20, ROOD, 2)
        for p, l in self.v.items(): x, y = f(p); d.mid(l, y - 8, 12, ZWART, x=x)
        d.tekst(self.th, 236, 26, 11, GEEL); [d.tekst(q, 236, 46 + i * 20, 9, GRIJS if q in self.heb else WIT) for i, q in enumerate(self.w)]; [d.blok(235, 52 + i * 20, 74, 1, GRIJS) for i, q in enumerate(self.w) if q in self.heb]; self.teken_vonken(d); self.kop(d, f"{len(self.heb)}/7", tijd(self.t))


start(App, id='woordenbos', naam='WOORDENBOS', kleur=(60, 130, 70), uitleg='Zeven woorden zitten verstopt tussen de letters: recht, schuin en soms achterstevoren. Vind ze allemaal!', knop='Pijltjes = lopen, A = begin, A = eind')
