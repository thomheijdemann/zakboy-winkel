"""KLUISKRAKER: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    standen = ("4 cijfers, 1-6", "4 cijfers, 0-9", "5 cijfers, 0-9")
    def begin(self): self.n = 5 if self.stand == 2 else 4; self.lo, self.hi = (1, 6) if self.stand == 0 else (0, 9); self.g = [random.randint(self.lo, self.hi) for _ in range(self.n)]; self.k, self.c, self.p, self.draai = [self.lo] * self.n, 0, [], 0
    def stap(self, dt, nieuw):
        self.draai *= 1 - min(1, dt * 6)
        for k in nieuw:
            if k in ("links", "rechts"): self.c = (self.c + (1 if k == "rechts" else -1)) % self.n
            if k in ("op", "neer"): s = 1 if k == "op" else -1; self.k[self.c] = (self.k[self.c] - self.lo + s) % (self.hi - self.lo + 1) + self.lo; self.draai += s; self.piep(900, .02)
            if k == "a":
                goed = sum(a == b for a, b in zip(self.k, self.g)); mee = sum(min(self.k.count(i), self.g.count(i)) for i in range(10)) - goed; self.p.append((self.k[:], goed, mee)); self.piep(200, .15, "ruis")
                if goed == self.n: self.score = (11 - len(self.p)) * 10 * (self.stand + 1); self.boem(240, 120, GEEL, 60); return self.af("KLUIS OPEN!", True)
                if len(self.p) >= 10: return self.af("ALARM! " + "".join(map(str, self.g)))
    def teken(self, d):
        d.vul((56, 58, 66)); d.blok(168, 26, 144, 180, (90, 92, 104)); d.rand(168, 26, 144, 180, (130, 134, 148), 4); d.rond(240, 82, 38, (60, 62, 72)); d.rond(240, 82, 30, LICHT); h = self.draai + self.k[self.c] * .628
        for i in range(10): d.lijn(240 + math.cos(i * .628 + h) * 24, 82 + math.sin(i * .628 + h) * 24, 240 + math.cos(i * .628 + h) * 30, 82 + math.sin(i * .628 + h) * 30, ZWART, 2)
        d.rond(240, 82, 9, ROOD); T = 128 / self.n
        for i, n in enumerate(self.k): X = 176 + i * T; d.blok(X + 2, 140, T - 4, 36, WIT if i == self.c else ZWART); d.mid(str(n), 146, 20, ZWART if i == self.c else GEEL, True, X + T / 2)
        d.mid("A = proberen", 184, 10, LICHT, x=240)
        for i, (k, g, m) in enumerate(self.p): y = 26 + i * 20; d.blok(6, y, 154, 18, DONKER); d.tekst(" ".join(map(str, k)), 12, y + 1, 12); [d.rond(104 + j * 11, y + 9, 4, GROEN if j < g else GEEL) for j in range(g + m)]
        self.teken_vonken(d); self.kop(d, f"Poging {min(10, len(self.p) + 1)}/10", f"Groen = goed   Geel = andere plek")


start(App, id='kluiskraker', naam='KLUISKRAKER', kleur=(110, 110, 120), uitleg='Kraak de kluis! Na elke poging zie je hoeveel cijfers goed staan (groen) en hoeveel wel meedoen maar verkeerd staan (geel).', knop='Pijltjes = cijfers, A = proberen')
