"""KANONDUEL: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    standen = ("Tegen de case", "Met z'n tweeen")
    def begin(self): self.p = [0, 0]; self.veld()
    def veld(self):
        a, b, c = rnd() * 6, rnd() * 6, random.randint(20, 60); self.g = [170 - math.exp(-((x - 160) / 60) ** 2) * c + math.sin(x * .03 + a) * 16 + math.sin(x * .07 + b) * 8 for x in range(321)]; self.kx = [random.randint(20, 60), random.randint(260, 300)]; self.hp = [3, 3]; self.h, self.k = [50.0, 50.0], [60.0, 60.0]; self.nu = sum(self.p) % 2; self.wind = random.randint(-30, 30); self.bal, self.w, self.leer = None, 0, [0, 0]; self.spoor = []
    def ky(self, i): return self.g[self.kx[i]] - 6
    def schiet(self): i = self.nu; h = math.radians(self.h[i]); v = 60 + self.k[i] * 2; s = 1 if i == 0 else -1; self.bal = [self.kx[i] + s * 12, self.ky(i) - 10, math.cos(h) * v * s, -math.sin(h) * v]; self.spoor = []; self.piep(120, .3, "ruis")
    def stap(self, dt, nieuw):
        i = self.nu
        if self.bal:
            b = self.bal
            for _ in range(3):
                q = dt / 2; b[2] += self.wind * q; b[3] += 130 * q; b[0] += b[2] * q; b[1] += b[3] * q; self.spoor.append((b[0], b[1])); x = int(b[0])
                if x < -60 or x > 380: return self.klaar_(b[0])
                j = next((j for j in (0, 1) if raakt(b[0], b[1], self.kx[j], self.ky(j) - 3, 12)), None)
                if j is not None or 0 <= x <= 320 and b[1] > self.g[x]:
                    self.boem(b[0], b[1], ORANJE, 30); self.piep(70, .5, "ruis")
                    for z in range(max(0, x - 18), min(321, x + 19)): self.g[z] = min(236, self.g[z] + math.sqrt(max(0, 324 - (z - x) ** 2)) * .8)
                    for j in (0, 1):
                        if raakt(b[0], b[1], self.kx[j], self.ky(j) - 3, 20): self.hp[j] -= 1 + raakt(b[0], b[1], self.kx[j], self.ky(j) - 3, 11)
                    return self.klaar_(b[0])
            return
        if i == 1 and self.stand == 0:
            self.w += dt
            if self.w > .8:
                if not self.leer[1]: self.h[1], self.k[1] = 45 + rnd() * 15, 45 + rnd() * 30
                else: self.k[1] = klem(self.k[1] + klem(self.leer[0] * .16, -18, 18) + (rnd() - .5) * 7, 10, 100)
                self.schiet()
            return
        self.h[i] = klem(self.h[i] - self.dy * 32 * dt, 5, 88); self.k[i] = klem(self.k[i] + self.dx * 32 * dt, 5, 100)
        if "a" in nieuw: self.schiet()
    def klaar_(self, x):
        if self.nu == 1: self.leer = [x - self.kx[0], 1]
        self.bal, self.w = None, 0; self.nu = 1 - self.nu; self.wind = klem(self.wind + random.randint(-9, 9), -40, 40)
        for j in (0, 1):
            if self.hp[j] <= 0:
                self.p[1 - j] += 1; self.score = self.p[0]
                if max(self.p) == 3: a, b = self.p; return self.af(f"{a} - {b}  " + (("GEWONNEN" if a > b else "VERLOREN") if self.stand == 0 else "ROOD WINT" if a > b else "BLAUW WINT"), a > b or self.stand == 1)
                return self.veld()
    def teken(self, d):
        d.vul((180, 214, 230)); d.rond(280, 50, 16, (255, 236, 160)); d.vorm([(0, 240)] + [(x, self.g[x]) for x in range(0, 321, 5)] + [(320, 240)], (110, 150, 80)); d.vorm([(0, 240)] + [(x, self.g[x] + 9) for x in range(0, 321, 5)] + [(320, 249)], (130, 96, 64))
        for i in (0, 1): x, y, k = self.kx[i], self.ky(i), [ROOD, BLAUW][i]; h = math.radians(self.h[i]); s = 1 if i == 0 else -1; d.lijn(x, y - 3, x + math.cos(h) * 17 * s, y - 3 - math.sin(h) * 17, DONKER, 5); d.rond(x, y, 9, k); d.blok(x - 11, y + 2, 22, 6, DONKER); [d.blok(x - 11 + j * 8, y - 30, 6, 5, k) for j in range(max(0, self.hp[i]))]; d.vorm([(x - 5, y - 46), (x + 5, y - 46), (x, y - 38)], ZWART) if i == self.nu and not self.bal else 0
        for q in self.spoor[::4]: d.blok(q[0], q[1], 2, 2, WIT)
        if self.bal: d.rond(self.bal[0], self.bal[1], 4, ZWART)
        self.teken_vonken(d); self.kop(d, f"Rood {self.p[0]}", f"Blauw {self.p[1]}", f"Wind {'>' if self.wind > 0 else '<'} {abs(self.wind)}"); d.blok(0, 222, 320, 18, DONKER); d.tekst(f"Hoek {int(self.h[self.nu])}    Kracht {int(self.k[self.nu])}", 6, 224, 11); d.tekst("De case mikt..." if self.nu and self.stand == 0 else "A = VUUR", 314, 224, 11, GEEL, lijn="rechts")


start(App, id='kanonduel', naam='KANONDUEL', kleur=(150, 90, 60), uitleg="Twee kanonnen op heuvels en veel wind. Raak de ander voordat hij jou raakt. Ook leuk met z'n tweeen op een case!", knop='Op/neer = hoek, links/rechts = kracht, A = vuur')
