"""LAMPENPLEIN: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self): self.lev = 0; self.maak()
    def maak(self):
        self.lev += 1; self.n = 3 if self.lev < 4 else 4 if self.lev < 9 else 5; self.c, self.z, self.a = [1, 1], 0, set()
        while not self.a:
            for p in random.sample([(x, y) for x in range(self.n) for y in range(self.n)], min(self.n ** 2, 1 + self.lev)): self.om(p)
        self.min = min(self.n ** 2, 1 + self.lev)
    def om(self, p): self.a ^= {q for q in [p] + [(p[0] + a, p[1] + b) for a, b in RICHT.values()] if 0 <= q[0] < self.n and 0 <= q[1] < self.n}
    def stap(self, dt, nieuw):
        for k in nieuw:
            self.loop(k, self.c, self.n, self.n)
            if k == "a":
                self.om(tuple(self.c)); self.z += 1; self.piep(300 + len(self.a) * 30, .1, "sinus")
                if not self.a: self.score += max(5, 30 - max(0, self.z - self.min) * 3); self.boem(160, 125, GEEL, 40); self.piep(500, .4, "sinus", 1000); self.maak(); return
            if k == "x": return self.af("GESTOPT", self.lev > 5)
    def teken(self, d):
        d.vul((22, 22, 44)); T = 184 / self.n; ox, oy = 68, 26
        for x in range(self.n):
            for y in range(self.n):
                X, Y = ox + x * T, oy + y * T; l = (x, y) in self.a; d.blok(X + 2, Y + 2, T - 4, T - 4, (70, 66, 96) if l else (40, 40, 66)); r = T * .28
                if l: d.rond(X + T / 2, Y + T / 2 - 2, r * 1.3, (120, 100, 70))
                d.rond(X + T / 2, Y + T / 2 - 2, r, GEEL if l else (64, 64, 90)); d.blok(X + T / 2 - r * .4, Y + T / 2 + r - 3, r * .8, r * .5, GRIJS)
                if [x, y] == self.c: d.rand(X, Y, T, T, WIT, 3)
        self.teken_vonken(d); self.kop(d, f"Plein {self.lev}", f"Score {self.score}", f"{self.z} keer gedrukt"); d.mid(f"Kan in {self.min} keer of minder      X = stoppen", 222, 10, GRIJS)


start(App, id='lampenplein', naam='LAMPENPLEIN', kleur=(60, 60, 130), uitleg='Druk op een lamp en ook de lampen ernaast klappen om. Krijg jij het hele plein donker?', knop='Pijltjes = kiezen, A = schakelen')
