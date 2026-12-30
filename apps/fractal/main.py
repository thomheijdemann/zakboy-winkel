"""ONEINDIG: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False; budget = .022; P = [(-.6, 0, 3.0), (-.7436, .1318, .012), (-.1011, .9563, .02), (.2925, .0149, .03), (-1.2561, .3809, .05), (-.7492, .1005, .04)]
    def begin(self): self.x, self.y, self.z = self.P[0]; self.i, self.k = 0, 0; self.op()
    def op(self): self.m = 40 + int(28 * max(0, math.log(3 / self.z))); self.g = pygame.Surface((160, 104)); self.st, self.r = 8, 0; self.tel = 0
    def kl(self, n):
        if n >= self.m: return (0, 0, 0)
        t = n * .16 + self.k * 1.3; return tuple(int(128 + 127 * math.sin(t + i * (1 + self.k * .4))) for i in range(3))
    def stap(self, dt, nieuw):
        for k in nieuw:
            if k in RICHT: self.x += RICHT[k][0] * self.z * .2; self.y += RICHT[k][1] * self.z * .2; self.op()
            if k == "a" and self.z > 1e-12: self.z *= .5; self.op()
            if k == "x": self.z = min(4, self.z * 2); self.op()
            if k == "y": self.k = (self.k + 1) % 5; self.op()
            if k in "lr": self.i = (self.i + (1 if k == "r" else -1)) % 6; self.x, self.y, self.z = self.P[self.i]; self.op()
        t = time.monotonic(); s = self.st                              # eerst grof, dan steeds fijner: het scherm blijft vlot
        while s and time.monotonic() - t < self.budget:
            ci = self.y + (self.r / 104 - .5) * self.z * .65
            for px in range(0, 160, s):
                if s < 8 and px % (2 * s) == 0 and self.r % (2 * s) == 0: continue
                cr = self.x + (px / 160 - .5) * self.z; a = b = 0.0; n = 0; m = self.m
                q = (cr - .25) ** 2 + ci * ci
                if q * (q + cr - .25) < .25 * ci * ci or (cr + 1) ** 2 + ci * ci < .0625: n = m
                while n < m:
                    a2, b2 = a * a, b * b
                    if a2 + b2 > 4: break
                    b = 2 * a * b + ci; a = a2 - b2 + cr; n += 1
                self.g.fill(self.kl(n), (px, self.r, s, s))
            self.r += s
            if self.r >= 104: self.r = 0; s = self.st = s // 2
    def teken(self, d): d.vul(ZWART); f = d.f; d.s.blit(pygame.transform.scale(self.g, (round(320 * f), round(208 * f))), d.p(0, 0)); z = 3 / self.z; d.tekst(f"{z:,.0f} keer vergroot".replace(",", ".") + ("" if self.st == 0 else "   rekent..."), 6, 211, 10, GEEL); d.tekst("pijltjes schuiven  A in  X uit  Y kleur  L/R mooie plek  B weg", 6, 226, 9, LICHT); d.rond(160, 104, 2, WIT)


start(App, id='fractal', naam='ONEINDIG', kleur=(30, 60, 150), uitleg='Duik in een figuur die nooit ophoudt. Hoe dieper je zoomt, hoe meer er tevoorschijn komt.', knop='Pijltjes = schuiven, A = inzoomen, X = uitzoomen, Y = kleuren, L/R = mooie plek')
