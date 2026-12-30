"""PLOPPERS: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    standen = ("3 kleuren", "4 kleuren", "5 kleuren"); B, H = 14, 10
    def begin(self): self.v = [[random.randrange(3 + self.stand) for _ in range(self.H)] for _ in range(self.B)]; self.c = [7, 5]
    def at(self, p): return self.v[p[0]][p[1]] if 0 <= p[0] < len(self.v) and 0 <= p[1] < len(self.v[p[0]]) else None
    def groep(self, p):
        k = self.at(p)
        if k is None: return set()
        q, z = [p], {p}
        while q:
            x, y = q.pop()
            for a, b in RICHT.values():
                n = (x + a, y + b)
                if n not in z and self.at(n) == k: z.add(n); q.append(n)
        return z
    def stap(self, dt, nieuw):
        for k in nieuw:
            self.loop(k, self.c, self.B, self.H); p = (self.c[0], self.H - 1 - self.c[1])
            if k == "a":
                g = self.groep(p)
                if len(g) < 2: self.piep(140, .08); continue
                self.score += (len(g) - 1) ** 2; self.piep(300 + len(g) * 40, .15, "sinus", 900); [self.boem(x * 22 + 17, 34 + (9 - y) * 20, KLEUREN[self.v[x][y]], 3) for x, y in g]
                self.v = [r for r in ([q for y, q in enumerate(kol) if (x, y) not in g] for x, kol in enumerate(self.v)) if r]
                if not self.v: self.score += 200; return self.af("HELEMAAL LEEG!", True)
                if not any(self.at((x, y)) in (self.at((x + 1, y)), self.at((x, y + 1))) for x in range(len(self.v)) for y in range(len(self.v[x]))): return self.af(f"NOG {sum(map(len, self.v))} OVER", sum(map(len, self.v)) < 8)
    def teken(self, d):
        d.vul((52, 34, 56)); g = self.groep((self.c[0], self.H - 1 - self.c[1]))
        for x, r in enumerate(self.v):
            for y, k in enumerate(r):
                X, Y = x * 22 + 17, 34 + (9 - y) * 20; o = (x, y) in g and len(g) > 1; d.rond(X, Y, 10 if o else 9, meng(KLEUREN[k], WIT, .35) if o else KLEUREN[k]); d.rond(X - 3, Y - 3, 2, WIT)
        d.rand(self.c[0] * 22 + 6, 24 + self.c[1] * 20, 22, 21, WIT, 2); self.teken_vonken(d); self.kop(d, self.score, f"+{(len(g) - 1) ** 2}" if len(g) > 1 else "")


start(App, id='ploppers', naam='PLOPPERS', kleur=(220, 100, 160), uitleg='Plop groepen van dezelfde kleur. Hoe groter de groep, hoe meer punten. Krijg je het hele veld leeg?', knop='Pijltjes = kiezen, A = plop')
