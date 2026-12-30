"""MONSTERNACHT: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    K = [("Sneller schieten", "tempo"), ("Meer schade", "schade"), ("Extra kogel", "aantal"), ("Snelle schoenen", "loop"), ("Leven erbij", "hart"), ("Draaiende bijl", "bijl"), ("Magneet", "magneet")]
    def begin(self): self.x, self.y, self.t, self.hp, self.lv, self.xp, self.m, self.kog, self.gem, self.laad, self.keus, self.c, self.pijn = 0.0, 0.0, 0.0, 100.0, 1, 0, [], [], [], 0, None, 0, 0; self.k = dict(tempo=0, schade=0, aantal=0, loop=0, hart=0, bijl=0, magneet=0); self.w = 0
    def stap(self, dt, nieuw):
        if self.keus:
            for q in nieuw:
                if q in ("op", "neer"): self.c = (self.c + RICHT[q][1]) % 3
                if q == "a":
                    n = self.keus[self.c][1]; self.k[n] += 1; self.keus = None; self.piep(500, .2, "sinus", 1000)
                    if n == "hart": self.hp = min(100, self.hp + 40)
                    break
            return
        self.t += dt; self.laad -= dt; self.w -= dt; self.pijn -= dt; v = 70 + self.k["loop"] * 12; n = .707 if self.dx and self.dy else 1; self.x += self.dx * v * n * dt; self.y += self.dy * v * n * dt
        if self.w <= 0 and len(self.m) < 55:
            self.w = max(.16, 1.0 - self.t * .0035); h = rnd() * 6.283; s = 2 if rnd() < (self.t - 90) / 600 else 1 if rnd() < (self.t - 30) / 260 else 0; g = 1 + self.t / 80; self.m.append([self.x + math.cos(h) * 200, self.y + math.sin(h) * 160, s, [2, 1.4, 9][s] * g, [30, 52, 22][s] + self.t * .04, 0])
        for q in self.m:
            a, b = self.x - q[0], self.y - q[1]; l = math.hypot(a, b) or 1; q[5] -= dt; q[0] += a / l * q[4] * dt; q[1] += b / l * q[4] * dt
            if l < (16 if q[2] == 2 else 11): self.hp -= [14, 10, 26][q[2]] * dt; self.pijn = .1
        for i in range(len(self.m)):
            a = self.m[i]
            for b in self.m[i + 1:i + 6]:
                if raakt(a[0], a[1], b[0], b[1], 11): s = 1 if a[0] > b[0] else -1; a[0] += s * 22 * dt; b[0] -= s * 22 * dt
        if self.laad <= 0 and self.m:
            self.laad = .75 * .85 ** self.k["tempo"]; q = min(self.m, key=lambda q: (q[0] - self.x) ** 2 + (q[1] - self.y) ** 2); h = math.atan2(q[1] - self.y, q[0] - self.x); a = 1 + self.k["aantal"]; self.kog += [[self.x, self.y, math.cos(h + (i - (a - 1) / 2) * .17) * 210, math.sin(h + (i - (a - 1) / 2) * .17) * 210, 1.1] for i in range(a)]; self.piep(600, .04, naar=300)
        sch = 1 + self.k["schade"] * .6; b = self.k["bijl"]; self.bijl = [(self.x + math.cos(self.t * 3 + i * 6.283 / b) * 44, self.y + math.sin(self.t * 3 + i * 6.283 / b) * 44) for i in range(b)]
        for q in self.kog:
            q[0] += q[2] * dt; q[1] += q[3] * dt; q[4] -= dt
            for m in self.m:
                if raakt(q[0], q[1], m[0], m[1], 15 if m[2] == 2 else 9): m[3] -= sch; q[4] = 0; m[5] = .08; break
        for x, y in self.bijl:
            for m in self.m:
                if raakt(x, y, m[0], m[1], 14): m[3] -= 5 * sch * dt; m[5] = .05
        for m in [m for m in self.m if m[3] <= 0]: self.m.remove(m); self.score += m[2] + 1; self.gem.append([m[0], m[1], [1, 2, 5][m[2]]]); self.boem(m[0], m[1], [GROEN, PAARS, ROOD][m[2]], 6)
        self.kog = [q for q in self.kog if q[4] > 0]; self.gem = self.gem[-70:]
        for g in list(self.gem):
            a, b = self.x - g[0], self.y - g[1]; l = math.hypot(a, b)
            if l < 12: self.gem.remove(g); self.xp += g[2]; self.piep(900, .03, "sinus")
            elif l < 34 + self.k["magneet"] * 24: g[0] += a / l * 170 * dt; g[1] += b / l * 170 * dt
        if self.xp >= 4 + self.lv * 4: self.xp -= 4 + self.lv * 4; self.lv += 1; self.keus = random.sample(self.K, 3); self.c = 0; self.piep(400, .3, "sinus", 900)
        if self.hp <= 0: self.boem(self.x, self.y, ROOD, 30); self.af("OPGEPEUZELD")
        elif self.t >= 300: self.score += 500; self.af("OVERLEEFD!", True)
    def teken(self, d):
        d.vul((34, 44, 40)); cx, cy = self.x - 160, self.y - 128
        for i in range(9):
            for j in range(7): x, y = (i * 40 - cx) % 360 - 20, (j * 40 - cy) % 280 - 20; q = int((x + cx) // 40 * 7 + (y + cy) // 40 * 13) % 5; d.blok(x, y, 3 + q, 2, (50, 66, 54)) if q else d.blok(x, y, 7, 9, (74, 76, 82))
        for g in self.gem: x, y = g[0] - cx, g[1] - cy; d.vorm([(x, y - 4), (x + 3, y), (x, y + 4), (x - 3, y)], [CYAAN, GEEL, ROZE][min(2, g[2] // 2)])
        for m in self.m:
            x, y, s = m[0] - cx, m[1] - cy, m[2]; k = WIT if m[5] > 0 else [GROEN, PAARS, ROOD][s]
            if not (-15 < x < 335 and 0 < y < 255): continue
            r = 13 if s == 2 else 7; d.blok(x - r, y - r, r * 2, r * 2, k); d.blok(x - r * .6, y - r * .4, r * .4, r * .5, GEEL); d.blok(x + r * .2, y - r * .4, r * .4, r * .5, GEEL)
            if s == 1: w = 4 if int(self.t * 8) % 2 else -2; d.vorm([(x - 7, y), (x - 16, y - w), (x - 8, y + 5)], k); d.vorm([(x + 7, y), (x + 16, y - w), (x + 8, y + 5)], k)
        for q in self.kog: d.blok(q[0] - cx - 2, q[1] - cy - 2, 5, 5, GEEL)
        for x, y in getattr(self, "bijl", []): d.rond(x - cx, y - cy, 7, LICHT); d.rond(x - cx, y - cy, 3, BRUIN)
        d.blok(154, 118, 12, 16, ROOD if self.pijn > 0 else BLAUW); d.rond(160, 114, 7, (240, 200, 160)); d.blok(152, 106, 16, 4, BRUIN); d.blok(155, 101, 10, 6, BRUIN); self.teken_vonken(d, cx, cy); self.kop(d, f"{self.score} monsters" if self.score != 1 else "1 monster", tijd(300 - self.t), f"Niveau {self.lv}"); d.blok(0, 18, 320, 3, ZWART); d.blok(0, 18, 320 * min(1, self.xp / (4 + self.lv * 4)), 3, CYAAN); d.blok(130, 140, 60, 5, ZWART); d.blok(130, 140, max(0, self.hp) * .6, 5, GROEN if self.hp > 35 else ROOD)
        if self.keus:
            d.waas(140); d.blok(50, 60, 220, 132, PAARS); d.mid("KIES EEN KRACHT", 66, 14, WIT, True); [(d.blok(60, 92 + i * 32, 200, 28, WIT if i == self.c else DONKER), d.tekst(n, 70, 98 + i * 32, 12, ZWART if i == self.c else WIT), d.tekst(str(self.k[s]), 250, 98 + i * 32, 12, GRIJS, lijn="rechts")) for i, (n, s) in enumerate(self.keus)]


start(App, id='monsternacht', naam='MONSTERNACHT', kleur=(80, 40, 100), uitleg='Overleef de nacht. Je schiet vanzelf op het dichtste monster. Pak lichtjes, kies krachten, en houd vijf minuten vol!', knop='Pijltjes = lopen, A = kracht kiezen')
