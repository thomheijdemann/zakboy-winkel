"""ZEESLAG: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    S = [5, 4, 3, 3, 2]
    def zet(self):
        uit, bezet = [], set()
        for n in self.S:
            while True:
                x, y, h = random.randrange(10), random.randrange(10), rnd() < .5; p = [(x + i * h, y + i * (not h)) for i in range(n)]
                if p[-1][0] < 10 and p[-1][1] < 10 and not any((a + i, b + j) in bezet for a, b in p for i in (-1, 0, 1) for j in (-1, 0, 1)): uit.append(p); bezet |= set(p); break
        return uit
    def begin(self): self.v = [self.zet(), self.zet()]; self.s = [set(), set()]; self.c, self.nu, self.w, self.txt = [4, 4], 0, 0, "Vuur!"
    def schot(self, i, p):
        self.s[i].add(p); b = next((q for q in self.v[1 - i] if p in q), None); X, Y = (110 + p[0] * 20 + 10, 30 + p[1] * 20 + 10) if i == 0 else (6 + p[0] * 9.6, 66 + p[1] * 9.6)
        if not b: self.boem(X, Y, CYAAN, 8); self.piep(500, .15, "ruis", 200); return False
        self.boem(X, Y, ORANJE, 20); self.piep(90, .35, "ruis"); weg = set(b) <= self.s[i]
        if weg: self.s[i] |= {(a + e, c + f) for a, c in b for e in (-1, 0, 1) for f in (-1, 0, 1) if 0 <= a + e < 10 and 0 <= c + f < 10}
        self.txt = ("Gezonken!" if weg else "Raak!") if i == 0 else ("Hij zonk een schip!" if weg else "Hij raakt jou!")
        if all(set(q) <= self.s[i] for q in self.v[1 - i]): self.score = max(0, 200 - len(self.s[0])) if i == 0 else 0; self.af("ZEE VEROVERD!" if i == 0 else "VLOOT GEZONKEN", i == 0)
        return True
    def stap(self, dt, nieuw):
        if self.nu == 1:
            self.w += dt
            if self.w < .8: return
            self.w = 0; s = self.s[1]; open_ = [p for q in self.v[0] if not set(q) <= s for p in q if p in s]; vrij = [(x, y) for x in range(10) for y in range(10) if (x, y) not in s]; o = [(a + e, b + f) for a, b in open_ for e, f in RICHT.values()]
            if len(open_) > 1: h = open_[0][1] == open_[1][1]; o = [p for p in o if (p[1] == open_[0][1]) == h and (h or p[0] == open_[0][0])] or o
            o = [p for p in o if p in vrij] or [p for p in vrij if (p[0] + p[1]) % 2] or vrij
            if not self.schot(1, kies(o)): self.nu = 0; self.txt = "Jij bent"
            return
        for k in nieuw:
            self.loop(k, self.c, 10, 10); p = tuple(self.c)
            if k == "a" and p not in self.s[0]:
                if not self.schot(0, p): self.nu, self.w, self.txt = 1, 0, "Mis. Hij is..."
                return
    def teken(self, d):
        d.vul((16, 40, 66))
        for i, (ox, oy, T) in enumerate(((110, 30, 20), (6, 66, 9.6))):
            d.blok(ox, oy, T * 10, T * 10, (40, 100, 160)); [d.blok(ox + j * T, oy, .7, T * 10, (60, 124, 184)) for j in range(1, 10)]; [d.blok(ox, oy + j * T, T * 10, .7, (60, 124, 184)) for j in range(1, 10)]
            for q in self.v[1 - i]:
                if i == 1 or set(q) <= self.s[0] or self.modus == "af": (a, b), (c, e) = q[0], q[-1]; d.blok(ox + a * T + T * .12, oy + b * T + T * .12, (c - a + .76) * T, (e - b + .76) * T, GRIJS)
            for p in self.s[i]: X, Y = ox + (p[0] + .5) * T, oy + (p[1] + .5) * T; r = any(p in q for q in self.v[1 - i]); d.rond(X, Y, T * .3 if r else T * .14, ROOD if r else WIT); d.rond(X, Y, T * .14, GEEL) if r else 0
        d.rand(110 + self.c[0] * 20, 30 + self.c[1] * 20, 20, 20, GEEL, 3) if self.nu == 0 else 0; d.tekst("JOUW VLOOT", 8, 50, 10, LICHT); d.tekst("Nog zoeken:", 8, 172, 9, GRIJS); [d.blok(8, 186 + i * 9, n * 9, 6, (60, 80, 100) if set(q) <= self.s[0] else ORANJE) for i, (n, q) in enumerate(zip(self.S, self.v[1]))]; self.teken_vonken(d); self.kop(d, self.txt, f"{len(self.s[0])} velden")


start(App, id='zeeslag', naam='ZEESLAG', kleur=(30, 80, 130), uitleg='Zoek de verstopte vloot van de case, voordat hij die van jou vindt. Raak? Dan mag je nog een keer!', knop='Pijltjes = richten, A = vuur')
