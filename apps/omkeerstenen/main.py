"""DAG EN NACHT: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    score = None; standen = ("Makkelijk", "Lastig", "Met z'n tweeen")
    G = [120, -20, 20, 5, 5, 20, -20, 120, -20, -40, -5, -5, -5, -5, -40, -20, 20, -5, 15, 3, 3, 15, -5, 20, 5, -5, 3, 3, 3, 3, -5, 5]
    def begin(self): self.v = {(3, 3): 2, (4, 4): 2, (3, 4): 1, (4, 3): 1}; self.c, self.nu, self.w, self.om, self.txt = [2, 3], 1, 0, {}, ""; self.score = None
    def slag(self, v, p, s):
        if p in v: return []
        uit = []
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                r, q = [], (p[0] + a, p[1] + b)
                while (a or b) and v.get(q) == 3 - s: r.append(q); q = (q[0] + a, q[1] + b)
                if r and v.get(q) == s: uit += r
        return uit
    def mag(self, v, s): return {p: r for p in ((x, y) for x in range(8) for y in range(8)) for r in [self.slag(v, p, s)] if r}
    def zet(self, p):
        r = self.slag(self.v, p, self.nu); self.v[p] = self.nu; self.om = {q: .4 for q in r}
        for q in r: self.v[q] = self.nu
        self.piep(300 + len(r) * 50, .15, "snaar"); self.nu, self.w, self.txt = 3 - self.nu, 0, ""
        if not self.mag(self.v, self.nu):
            self.nu = 3 - self.nu; self.txt = "Passen!"
            if not self.mag(self.v, self.nu): a, b = [list(self.v.values()).count(s) for s in (1, 2)]; return self.af(f"{a} - {b}  " + ("GELIJK" if a == b else ("GEWONNEN" if a > b else "VERLOREN") if self.stand < 2 else "ZON WINT" if a > b else "MAAN WINT"), a >= b or self.stand == 2)
    def stap(self, dt, nieuw):
        self.om = {p: t - dt for p, t in self.om.items() if t > dt}
        if self.nu == 2 and self.stand < 2:
            self.w += dt
            if self.w > .8:
                def w(p):
                    g = self.G[min(p[1], 7 - p[1]) * 8 + p[0]]; n = dict(self.v); n.update({q: 2 for q in self.slag(self.v, p, 2) + [p]}); m = self.mag(n, 1); return g - 4 * len(m) - max([self.G[min(q[1], 7 - q[1]) * 8 + q[0]] for q in m], default=-60) * .8
                m = self.mag(self.v, 2); self.zet(max(m, key=w) if self.stand else max(m, key=lambda p: len(m[p]) + rnd() * 3))
            return
        for k in nieuw:
            self.loop(k, self.c, 8, 8)
            if k == "a": p = tuple(self.c); return self.zet(p) if self.slag(self.v, p, self.nu) else self.piep(130, .1)
    def teken(self, d):
        d.vul((30, 50, 60)); T, ox, oy = 26, 56, 24; m = self.mag(self.v, self.nu) if self.nu == 1 or self.stand == 2 else {}
        for x in range(8):
            for y in range(8):
                X, Y = ox + x * T, oy + y * T; d.blok(X, Y, T - 1, T - 1, (60, 120, 130)); s = self.v.get((x, y))
                if s:
                    f = abs(1 - self.om.get((x, y), 0) * 5) if (x, y) in self.om else 1; r = 10 * min(1, f) + 1; d.rond(X + 12.5, Y + 12.5, r, GEEL if s == 1 else (44, 50, 90))
                    if f >= 1: d.rond(X + 12.5, Y + 12.5, 5, ORANJE) if s == 1 else (d.rond(X + 12.5, Y + 12.5, 6, LICHT), d.rond(X + 15.5, Y + 11, 5, (44, 50, 90)))
                elif (x, y) in m: d.rond(X + 12.5, Y + 12.5, 3, WIT)
        d.rand(ox + self.c[0] * T - 1, oy + self.c[1] * T - 1, T + 1, T + 1, ROOD, 3); a, b = [list(self.v.values()).count(s) for s in (1, 2)]; self.kop(d, f"Zon {a}", f"Maan {b}", self.txt or ["", "Zon is", "Maan is"][self.nu])


start(App, id='omkeerstenen', naam='DAG EN NACHT', kleur=(60, 120, 140), uitleg='Sluit de stenen van de ander in en ze worden van jou: zon tegen maan. Wie heeft aan het eind de meeste?', knop='Pijltjes = kiezen, A = zetten')
