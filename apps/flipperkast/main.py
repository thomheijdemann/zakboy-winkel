"""FLIPPERKAST: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    fps = 40
    BUMP = [(120, 70, 15), (190, 62, 15), (156, 112, 17)]
    def begin(self):
        self.ballen, self.lamp, self.flits, self.hoek, self.kracht = 3, [0] * 5, [0] * 3, [0.0, 0.0], 0; self.nieuw_bal()
        W = 62; self.muur = [(70, 22, 70, 178), (70, 178, 110, 206), (250, 60, 250, 178), (250, 178, 210, 206), (70, 22, 90, 20), (90, 20, 250, 20), (250, 20, 270, 44), (270, 44, 270, 236), (252, 90, 252, 236)]
    def nieuw_bal(self):
        self.x, self.y, self.vx, self.vy, self.los = 261, 222, 0, 0, False
    def flip(self, i):
        x = 110 if i == 0 else 210; h = .5 - self.hoek[i] * .95; s = 1 if i == 0 else -1
        return x, 206, x + math.cos(h) * 38 * s, 206 + math.sin(h) * 38
    def stoot(self, x1, y1, x2, y2, extra=0, veer=.55):
        lx, ly = x2 - x1, y2 - y1; t = klem(((self.x - x1) * lx + (self.y - y1) * ly) / (lx * lx + ly * ly), 0, 1); qx, qy = self.x - x1 - t * lx, self.y - y1 - t * ly; a = math.hypot(qx, qy)
        if 0 < a < 6:
            nx, ny = qx / a, qy / a; self.x += nx * (6 - a); self.y += ny * (6 - a); v = self.vx * nx + self.vy * ny
            if v < 0: self.vx -= (1 + veer) * v * nx; self.vy -= (1 + veer) * v * ny
            if extra: self.vx += nx * extra * (.4 + t); self.vy += ny * extra * (.4 + t)
    def stap(self, dt, nieuw):
        if not self.los:
            if "neer" in self.vast: self.kracht = min(1, self.kracht + dt)
            elif self.kracht > 0: self.vy, self.los, self.kracht = -330 - 190 * self.kracht, True, 0; self.piep(200, .2, naar=700)
            return
        op = [bool({"links", "l"} & self.vast), bool({"a", "r", "rechts"} & self.vast)]
        if ("links" in nieuw or "l" in nieuw or "a" in nieuw or "r" in nieuw): self.piep(120, .05)
        for _ in range(6):
            q = dt / 6; duw = [0, 0]
            for i in (0, 1):
                n = klem(self.hoek[i] + (14 if op[i] else -9) * q, 0, 1); duw[i] = 210 if n > self.hoek[i] else 0; self.hoek[i] = n
            self.vy += 260 * q; self.vx, self.vy = klem(self.vx, -430, 430), klem(self.vy, -520, 430); self.x += self.vx * q; self.y += self.vy * q
            for m in self.muur:
                if m[0] == 252 and self.x > 252 and self.y < 100: continue
                self.stoot(*m)
            if self.y < 90 and self.x > 252 and self.vy < 0 and self.y < 46: self.vx -= 900 * q
            for i in (0, 1): self.stoot(*self.flip(i), duw[i], .3)
            for i, (bx, by, r) in enumerate(self.BUMP):
                a = math.hypot(self.x - bx, self.y - by)
                if 0 < a < r + 6: nx, ny = (self.x - bx) / a, (self.y - by) / a; self.x, self.y = bx + nx * (r + 6), by + ny * (r + 6); self.vx, self.vy = nx * 235, ny * 235; self.flits[i] = .2; self.score += 25; self.piep(500 + i * 150, .1, "sinus")
            for i in range(5):
                if abs(self.x - (96 + i * 31)) < 10 and abs(self.y - 146) < 6 and not self.lamp[i]: self.lamp[i] = 1; self.score += 50; self.piep(900 + i * 100, .1, "sinus")
        if all(self.lamp): self.lamp = [0] * 5; self.ballen += 1; self.score += 500; self.boem(160, 146, GEEL, 40)
        self.flits = [max(0, f - dt) for f in self.flits]
        if self.y > 236:
            if self.x > 252: return self.nieuw_bal()
            self.ballen -= 1; self.piep(300, .4, naar=90)
            self.nieuw_bal() if self.ballen else self.af("BALLEN OP")
    def teken(self, d):
        d.vul((40, 16, 40)); d.blok(70, 20, 200, 220, (74, 24, 66)); d.vorm([(70, 178), (110, 206), (110, 240), (70, 240)], (40, 16, 40)); d.vorm([(252, 178), (210, 206), (210, 240), (252, 240)], (40, 16, 40))
        for m in self.muur: d.lijn(*m, ROZE, 2)
        for i, (x, y, r) in enumerate(self.BUMP): d.rond(x, y, r, WIT if self.flits[i] else [CYAAN, GEEL, GROEN][i]); d.rond(x, y, r - 5, ZWART); d.rond(x, y, 4, WIT)
        for i in range(5): d.blok(90 + i * 31, 141, 12, 10, GEEL if self.lamp[i] else (110, 60, 90))
        for i in (0, 1): d.lijn(*self.flip(i), WIT, 7); d.rond(*self.flip(i)[:2], 4, ROOD)
        d.blok(257, 232 + self.kracht * 6, 9, 8, ROOD); d.rond(self.x, self.y - (0 if self.los else 0), 6, LICHT); d.rond(self.x - 2, self.y - 2, 2, WIT)
        d.tekst("BAL", 34, 40, 11, lijn="midden"); d.tekst(str(self.ballen), 34, 56, 22, GEEL, True, "midden")
        self.teken_vonken(d); self.kop(d, self.score, "" if self.los else "Neer vasthouden en loslaten")


start(App, id='flipperkast', naam='FLIPPERKAST', kleur=(190, 40, 90), uitleg='Echt flipperen: bumpers, doelwitten en drie ballen. Raak alle vijf de lampjes voor een extra bal!', knop='Links of L = linker flipper, A of R = rechter flipper, neer = lanceren')
