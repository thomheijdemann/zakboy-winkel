"""DAKLOPER: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self):
        self.x, self.y, self.vy, self.sprong, self.t, self.munt = 0.0, 150, 0, 0, 0, []
        self.dak = [[-20, 420, 160]]; self.anten = []; self.pt = 0
    def stap(self, dt, nieuw):
        self.t += dt; v = 120 + min(130, self.t * 2.4); self.x += v * dt
        while self.dak[-1][0] + self.dak[-1][1] < self.x + 400:
            a = self.dak[-1]; gat = random.randint(35, 60) + v * .15; h = klem(a[2] + random.randint(-34, 34), 110, 205); b = random.randint(130, 260)
            n = [a[0] + a[1] + gat, b, h]; self.dak.append(n)
            if b > 170 and rnd() < .6: self.anten.append([n[0] + b * .6, h])
            if rnd() < .7: self.munt += [[n[0] + 25 + i * 18, h - 22 - (30 if i == 1 else 0)] for i in range(3)]
        self.dak = [q for q in self.dak if q[0] + q[1] > self.x - 90]; self.anten = [q for q in self.anten if q[0] > self.x - 90]
        px = self.x + 70; vloer = next((q for q in self.dak if q[0] - 5 < px < q[0] + q[1] + 5), None)
        if "a" in nieuw and self.sprong < 2: self.vy = -255 if self.sprong == 0 else -220; self.sprong += 1; self.piep(380, .12, "sinus", 700)
        if self.vy < -90 and "a" not in self.vast: self.vy += 700 * dt
        oud = self.y; self.vy += 620 * dt; self.y += self.vy * dt
        if vloer and self.vy >= 0 and oud <= vloer[2] + 3 and self.y >= vloer[2]: self.y, self.vy, self.sprong = vloer[2], 0, 0
        elif vloer and self.y > vloer[2] + 14 and px < vloer[0] + 14: return self.af("TEGEN HET DAK")
        if self.y > 260: return self.af("GEVALLEN")
        for q in self.anten:
            if abs(q[0] - px) < 8 and self.y > q[1] - 19: self.boem(70, self.y - 10, ROOD, 20); return self.af("TEGEN DE ANTENNE")
        for m in list(self.munt):
            if raakt(m[0], m[1], px, self.y - 12, 15): self.munt.remove(m); self.pt += 5; self.piep(1000, .08, "sinus", 1400)
            elif m[0] < self.x - 9: self.munt.remove(m)
        self.score = int(self.x / 30) + self.pt
    def teken(self, d):
        d.vul((250, 170, 110)); d.rond(250, 70, 26, (255, 225, 150))
        for i in range(12):
            x = (i * 47 - self.x * .25) % 564 - 60; h = 50 + i * 37 % 70; d.blok(x, 200 - h, 40, 60 + h, (214, 126, 100))
        for x, b, h in self.dak:
            sx = x - self.x; d.blok(sx, h, b, 240 - h, (70, 50, 76)); d.blok(sx - 3, h, b + 6, 6, (110, 76, 100))
            for wx in range(12, int(b) - 12, 24):
                for wy in range(int(h) + 16, 236, 22): d.blok(sx + wx, wy, 9, 11, (250, 206, 110) if (wx * 7 + wy + int(x)) % 5 < 2 else (52, 38, 60))
        for x, h in self.anten: d.blok(x - self.x - 1, h - 22, 3, 22, DONKER); d.blok(x - self.x - 7, h - 20, 15, 2, DONKER); d.blok(x - self.x - 5, h - 14, 11, 2, DONKER)
        for m in self.munt: d.rond(m[0] - self.x, m[1], 5, GEEL); d.rond(m[0] - self.x, m[1], 2, ORANJE)
        y, b = self.y, math.sin(self.t * 18) * 6 if self.sprong == 0 else 5
        d.lijn(70, y - 9, 70 + b, y, DONKER, 3); d.lijn(70, y - 9, 70 - b, y, DONKER, 3); d.blok(65, y - 20, 10, 12, BLAUW); d.rond(71, y - 25, 5, (240, 200, 160)); d.blok(65, y - 31, 11, 4, ROOD); d.lijn(66, y - 18, 58 - b / 2, y - 14, ROOD, 3)
        self.teken_vonken(d); self.kop(d, self.score, f"{int(self.x / 30)} m")


start(App, id='dakloper', naam='DAKLOPER', kleur=(210, 96, 60), uitleg='Ren over de daken van de stad. Spring over gaten en antennes, en pak de munten.', knop='A = springen (twee keer = dubbele sprong)')
