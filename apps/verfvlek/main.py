"""VERFVLEK: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    K = [ROOD, BLAUW, GROEN, GEEL, PAARS, ORANJE]
    def begin(self): self.lev = 0; self.maak()
    def maak(self): self.lev += 1; self.n = min(16, 7 + self.lev); n = self.n; k = min(6, 3 + self.lev // 2); self.kn = k; self.v = [[random.randrange(k) for _ in range(n)] for _ in range(n)]; self.max = int(n * k / 3.1) + 3; self.z = 0; self.c = 0; self.nw = set()
    def vlek(self):
        k = self.v[0][0]; q, z = [(0, 0)], {(0, 0)}
        while q:
            x, y = q.pop()
            for a, b in RICHT.values():
                p = (x + a, y + b)
                if p not in z and 0 <= p[0] < self.n and 0 <= p[1] < self.n and self.v[p[1]][p[0]] == k: z.add(p); q.append(p)
        return z
    def stap(self, dt, nieuw):
        for k in nieuw:
            if k in ("links", "rechts"): self.c = (self.c + (1 if k == "rechts" else -1)) % self.kn
            if k == "a" and self.c != self.v[0][0]:
                z = self.vlek()
                for x, y in z: self.v[y][x] = self.c
                n = self.vlek(); self.z += 1; self.piep(250 + len(n) * 3, .15, "sinus"); T = 196 / self.n; [self.boem(62 + (x + .5) * T, 22 + (y + .5) * T, self.K[self.c], 1, 30) for x, y in list(n - z)[:40]]
                if len(n) == self.n ** 2: self.score += 10 + (self.max - self.z) * 5; self.piep(500, .4, "sinus", 1000); return self.maak()
                if self.z >= self.max: return self.af("VERF OP")
    def teken(self, d):
        d.vul((40, 38, 46)); T = 196 / self.n; [d.blok(62 + x * T, 22 + y * T, T, T, self.K[k]) for y, r in enumerate(self.v) for x, k in enumerate(r)]
        for i in range(self.kn): y = 40 + i * 30; d.blok(274, y, 34, 24, self.K[i]); d.rand(270, y - 4, 42, 32, WIT, 3) if i == self.c else 0
        d.tekst("Nog", 30, 80, 11, GRIJS, lijn="midden"); d.tekst(str(self.max - self.z), 30, 94, 26, WIT if self.max - self.z > 4 else ROOD, True, "midden"); self.teken_vonken(d); self.kop(d, f"Doek {self.lev}", f"Score {self.score}")


start(App, id='verfvlek', naam='VERFVLEK', kleur=(220, 80, 80), uitleg='Je verf begint linksboven. Kies steeds een kleur, dan groeit je vlek. Verf het hele doek voor je beurten op zijn!', knop='Links/rechts = kleur, A = verven')
