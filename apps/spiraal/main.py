"""SPIRAALTEKENAAR: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False
    def begin(self): self.a, self.b, self.p, self.k, self.t, self.l = 60, 37, 30, 0, 0.0, []; self.laag_ = None
    def punt(self, t): r = self.a - self.b; s = 100 / (abs(r) + self.p + 1); return (160 + (r * math.cos(t) + self.p * math.cos(r / self.b * t)) * s, 112 + (r * math.sin(t) - self.p * math.sin(r / self.b * t)) * s)
    def stap(self, dt, nieuw):
        def nw(): self.t = 0; self.laag_ = None
        for k in nieuw:
            if k in ("links", "rechts"): self.b = klem(self.b + RICHT[k][0], 5, 58); nw()
            if k in ("op", "neer"): self.p = klem(self.p - RICHT[k][1] * 3, 3, 60); nw()
            if k in "lr": self.k = (self.k + (1 if k == "r" else -1)) % 8; nw() if k == "l" else nw()
            if k == "a": nw()
            if k == "x": self.b, self.p, self.k = random.randint(7, 55), random.randint(8, 55), random.randrange(8); nw()
    def teken(self, d):
        if not self.laag_ or self.laag_.get_size() != d.s.get_size(): self.laag_ = pygame.Surface(d.s.get_size()); self.laag_.fill((16, 14, 26)); self.t = 0
        e = D(self.laag_); e.f, e.ox, e.oy = d.f, d.ox, d.oy; eind = self.b / math.gcd(self.a, self.b) * 6.2832
        for _ in range(70):
            if self.t >= eind: break
            q = self.punt(self.t); self.t = min(eind, self.t + .05); c = (self.t / eind + self.k / 8) * 6.283; e.lijn(*q, *self.punt(self.t), tuple(int(150 + 105 * math.sin(c + i * 2.1)) for i in range(3)), 1.2)
        d.s.blit(self.laag_, (0, 0)); x, y = self.punt(self.t); d.rond(x, y, 3, WIT) if self.t < eind else 0; d.tekst(f"Tandwiel {self.b}   Pen {self.p}", 6, 4, 10, LICHT); d.mid("< > tandwiel   op/neer pen   L/R kleur   X verrassing   B weg", 227, 9, GRIJS)


start(App, id='spiraal', naam='SPIRAALTEKENAAR', kleur=(180, 80, 200), uitleg='Laat een pen in tandwielen ronddraaien en maak prachtige figuren. Elke instelling geeft iets anders.', knop='Pijltjes = tandwielen, A = tekenen, X = verrassing, L/R = kleur')
