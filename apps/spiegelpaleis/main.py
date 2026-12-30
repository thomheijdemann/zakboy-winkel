"""SPIEGELPALEIS: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    B, H = 11, 8
    def begin(self): self.lev = 0; self.maak()
    def maak(self):
        self.lev += 1; n = min(9, 2 + self.lev)
        while True:
            self.y0 = random.randrange(self.H); x, y, r = -1, self.y0, (1, 0); sp, kr, gez = {}, [], set(); stap = random.randint(1, 3)
            for _ in range(200):
                x, y = x + r[0], y + r[1]
                if not (0 <= x < self.B and 0 <= y < self.H): break
                if (x, y) in gez: continue
                gez.add((x, y)); stap -= 1
                if stap <= 0 and len(sp) < n: s = kies([0, 1]); sp[(x, y)] = s; r = (-r[1], -r[0]) if s == 0 else (r[1], r[0]); stap = random.randint(2, 4)
                elif len(kr) < 1 + self.lev // 3 and len(sp) >= n * (len(kr) + 1) / (2 + self.lev // 3): kr.append((x, y))
            if len(sp) == n and len(kr) == 1 + self.lev // 3:
                self.sp, self.kr = sp, kr; self.straal()
                if set(kr) <= self.raak: break          # de straal kan een eerdere spiegel kruisen: dan klopt deze zaal niet
        self.kr = kr; vrij = [(a, b) for a in range(self.B) for b in range(self.H) if (a, b) not in gez]; random.shuffle(vrij); self.sp = {p: s for p, s in sp.items()}
        for p in vrij[:self.lev]: self.sp[p] = kies([0, 1])
        opl = dict(self.sp)
        while True:
            for p in self.sp: self.sp[p] = kies([0, 1])
            self.straal()
            if not set(self.kr) <= self.raak: break
        self.c = [0, self.y0]
    def straal(self):
        x, y, r = -1, self.y0, (1, 0); self.lijn_, self.raak, z = [(x, y)], set(), set()
        while (x, y, r) not in z:
            z.add((x, y, r)); x, y = x + r[0], y + r[1]; self.lijn_.append((x, y))
            if not (0 <= x < self.B and 0 <= y < self.H): break
            self.raak.add((x, y)); s = self.sp.get((x, y))
            if s is not None: r = (-r[1], -r[0]) if s == 0 else (r[1], r[0])
    def stap(self, dt, nieuw):
        for k in nieuw:
            self.loop(k, self.c, self.B, self.H); p = tuple(self.c)
            if k == "a" and p in self.sp:
                self.sp[p] ^= 1; self.straal(); self.piep(500 + 80 * len(self.raak & set(self.kr)), .07, "sinus")
                if set(self.kr) <= self.raak: self.score = self.lev; self.piep(500, .4, "sinus", 1100); [self.boem(a * 26 + 30, b * 26 + 36, CYAAN, 20) for a, b in self.kr]; return self.maak()
            if k == "x": return self.af("GESTOPT", True)
    def teken(self, d):
        d.vul((36, 22, 34)); f = lambda p: (p[0] * 26 + 30, p[1] * 26 + 36)
        for x in range(self.B):
            for y in range(self.H): X, Y = f((x, y)); d.blok(X - 12, Y - 12, 25, 25, (56, 36, 52))
        for a, b in zip(self.lijn_, self.lijn_[1:]): d.lijn(*f(a), *f(b), (150, 50, 60), 6); d.lijn(*f(a), *f(b), (255, 150, 130), 2)
        d.blok(0, f((0, self.y0))[1] - 8, 16, 16, ROOD)
        for p in self.kr: X, Y = f(p); k = CYAAN if p in self.raak else GRIJS; d.vorm([(X, Y - 11), (X + 8, Y - 2), (X, Y + 11), (X - 8, Y - 2)], k); d.vorm([(X, Y - 11), (X + 3, Y - 2), (X, Y + 11)], WIT)
        for p, s in self.sp.items(): X, Y = f(p); (d.lijn(X - 9, Y + 9, X + 9, Y - 9, LICHT, 4) if s == 0 else d.lijn(X - 9, Y - 9, X + 9, Y + 9, LICHT, 4))
        X, Y = f(self.c); d.rand(X - 14, Y - 14, 29, 29, GEEL, 2); self.teken_vonken(d); self.kop(d, f"Zaal {self.lev}", "X = stoppen")


start(App, id='spiegelpaleis', naam='SPIEGELPALEIS', kleur=(170, 60, 90), uitleg='Draai de spiegels en stuur de lichtstraal naar alle kristallen.', knop='Pijltjes = kiezen, A = spiegel draaien')
