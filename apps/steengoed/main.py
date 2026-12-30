"""STEENGOED: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    B, H, T = 8, 8, 26
    def begin(self):
        self.c, self.t, self.v, self.val, self.reeks = [3, 3], 60.0, [[0] * 8 for _ in range(8)], 0, 0
        for y in range(8):
            for x in range(8): self.v[y][x] = kies([k for k in range(6) if not (x > 1 and self.v[y][x - 1] == self.v[y][x - 2] == k) and not (y > 1 and self.v[y - 1][x] == self.v[y - 2][x] == k)])
        self.y = [[0.0] * 8 for _ in range(8)]
    def rij_(self):
        z = set(); v = self.v
        for y in range(8):
            for x in range(8):
                k = v[y][x]
                if k is None: continue
                if x < 6 and v[y][x + 1] == v[y][x + 2] == k: z |= {(x, y), (x + 1, y), (x + 2, y)}
                if y < 6 and v[y + 1][x] == v[y + 2][x] == k: z |= {(x, y), (x, y + 1), (x, y + 2)}
        return z
    def kan(self):
        v = self.v
        for y in range(8):
            for x in range(8):
                for a, b in ((1, 0), (0, 1)):
                    if x + a < 8 and y + b < 8:
                        v[y][x], v[y + b][x + a] = v[y + b][x + a], v[y][x]; r = self.rij_(); v[y][x], v[y + b][x + a] = v[y + b][x + a], v[y][x]
                        if r: return True
    def stap(self, dt, nieuw):
        self.t -= dt; vol = False
        for y in range(8):
            for x in range(8):
                if self.y[y][x] > 0: self.y[y][x] = max(0, self.y[y][x] - dt * 9); vol = True
        if vol: return
        z = self.rij_()
        if z:
            self.reeks += 1; self.score += len(z) * 10 * self.reeks; self.t = min(60, self.t + len(z) * .45); self.piep(400 + self.reeks * 120, .15, "sinus")
            for x, y in z: self.boem(56 + x * 26 + 13, 24 + y * 26 + 13, KLEUREN[self.v[y][x]], 4); self.v[y][x] = None
            for x in range(8):
                r = [(self.v[y][x], y) for y in range(8) if self.v[y][x] is not None]; g = 8 - len(r); n = [(random.randrange(6), i - g) for i in range(g)] + r
                for y, (k, oud) in enumerate(n): self.v[y][x] = k; self.y[y][x] = float(y - oud)
            return
        if self.reeks:
            self.reeks = 0
            if not self.kan(): random.shuffle(self.v); [random.shuffle(r) for r in self.v]
        if self.t <= 0: self.t = 0; return self.af("TIJD OM", True)
        for k in nieuw:
            if k in RICHT and "a" in self.vast:
                x, y = self.c; a, b = x + RICHT[k][0], y + RICHT[k][1]
                if 0 <= a < 8 and 0 <= b < 8:
                    v = self.v; v[y][x], v[b][a] = v[b][a], v[y][x]
                    if self.rij_(): self.c = [a, b]; self.piep(300, .06, "sinus")
                    else: v[y][x], v[b][a] = v[b][a], v[y][x]; self.piep(140, .08)
                return
            self.loop(k, self.c, 8, 8)
    def teken(self, d):
        d.vul((24, 40, 50))
        for y in range(8):
            for x in range(8):
                X, Y, k = 56 + x * 26, 24 + y * 26, self.v[y][x]; d.blok(X, Y, 25, 25, (34, 56, 68))
        for y in range(8):
            for x in range(8):
                X, Y, k = 69 + x * 26, 37 + (y - self.y[y][x]) * 26, self.v[y][x]
                if k is None or Y < 26: continue
                q, l = KLEUREN[k], meng(KLEUREN[k], WIT, .45)
                if k == 0: d.blok(X - 9, Y - 9, 18, 18, q)
                elif k == 1: d.rond(X, Y, 10, q)
                elif k == 2: d.vorm([(X, Y - 11), (X + 11, Y), (X, Y + 11), (X - 11, Y)], q)
                elif k == 3: d.vorm([(X, Y - 11), (X + 11, Y + 9), (X - 11, Y + 9)], q)
                elif k == 4: d.vorm([(X - 6, Y - 10), (X + 6, Y - 10), (X + 11, Y), (X + 6, Y + 10), (X - 6, Y + 10), (X - 11, Y)], q)
                else: d.blok(X - 4, Y - 10, 8, 20, q); d.blok(X - 10, Y - 4, 20, 8, q)
                d.blok(X - 3, Y - 4, 4, 4, l)
        d.blok(0, 0, 320, 24, (24, 40, 50)); d.rand(54 + self.c[0] * 26, 22 + self.c[1] * 26, 29, 29, GEEL if "a" in self.vast else WIT, 3); self.teken_vonken(d); self.kop(d, self.score, "", f"{self.reeks}x reeks!" if self.reeks > 1 else ""); d.blok(280, 24, 14, 208, ZWART); h = 208 * self.t / 60; d.blok(280, 232 - h, 14, h, ROOD if self.t < 12 else GROEN)


start(App, id='steengoed', naam='STEENGOED', kleur=(60, 150, 170), uitleg='Wissel twee stenen en maak rijen van drie of meer. Lange rijen geven meer tijd, en een vallende reeks geeft bonus!', knop='Pijltjes = kiezen, A vasthouden + pijltje = wisselen')
