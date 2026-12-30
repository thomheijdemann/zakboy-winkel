"""GANGEN 3D: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    laag, eenheid = True, " s"
    def begin(self):
        n = 13; self.n = n; v = {(1, 1)}; st = [(1, 1)]
        while st:
            x, y = st[-1]; o = [(a, b) for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2)) if 0 < x + a < n and 0 < y + b < n and (x + a, y + b) not in v]
            if o: a, b = kies(o); v |= {(x + a // 2, y + b // 2), (x + a, y + b)}; st.append((x + a, y + b))
            else: st.pop()
        for _ in range(9): p = (random.randint(2, n - 3), random.randint(2, n - 3)); v.add(p)
        self.v = v; self.x, self.y, self.h, self.t = 1.5, 1.5, .6, 0.0; w = [p for p in v if p[0] + p[1] > 7]; random.shuffle(w); self.ding = [[p[0] + .5, p[1] + .5, [GEEL, ROOD, BLAUW][i], 0] for i, p in enumerate(w[:3])]; self.uit = max(v, key=lambda p: p[0] + p[1]); self.txt, self.tt, self.gez = "Zoek 3 sleutels", 3, set()
    def stap(self, dt, nieuw):
        self.t += dt; self.tt -= dt; self.h += self.dx * 2.3 * dt; s = -self.dy * 2.1 * dt
        for a, b in ((math.cos(self.h) * s, 0), (0, math.sin(self.h) * s)):
            x, y = self.x + a, self.y + b
            if all((int(x + i), int(y + j)) in self.v for i in (-.2, .2) for j in (-.2, .2)): self.x, self.y = x, y
        self.gez.add((int(self.x), int(self.y)))
        for q in self.ding:
            if not q[3] and raakt(q[0], q[1], self.x, self.y, .5): q[3] = 1; self.piep(600, .3, "sinus", 1200); n = sum(1 for z in self.ding if not z[3]); self.txt, self.tt = f"Nog {n} sleutel{'s' if n != 1 else ''}" if n else "De uitgang is open!", 3
        if (int(self.x), int(self.y)) == self.uit:
            if all(q[3] for q in self.ding): self.score = int(self.t); self.af(f"ERUIT IN {tijd(self.t)}", True)
            elif self.tt < 0: self.txt, self.tt = "Op slot: je mist sleutels", 2
        self.score = 0 if self.modus == "spel" else self.score
    def teken(self, d):
        for i in range(6): d.blok(0, 18 + i * 19, 320, 19, meng((60, 80, 110), (24, 30, 44), i / 5)); d.blok(0, 129 + i * 19, 320, 19, meng((40, 36, 34), (110, 94, 76), i / 5))
        zb = []; B = 4
        for i in range(80):
            h = self.h + math.atan((i - 40) / 58); c, s = math.cos(h) or 1e-6, math.sin(h) or 1e-6; mx, my = int(self.x), int(self.y); dx, dy = abs(1 / c), abs(1 / s); sx, sy = (1 if c > 0 else -1), (1 if s > 0 else -1); ax = ((mx + 1 - self.x) if c > 0 else (self.x - mx)) * dx; ay = ((my + 1 - self.y) if s > 0 else (self.y - my)) * dy
            for _ in range(30):
                if ax < ay: a = ax; ax += dx; mx += sx; z = 0
                else: a = ay; ay += dy; my += sy; z = 1
                if (mx, my) not in self.v: break
            a = max(.05, a * math.cos(h - self.h)); zb.append(a); hg = min(222, 130 / a); u = ((self.y + a / math.cos(h - self.h) * s) if z == 0 else (self.x + a / math.cos(h - self.h) * c)) % 1; l = klem(1.15 - a * .13, .15, 1) * (.75 if z else 1); k = (90, 150, 160) if (mx + my) % 2 else (150, 110, 90); k = meng(ZWART, k, l * (.7 if u < .06 or u > .94 else 1)); d.blok(i * B, 129 - hg / 2, B, hg, k); d.blok(i * B, 129 - hg * .02, B, max(1, hg * .04), meng(k, ZWART, .3))
        dd = [(q[0], q[1], q[2], 0) for q in self.ding if not q[3]] + [(self.uit[0] + .5, self.uit[1] + .5, GROEN if all(q[3] for q in self.ding) else GRIJS, 1)]
        for x, y, k, s in sorted(dd, key=lambda q: -((q[0] - self.x) ** 2 + (q[1] - self.y) ** 2)):
            a = math.hypot(x - self.x, y - self.y); w = (math.atan2(y - self.y, x - self.x) - self.h + math.pi) % 6.283 - math.pi
            if abs(w) < 1 and a > .3:
                X = 160 + math.tan(w) * 232; z = a * math.cos(w)
                if zb[klem(int(X // B), 0, 79)] > z - .1 and 0 < X < 320: g = 130 / z; d.blok(X - g * .25, 129 - g * .4, g * .5, g * .9, k) if s else (d.rond(X, 129 + math.sin(self.t * 3) * g * .05, g * .12, k), d.blok(X - g * .03, 129 + g * .1, g * .06, g * .22, k), d.blok(X, 129 + g * .24, g * .1, g * .05, k))
        if "a" in self.vast: d.blok(97, 65, 126, 126, ZWART); [d.blok(100 + x * 9.3, 68 + y * 9.3, 9, 9, (90, 100, 110) if (x, y) in self.gez else (50, 54, 60)) for x, y in self.v]; d.rond(100 + self.x * 9.3, 68 + self.y * 9.3, 3, ROOD); d.lijn(100 + self.x * 9.3, 68 + self.y * 9.3, 100 + (self.x + math.cos(self.h)) * 9.3, 68 + (self.y + math.sin(self.h)) * 9.3, ROOD, 1.5)
        self.kop(d, tijd(self.t)); [d.blok(270 + i * 16, 4, 11, 11, q[2] if q[3] else ZWART) for i, q in enumerate(self.ding)]
        if self.tt > 0: d.mid(self.txt, 200, 14)


start(App, id='gangen', naam='GANGEN 3D', kleur=(60, 90, 100), uitleg='Loop in echt 3D door een doolhof. Zoek de drie sleutels en daarna de uitgang, zo snel als je kan.', knop='Op/neer = lopen, links/rechts = draaien, A = kaart')
