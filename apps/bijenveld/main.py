"""BIJENVELD: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    laag, eenheid, standen = True, " s", ("12 bijen", "24 bijen", "38 bijen")
    B, H = 16, 10
    def begin(self): self.c, self.bij, self.open_, self.bloem, self.t, self.n = [8, 5], None, set(), set(), 0.0, [12, 24, 38][self.stand]
    def buur(self, p): return [(p[0] + a, p[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and 0 <= p[0] + a < self.B and 0 <= p[1] + b < self.H]
    def tel(self, p): return sum(q in self.bij for q in self.buur(p))
    def stap(self, dt, nieuw):
        if self.bij: self.t += dt
        for k in nieuw:
            self.loop(k, self.c, self.B, self.H); p = tuple(self.c)
            if k == "x" and p not in self.open_: self.bloem ^= {p}; self.piep(600, .05, "sinus")
            if k == "a" and p not in self.bloem:
                if self.bij is None: v = set(self.buur(p)) | {p}; self.bij = set(random.sample([(x, y) for x in range(self.B) for y in range(self.H) if (x, y) not in v], self.n))
                doe = [p] if p not in self.open_ else [q for q in self.buur(p) if q not in self.bloem] if sum(q in self.bloem for q in self.buur(p)) == self.tel(p) else []
                while doe:
                    q = doe.pop()
                    if q in self.open_ or q in self.bloem: continue
                    self.open_.add(q)
                    if q in self.bij: self.boem(q[0] * 20 + 10, q[1] * 20 + 35, GEEL, 40); self.score = 0; return self.af("BZZZ! WAKKER")
                    if not self.tel(q): doe += self.buur(q)
                self.piep(350, .05, "sinus")
                if len(self.open_) == self.B * self.H - self.n: self.score = int(self.t); return self.af("ALLE BIJEN SLAPEN", True)
    def teken(self, d):
        d.vul((94, 70, 30))
        for x in range(self.B):
            for y in range(self.H):
                p, X, Y = (x, y), x * 20, y * 20 + 25
                if p in self.open_:
                    d.blok(X, Y, 19, 19, (250, 232, 180)); n = self.tel(p)
                    if n and p not in self.bij: d.mid(str(n), Y + 2, 12, [BLAUW, (30, 130, 60), ROOD, PAARS, BRUIN, CYAAN, ZWART, ZWART][n - 1], x=X + 10)
                else: d.blok(X, Y, 19, 19, (232, 172, 44) if (x + y) % 2 else (222, 160, 36))
                if self.modus == "af" and self.bij and p in self.bij: d.blok(X + 5, Y + 6, 10, 8, ZWART); d.blok(X + 8, Y + 6, 3, 8, GEEL); d.blok(X + 6, Y + 2, 4, 4, WIT); d.blok(X + 11, Y + 2, 4, 4, WIT)
                elif p in self.bloem: [d.rond(X + 10 + math.cos(i * 1.257) * 4, Y + 9 + math.sin(i * 1.257) * 4, 3, ROZE) for i in range(5)]; d.rond(X + 10, Y + 9, 2, WIT)
        d.rand(self.c[0] * 20 - 1, self.c[1] * 20 + 24, 21, 21, WIT, 2); self.teken_vonken(d); self.kop(d, f"Bijen {self.n - len(self.bloem)}", tijd(self.t)); d.tekst("X = bloem op een bij    A op een cijfer = rest open", 6, 227, 9)


start(App, id='bijenveld', naam='BIJENVELD', kleur=(230, 170, 40), uitleg='Onder sommige tegels slaapt een bij. De cijfers vertellen hoeveel bijen ernaast zitten. Maak alles open, maar wek geen bij!', knop='A = openen, X = bloem neerzetten')
