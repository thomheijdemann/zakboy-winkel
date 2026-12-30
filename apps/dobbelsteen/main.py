"""DOBBELSTENEN: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False; S = [6, 2, 4, 8, 10, 12, 20]
    def begin(self): self.n = self.data.setdefault("n", 2); self.s = self.data.setdefault("s", 0); self.v, self.t, self.h = [1] * self.n, 0, []
    def stap(self, dt, nieuw):
        if self.t > 0:
            self.t -= dt; self.v = [random.randint(1, self.S[self.s]) for _ in range(self.n)]
            if self.t <= 0: self.h = ([sum(self.v)] + self.h)[:8]; self.piep(300, .1, "ruis")
            return
        for k in nieuw:
            if k in ("links", "rechts"): self.n = klem(self.n + RICHT[k][0], 1, 6); self.data["n"] = self.n; self.v = [1] * self.n
            if k in ("op", "neer"): self.s = (self.s + RICHT[k][1]) % 7; self.data["s"] = self.s; self.v = [1] * self.n
            if k == "a": self.t = .6; self.piep(400, .5, "ruis", 200)
    def teken(self, d):
        s = self.S[self.s]; self.balk(d, None, "A gooien   < > aantal   op/neer soort   B weg"); d.mid(f"{self.n} {'munt' if s == 2 else 'steen' if self.n == 1 else 'stenen'}{'en' if s == 2 and self.n > 1 else ''}" + (f" met {s} kanten" if s != 2 else ""), 32, 12, LICHT); r = 3 if self.n > 3 else self.n
        for i, q in enumerate(self.v):
            x, y = 160 + (i % 3 - (r - 1) / 2) * 74, (92 if self.n > 3 else 118) + i // 3 * 72
            if self.t > 0: x += rnd() * 6 - 3; y += rnd() * 6 - 3
            if s == 6:
                d.blok(x - 28, y - 28, 56, 56, WIT)
                for a, b in {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, 1), (-1, 1), (1, -1)], 5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)], 6: [(-1, -1), (1, 1), (-1, 1), (1, -1), (-1, 0), (1, 0)]}[q]: d.rond(x + a * 15, y + b * 15, 5, ROOD if q == 1 else ZWART)
            elif s == 2: d.rond(x, y, 30, GEEL); d.rond(x, y, 25, ORANJE, 2); d.mid("KOP" if q == 1 else "MUNT", y - 7, 12, ZWART, x=x)
            else: n = {4: 3, 8: 4, 10: 5, 12: 6, 20: 8}[s]; d.vorm([(x + math.sin(j / n * 6.283) * 32, y - math.cos(j / n * 6.283) * 32) for j in range(n)], KLEUREN[self.s]); d.mid(str(q), y - 9, 17, WIT, x=x)
        d.mid(f"Samen {sum(self.v)}" if s != 2 else f"{self.v.count(1)} keer kop", 190, 16, GEEL); d.tekst("Hiervoor: " + "  ".join(map(str, self.h[1:])), 8, 212, 9, GRIJS) if len(self.h) > 1 and s != 2 else 0


start(App, id='dobbelsteen', naam='DOBBELSTENEN', kleur=(170, 60, 60), uitleg='Dobbelstenen kwijt? Gooi er een tot zes, met 4 tot 20 kanten. Of gooi een munt op.', knop='A = gooien, links/rechts = aantal, op/neer = soort')
