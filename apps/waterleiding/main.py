"""WATERLEIDING: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    laag, eenheid, standen = True, " s", ("5 x 5", "7 x 6", "9 x 7")
    def begin(self):
        self.b, self.h = [(5, 5), (7, 6), (9, 7)][self.stand]; self.v = {(x, y): set() for x in range(self.b) for y in range(self.h)}; self.bron = (self.b // 2, self.h // 2); R = [(0, -1), (1, 0), (0, 1), (-1, 0)]; self.R = R; z = {self.bron}; rand_ = [self.bron]
        while len(z) < self.b * self.h:
            p = kies(rand_); o = [i for i, (a, b) in enumerate(R) if (p[0] + a, p[1] + b) in self.v and (p[0] + a, p[1] + b) not in z]
            if not o or len(self.v[p]) > 2: rand_.remove(p) if len(rand_) > 1 else 0; rand_ = rand_ if any((q[0] + a, q[1] + b) in self.v and (q[0] + a, q[1] + b) not in z and len(self.v[q]) < 3 for q in rand_ for a, b in R) else list(z); 
            if not o: continue
            i = kies(o); q = (p[0] + R[i][0], p[1] + R[i][1]); self.v[p].add(i); self.v[q].add((i + 2) % 4); z.add(q); rand_.append(q)
        for p in self.v: n = random.randrange(4); self.v[p] = {(i + n) % 4 for i in self.v[p]}
        self.c, self.t = [0, 0], 0.0; self.nat = self.stroom()
    def stroom(self):
        q, z = [self.bron], {self.bron}
        while q:
            p = q.pop()
            for i in self.v[p]:
                n = (p[0] + self.R[i][0], p[1] + self.R[i][1])
                if n in self.v and n not in z and (i + 2) % 4 in self.v[n]: z.add(n); q.append(n)
        return z
    def stap(self, dt, nieuw):
        self.t += dt
        for k in nieuw:
            self.loop(k, self.c, self.b, self.h); p = tuple(self.c)
            if k in "ab" and k: s = 1 if k == "a" else 3; self.v[p] = {(i + s) % 4 for i in self.v[p]}; o = len(self.nat); self.nat = self.stroom(); self.piep(300 if len(self.nat) <= o else 600, .07, "sinus")
        if len(self.nat) == len(self.v): self.score = int(self.t); self.af("HET STROOMT!", True)
    def teken(self, d):
        d.vul((34, 40, 48)); T = min(300 // self.b, 210 // self.h); ox, oy = 160 - self.b * T / 2, 128 - self.h * T / 2
        for (x, y), s in self.v.items():
            X, Y = ox + x * T, oy + y * T; d.blok(X + 1, Y + 1, T - 2, T - 2, (50, 58, 68)); k = (70, 170, 240) if (x, y) in self.nat else GRIJS; m, w = T / 2, T * .24; cx, cy = X + m, Y + m
            for i in s: a, b = self.R[i]; d.blok(cx - w / 2 + (min(0, a) * m), cy - w / 2 + (min(0, b) * m), w + abs(a) * (m - w / 2) + (w / 2 - w / 2), w if a else w + m - w / 2, k) if 0 else d.lijn(cx, cy, cx + a * (m - 1), cy + b * (m - 1), k, w)
            d.rond(cx, cy, w * .62, k)
            if (x, y) == self.bron: d.rond(cx, cy, T * .32, ROOD); d.rond(cx, cy, T * .16, WIT)
            elif len(s) == 1: d.rond(cx, cy, T * .26, k); d.rond(cx, cy, T * .15, WIT if (x, y) in self.nat else DONKER)
        d.rand(ox + self.c[0] * T, oy + self.c[1] * T, T, T, GEEL, 2); self.kop(d, f"{len(self.nat)}/{len(self.v)}", tijd(self.t))


start(App, id='waterleiding', naam='WATERLEIDING', kleur=(50, 120, 200), uitleg='Draai de buizen zodat het water uit de kraan bij alle kranen komt. Alles moet vast zitten!', knop='Pijltjes = kiezen, A = rechtsom, B = linksom')
