"""JETPAK JOOP: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self): self.y, self.vy, self.x, self.t, self.hek, self.mu, self.rak, self.volg, self.p, self.w = 200.0, 0, 0.0, 0, [], [], [], 300, 0, 9
    def stap(self, dt, nieuw):
        self.t += dt; v = 125 + min(150, self.t * 1.8); self.x += v * dt; vlieg = "a" in self.vast; self.vy = klem(self.vy + (-560 if vlieg else 480) * dt, -190, 230); self.y += self.vy * dt
        if self.y > 206: self.y, self.vy = 206, 0
        if self.y < 40: self.y, self.vy = 40, 0
        if vlieg: self.vonken.append([64, self.y + 12, -40 + rnd() * 30, 120, .25, kies([GEEL, ORANJE]), 0]) if len(self.vonken) < 100 else 0; self.piep(110, .08, "ruis") if int(self.t * 12) != int((self.t - dt) * 12) else 0
        while self.volg < self.x + 380:
            if rnd() < .55: l, s = random.randint(35, 80), kies([0, 1, 2]); a = [(l, 0), (0, l), (l * .7, l * .7 * kies([-1, 1]))][s]; y = random.randint(45, 200 - int(abs(a[1]))); y += abs(a[1]) if a[1] < 0 else 0; self.hek.append([self.volg, y, self.volg + a[0], y + a[1]])
            else: y = random.randint(60, 190); g = kies([0, 1]); self.mu += [[self.volg + i * 15, klem(y + (math.sin(i * .7) * 25 if g else 0) + r * 14, 45, 205)] for i in range(7) for r in range(1 if g else 2)]
            self.volg += 120 + rnd() * 70
        self.w -= dt
        if self.w < 0: self.w = max(2, 6 - self.t * .03); self.rak.append([1.1, self.y, 330.0])
        for r in list(self.rak):
            if r[0] > 0:
                r[1] += (self.y - r[1]) * min(1, dt * 2.5); r[0] -= dt
                if r[0] <= 0: self.piep(300, .3, "ruis", 800)
            else:
                r[2] -= (v + 150) * dt
                if r[2] < -20: self.rak.remove(r)
                elif abs(r[2] - 72) < 18 and abs(r[1] - self.y) < 14: return self.dood()
        for m in list(self.mu):
            if raakt(m[0] - self.x, m[1], 72, self.y, 15): self.mu.remove(m); self.p += 2; self.piep(1000 + self.p % 10 * 30, .04, "sinus")
            elif m[0] < self.x - 9: self.mu.remove(m)
        for h in self.hek:
            a, b, c, e = h[0] - self.x, h[1], h[2] - self.x, h[3]; lx, ly = c - a, e - b; q = klem(((72 - a) * lx + (self.y - b) * ly) / (lx * lx + ly * ly), 0, 1)
            if raakt(a + lx * q, b + ly * q, 72, self.y, 11): return self.dood()
        self.hek = [h for h in self.hek if h[2] > self.x - 20]; self.score = int(self.x / 30) + self.p
    def dood(self): self.boem(72, self.y, ORANJE, 40); self.af("JOOP IS GESTRAND")
    def teken(self, d):
        d.vul((74, 66, 84)); [d.blok((i * 80 - self.x * .4) % 400 - 60, 50, 40, 90, (90, 80, 102)) for i in range(5)]; [d.blok((i * 80 - self.x * .4) % 400 - 56, 54, 32, 40, (130, 170, 190)) for i in range(5)]; d.blok(0, 18, 320, 12, DONKER); d.blok(0, 218, 320, 22, DONKER); [d.blok((i * 40 - self.x) % 360 - 40, 218, 20, 4, GEEL) for i in range(9)]
        for h in self.hek: a, b, c, e = h[0] - self.x, h[1], h[2] - self.x, h[3]; d.lijn(a, b, c, e, CYAAN if int(self.t * 10) % 2 else (150, 230, 240), 4); d.rond(a, b, 7, GRIJS); d.rond(c, e, 7, GRIJS); d.rond(a, b, 3, GEEL); d.rond(c, e, 3, GEEL)
        for m in self.mu: d.rond(m[0] - self.x, m[1], 5, GEEL); d.rond(m[0] - self.x, m[1], 2, ORANJE)
        for r in self.rak:
            if r[0] > 0: d.blok(298, r[1] - 9, 18, 18, ROOD); d.mid("!", r[1] - 8, 13, WIT, True, 307)
            else: x, y = r[2], r[1]; d.vorm([(x - 14, y), (x - 5, y - 6), (x + 12, y - 6), (x + 12, y + 6), (x - 5, y + 6)], ROOD); d.blok(x + 12, y - 3, 6 + rnd() * 8, 6, ORANJE)
        y = self.y; d.blok(60, y - 8, 7, 18, GRIJS); d.blok(66, y - 8, 13, 14, GROEN); d.rond(73, y - 13, 7, (240, 200, 160)); d.blok(70, y - 16, 10, 4, DONKER); l = math.sin(self.t * 16) * 4 if y >= 206 else 2; d.blok(67 + l, y + 6, 4, 6, BRUIN); d.blok(74 - l, y + 6, 4, 6, BRUIN); self.teken_vonken(d); self.kop(d, self.score, f"{int(self.x / 30)} m")


start(App, id='jetpak', naam='JETPAK JOOP', kleur=(210, 80, 40), uitleg='Joop heeft een zelfgebouwde jetpak. Verzamel munten in de fabriek en ontwijk stroomhekken en raketten.', knop='A vasthouden = vliegen')
