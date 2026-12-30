"""CALEIDOSCOOP: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False; S = [6, 8, 12, 4]
    def begin(self): self.x, self.y, self.vx, self.vy, self.s, self.k, self.t, self.auto, self.l, self.laag_ = 60.0, 20.0, 0.0, 0.0, 0, 0, 0.0, True, None, None
    def stap(self, dt, nieuw):
        self.t += dt; o = (self.x, self.y)
        for k in nieuw:
            if k == "a": self.k = (self.k + 1) % 8
            if k == "x": self.s = (self.s + 1) % 4; self.laag_ = None
            if k == "y": self.auto = not self.auto
            if k == "select": self.laag_ = None
        if self.auto and not self.dx and not self.dy: r = 58 + 42 * math.sin(self.t * .7); a = self.t * .9 + math.sin(self.t * .43) * 2; self.x, self.y = math.cos(a) * r, math.sin(a) * r
        else:
            self.vx += (self.dx * 90 - self.vx) * min(1, dt * 6); self.vy += (self.dy * 90 - self.vy) * min(1, dt * 6); self.x += self.vx * dt; self.y += self.vy * dt; r = math.hypot(self.x, self.y)
            if r > 100: self.x *= 100 / r; self.y *= 100 / r
        self.l = (o, (self.x, self.y)) if math.hypot(o[0] - self.x, o[1] - self.y) > .3 else None
    def teken(self, d):
        if not self.laag_ or self.laag_.get_size() != d.s.get_size(): self.laag_ = pygame.Surface(d.s.get_size()); self.laag_.fill((14, 10, 24)); self.w = 0
        self.w = getattr(self, "w", 0) + 1
        if self.w % 12 == 0: q = pygame.Surface(d.s.get_size()); q.fill((14, 10, 24)); q.set_alpha(9); self.laag_.blit(q, (0, 0))
        e = D(self.laag_); e.f, e.ox, e.oy = d.f, d.ox, d.oy; n = self.S[self.s]; K = meng(KLEUREN[self.k], tuple(int(128 + 127 * math.sin(self.t * .5 + i * 2.1)) for i in range(3)), .55)
        if self.l:
            for i in range(n):
                c, s = math.cos(i / n * 6.2832), math.sin(i / n * 6.2832)
                for sp in (1, -1): p = [(160 + a * c - b * sp * s, 112 + a * s + b * sp * c) for a, b in self.l]; e.lijn(*p[0], *p[1], K, 3); e.rond(*p[1], 1.5, K)
        d.s.blit(self.laag_, (0, 0)); d.rond(160 + self.x, 112 + self.y, 2.5, WIT); d.mid("A kleur   X spiegels   Y dromen   Select leeg   B weg", 227, 9, GRIJS)


start(App, id='caleidoscoop', naam='CALEIDOSCOOP', kleur=(200, 60, 190), uitleg='Een veeg wordt een ster. Beweeg en teken in spiegelbeeld, of laat hem vanzelf dromen.', knop='Pijltjes = tekenen, A = kleur, X = spiegels, Y = dromen aan of uit')
