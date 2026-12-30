"""SCHIJVENTOREN: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    laag, eenheid, standen = True, " zetten", ("3 schijven", "4 schijven", "5 schijven", "6 schijven", "7 schijven")
    def begin(self): self.n = 3 + self.stand; self.p = [list(range(self.n, 0, -1)), [], []]; self.c, self.h, self.z, self.van = 0, None, 0, 0
    def stap(self, dt, nieuw):
        for k in nieuw:
            if k in ("links", "rechts"): self.c = (self.c + (1 if k == "rechts" else -1)) % 3
            if k == "a":
                q = self.p[self.c]
                if self.h is None:
                    if q: self.h = q.pop(); self.van = self.c; self.piep(300 + self.h * 40, .08, "sinus")
                elif not q or q[-1] > self.h:
                    q.append(self.h); self.z += self.c != self.van; self.piep(200 + self.h * 30, .1, "ruis"); self.h = None
                    if len(self.p[2]) == self.n: self.score = self.z; return self.af("PERFECT!" if self.z == 2 ** self.n - 1 else "TOREN VERPLAATST", True)
                else: self.piep(130, .15)
    def teken(self, d):
        d.vul((60, 46, 50)); d.blok(10, 210, 300, 8, BRUIN)
        for i, q in enumerate(self.p):
            X = 62 + i * 98; d.blok(X - 3, 86, 6, 124, BRUIN)
            for j, s in enumerate(q): b = 24 + s * 9; d.blok(X - b / 2, 194 - j * 16, b, 15, KLEUREN[s - 1]); d.blok(X - b / 2, 194 - j * 16, b, 3, meng(KLEUREN[s - 1], WIT, .4))
            if i == self.c: d.vorm([(X - 7, 224), (X + 7, 224), (X, 216)], GEEL)
        X = 62 + self.c * 98
        if self.h: b = 24 + self.h * 9; d.blok(X - b / 2, 50, b, 15, KLEUREN[self.h - 1]); d.blok(X - 1, 28, 2, 22, LICHT); d.vorm([(X - 10, 28), (X + 10, 28), (X + 6, 36), (X - 6, 36)], LICHT)
        else: d.vorm([(X - 10, 28), (X + 10, 28), (X + 6, 40), (X - 6, 40)], LICHT)
        self.kop(d, f"{self.z} zetten", f"Kan in {2 ** self.n - 1}")


start(App, id='schijventoren', naam='SCHIJVENTOREN', kleur=(200, 120, 60), uitleg='Verplaats de hele toren naar rechts. Een voor een, en nooit een grote schijf op een kleine!', knop='Links/rechts = paal, A = pakken en neerzetten')
