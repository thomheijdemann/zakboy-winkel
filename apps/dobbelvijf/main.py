"""DOBBELVIJF: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    V = ["Enen en tweeen", "Drieen en vieren", "Vijven en zessen", "Drie dezelfde", "Vier dezelfde", "Twee paar", "Straat van 4", "Straat van 5", "Vol huis", "Vijf dezelfde"]
    def begin(self): self.d, self.vast_, self.worp, self.pt, self.c, self.v, self.rol = [1, 2, 3, 4, 5], [0] * 5, 0, [None] * 10, 0, 0, 0; self.gooi()
    def gooi(self): self.d = [q if h else random.randint(1, 6) for q, h in zip(self.d, self.vast_)]; self.worp += 1; self.rol = .45; self.piep(200, .3, "ruis")
    def punt(self, i):
        q = self.d; s = sum(q); n = sorted((q.count(k) for k in set(q)), reverse=True); r = set(q)
        if i < 3: return sum(k for k in q if k in (i * 2 + 1, i * 2 + 2))
        if i in (3, 4): return s + (i - 3) * 10 if n[0] >= i else 0
        if i == 5: return 20 if len(n) > 1 and n[1] >= 2 or n[0] >= 4 else 0
        if i == 6: return 25 if any({k, k + 1, k + 2, k + 3} <= r for k in (1, 2, 3)) else 0
        if i == 7: return 35 if len(r) == 5 and max(r) - min(r) == 4 else 0
        if i == 8: return 30 if n[:2] == [3, 2] else 0
        return 50 if n[0] == 5 else 0
    def stap(self, dt, nieuw):
        self.rol -= dt
        if self.rol > 0: return
        for k in nieuw:
            if k in ("links", "rechts"): self.c = (self.c + RICHT[k][0]) % 5
            if k in ("op", "neer"): self.v = (self.v + RICHT[k][1]) % 10
            if k == "a": self.vast_[self.c] ^= 1; self.piep(400, .05, "sinus")
            if k == "x" and self.worp < 3: return self.gooi()
            if k == "y" and self.pt[self.v] is None:
                p = self.punt(self.v); self.pt[self.v] = p; self.score += p; self.piep(400 + p * 15, .2, "sinus", 900 if p else 100); self.boem(270, 40 + self.v * 18, GEEL, p // 2)
                if None not in self.pt: return self.af("ALLES VOL", self.score > 120)
                self.vast_, self.worp = [0] * 5, 0; self.v = next(i for i in range(10) if self.pt[i] is None); return self.gooi()
    def teken(self, d):
        d.vul((50, 34, 72))
        for i, q in enumerate(self.d):
            x, y = 10 + i % 3 * 46 + (i // 3) * 23, 50 + i // 3 * 52; q = random.randint(1, 6) if self.rol > 0 and not self.vast_[i] else q; d.blok(x, y, 40, 40, GEEL if self.vast_[i] else WIT); d.rand(x - 3, y - 3, 46, 46, ROOD, 3) if i == self.c else 0
            for a, b in {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, 1), (-1, 1), (1, -1)], 5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)], 6: [(-1, -1), (1, 1), (-1, 1), (1, -1), (-1, 0), (1, 0)]}[q]: d.rond(x + 20 + a * 11, y + 20 + b * 11, 3.6, ZWART)
        d.mid(f"Worp {self.worp} van 3", 28, 12, x=76); [d.tekst(t, 8, 162 + i * 15, 10, LICHT) for i, t in enumerate(["A = steen vasthouden", "X = opnieuw gooien" if self.worp < 3 else "Kies nu een vakje", "Y = punten opschrijven"])]
        for i, n in enumerate(self.V): y = 22 + i * 21; op = i == self.v; d.blok(156, y, 160, 20, WIT if op else DONKER); g = self.pt[i]; d.tekst(n, 161, y + 3, 10, ZWART if op else GRIJS if g is not None else WIT); d.tekst(str(self.punt(i) if g is None else g), 311, y + 2, 11, GROEN if g is None else ORANJE, lijn="rechts")
        self.teken_vonken(d); self.kop(d, "", f"Totaal {self.score}")


start(App, id='dobbelvijf', naam='DOBBELVIJF', kleur=(100, 60, 140), uitleg='Vijf dobbelstenen, drie worpen per beurt en tien vakjes. Slim kiezen geeft de meeste punten.', knop='Links/rechts = steen, A = vasthouden, X = gooien, op/neer = vakje, Y = opschrijven')
