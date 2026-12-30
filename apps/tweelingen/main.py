"""TWEELINGEN: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    standen, laag = ("Alleen", "Met z'n tweeen"), True
    def begin(self): self.k = [i // 2 for i in range(20)]; random.shuffle(self.k); self.c, self.op, self.weg, self.w, self.z, self.p, self.b = [0, 0], [], set(), 0, 0, [0, 0], 0
    def stap(self, dt, nieuw):
        if self.w > 0:
            self.w -= dt
            if self.w <= 0: self.op = []; self.b = 1 - self.b
            elif "a" in nieuw: self.w = .001
            return
        for k in nieuw:
            self.loop(k, self.c, 5, 4); i = self.c[1] * 5 + self.c[0]
            if k == "a" and i not in self.weg and i not in self.op:
                self.op.append(i); self.piep(400, .06, "sinus")
                if len(self.op) == 2:
                    self.z += 1; a, b = self.op
                    if self.k[a] == self.k[b]:
                        self.weg |= {a, b}; self.op = []; self.p[self.b] += 1; self.piep(600, .25, "sinus", 1200); self.boem(self.c[0] * 62 + 36, self.c[1] * 51 + 50, GEEL, 16)
                        if len(self.weg) == 20:
                            if self.stand: self.score = None; a, b = self.p; self.af("GELIJK" if a == b else f"SPELER {1 + (b > a)} WINT", True)
                            else: self.score = self.z; self.af(f"IN {self.z} BEURTEN", True)
                            return
                    else: self.w = 1.1
    def dier(self, d, x, y, n):
        k = [GRIJS, ORANJE, GROEN, ROZE, BRUIN, GEEL, BLAUW, PAARS, ROOD, CYAAN][n]; oor = n % 5
        if oor == 0: d.vorm([(x - 14, y - 4), (x - 12, y - 19), (x - 2, y - 10)], k); d.vorm([(x + 14, y - 4), (x + 12, y - 19), (x + 2, y - 10)], k)
        if oor == 1: d.rond(x - 11, y - 11, 6, k); d.rond(x + 11, y - 11, 6, k)
        if oor == 2: d.rond(x - 7, y - 12, 6, k); d.rond(x + 7, y - 12, 6, k); d.rond(x - 7, y - 13, 3, WIT); d.rond(x + 7, y - 13, 3, WIT)
        if oor == 3: d.blok(x - 9, y - 21, 6, 16, k); d.blok(x + 3, y - 21, 6, 16, k)
        if oor == 4: d.blok(x - 18, y - 7, 7, 14, meng(k, ZWART, .3)); d.blok(x + 11, y - 7, 7, 14, meng(k, ZWART, .3))
        d.rond(x, y, 14, k)
        if oor != 2: d.rond(x - 5, y - 3, 2, ZWART); d.rond(x + 5, y - 3, 2, ZWART)
        else: d.blok(x - 8, y - 14, 2, 3, ZWART); d.blok(x + 6, y - 14, 2, 3, ZWART)
        if n < 5: d.blok(x - 3, y + 2, 6, 4, ZWART)
        else: d.blok(x - 6, y + 4, 12, 2, ZWART); d.blok(x - 3, y + 6, 6, 3, ROZE)
    def teken(self, d):
        d.vul((70, 34, 54))
        for i, n in enumerate(self.k):
            x, y = i % 5 * 62 + 8, i // 5 * 51 + 26
            if i in self.weg: d.rand(x, y, 56, 47, (100, 56, 78), 1); continue
            op = i in self.op; d.blok(x, y, 56, 47, WIT if op else (200, 90, 130)); (self.dier(d, x + 28, y + 27, n) if op else [d.blok(x + 8 + a * 14, y + 8 + b * 12, 6, 6, (226, 130, 164)) for a in range(3) for b in range(3)])
        d.rand(self.c[0] * 62 + 5, self.c[1] * 51 + 23, 62, 53, GEEL, 3); self.teken_vonken(d); self.kop(d, f"Speler 1: {self.p[0]}" if self.stand else f"{len(self.weg) // 2}/10 paren", f"Speler 2: {self.p[1]}" if self.stand else f"{self.z} beurten", f"Speler {self.b + 1} is" if self.stand else "")


start(App, id='tweelingen', naam='TWEELINGEN', kleur=(200, 90, 130), uitleg="Draai twee kaarten om en zoek dezelfde diertjes. Alleen op snelheid, of met z'n tweeen om de beurt.", knop='Pijltjes = kiezen, A = omdraaien')
