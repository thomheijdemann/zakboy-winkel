"""ZANDBAK: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False; B, H = 80, 52; N = ["", "Zand", "Water", "Steen", "Plant", "Vuur", "Lava"]; K = [(20, 22, 30), (226, 190, 110), (60, 130, 230), (120, 120, 130), (70, 180, 80), (250, 130, 40), (220, 60, 30)]
    def begin(self): self.g = [[0] * self.B for _ in range(self.H)]; [self.g[self.H - 1].__setitem__(x, 3) for x in range(self.B)]; [self.g[34].__setitem__(x, 3) for x in range(20, 40)]; self.x, self.y, self.s = 40.0, 10.0, 1; self.laag_ = None; self.tel = 0
    def terug(self): return True
    def tik(self, dt, nieuw, vast=()):
        if "start" in nieuw: return self.stop()
        if "b" in nieuw: self.houd = set(vast); return self.stap(dt, nieuw)
        super().tik(dt, nieuw, vast)
    def stap(self, dt, nieuw):
        self.x = klem(self.x + self.dx * 42 * dt, 1, self.B - 2); self.y = klem(self.y + self.dy * 42 * dt, 1, self.H - 3); g = self.g; B, H = self.B, self.H
        for k in nieuw:
            if k == "x": self.s = self.s % 6 + 1
            if k == "y": self.begin(); return
        for w, s in (("a", self.s), ("b", 0)):
            if w in self.vast:
                for a in (-1, 0, 1):
                    for b in (-1, 0, 1):
                        x, y = int(self.x) + a, int(self.y) + b
                        if s == 0 or g[y][x] == 0 and (s == 3 or rnd() < .3): g[y][x] = s
        self.tel ^= 1; r = random.random
        for y in range(H - 2, -1, -1):
            rij, on = g[y], g[y + 1]
            if not any(rij): continue
            for x in (range(B) if self.tel else range(B - 1, -1, -1)):
                c = rij[x]
                if c == 0 or c == 3: continue
                o = on[x]
                if c == 1:
                    if o == 0 or o == 2: on[x] = 1; rij[x] = o
                    else:
                        q = x + (1 if r() < .5 else -1)
                        if 0 <= q < B and on[q] in (0, 2): rij[x] = on[q]; on[q] = 1
                elif c == 2 or c == 6:
                    if c == 6 and r() < .4: continue
                    if o == 0: on[x] = c; rij[x] = 0
                    elif c == 6 and o in (2, 4) or c == 2 and o == 6: on[x] = 3 if o != 4 else 5; rij[x] = 0 if c == 2 else 6 if o == 4 else 3
                    else:
                        q = x + (1 if r() < .5 else -1)
                        if 0 <= q < B:
                            if on[q] == 0: on[q] = c; rij[x] = 0
                            elif rij[q] == 0: rij[q] = c; rij[x] = 0
                            elif c == 6 and rij[q] == 4: rij[q] = 5
                elif c == 4:
                    if o == 0: on[x] = 4; rij[x] = 0; continue
                    if r() < .12:
                        a, b = random.randint(-1, 1), random.randint(-1, 1)
                        if 0 <= x + a < B and 0 <= y + b and g[y + b][x + a] == 2:
                            g[y + b][x + a] = 4
                            if y > 1 and rij[x] == 4 and g[y - 1][x] == 0 and r() < .6: g[y - 1][x] = 4
                elif c == 5:
                    for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                        if 0 <= x + a < B and 0 <= y + b < H:
                            n = g[y + b][x + a]
                            if n == 4 and r() < .3: g[y + b][x + a] = 5
                            elif n == 2: rij[x] = 0
                    if rij[x] == 5:
                        if r() < .13: rij[x] = 0
                        elif y and g[y - 1][x] == 0 and r() < .5: g[y - 1][x] = 5; rij[x] = 0
    def teken(self, d):
        if not self.laag_: self.laag_ = pygame.Surface((self.B, self.H))
        s = self.laag_; s.fill(self.K[0]); [s.set_at((x, y), self.K[c]) for y, r in enumerate(self.g) for x, c in enumerate(r) if c]; d.vul(self.K[0]); f = d.f; d.s.blit(pygame.transform.scale(s, (round(320 * f), round(208 * f))), d.p(0, 0)); d.rand(self.x * 4 - 5, self.y * 4 - 5, 14, 14, WIT, 1.5); d.blok(0, 208, 320, 32, ZWART); [(d.blok(6 + i * 52, 211, 48, 13, self.K[i + 1]), d.mid(self.N[i + 1], 211, 9, ZWART if i != 5 else WIT, x=30 + i * 52), d.rand(5 + i * 52, 210, 50, 15, WIT, 1.5) if i + 1 == self.s else 0) for i in range(6)]; d.tekst("A strooien   B gum   X soort   Y leeg   Start = weg", 6, 227, 9, LICHT)


start(App, id='zandbak', naam='ZANDBAK', kleur=(220, 180, 100), uitleg='Laat zand, water, vuur en zaadjes vallen. Alles reageert op elkaar: water laat planten groeien, vuur brandt ze weg.', knop='A = strooien, B = gum, X = soort, Y = leeg')
