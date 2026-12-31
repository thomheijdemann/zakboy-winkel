"""SLINGERAAP: een eigen app van ZAKBOY OS."""
from zak2 import *


ZONE = [("De jungle", (110, 196, 170), (226, 244, 190), (54, 120, 78), (36, 84, 66)), ("De oude tempel", (244, 178, 110), (255, 232, 180), (170, 110, 70), (116, 72, 62)), ("De vulkaan", (70, 26, 48), (244, 116, 60), (96, 40, 50), (50, 22, 36)), ("De ijsgrot", (60, 110, 180), (210, 240, 255), (130, 180, 220), (74, 118, 176)), ("De ruimte", (12, 12, 36), (90, 60, 150), (60, 50, 110), (32, 28, 66))]


class App(Zak2):
    fps, eenheid = 40, " m"

    def begin(self):
        self.x, self.y, self.vx, self.vy = 60.0, 90.0, 120.0, -60.0; self.vast_, self.L, self.stoot, self.t, self.cam = None, 0, True, 0, -60; self.ring, self.ding, self.max = [], [], 0; self.gx = 130; self.ban, self.score, self.zone, self.zt = 0, 0, 0, 2; self.spoor, self.dood, self.hulp, self.schild = [], 0, 1, 0; self.bij(); self.hoek = 0; self.cy = 0; self.trek_ = 0

    def bij(self):
        """Maakt het stuk dat er nog aankomt."""
        while self.gx < self.x + 620:
            m = self.gx / 10; z = min(4, int(m // 300)); moeilijk = min(1, m / 1100); y = random.uniform(38, 84); s = "vast"; ver = klem((m - 1100) / 2500, 0, 1)
            if m > 60 and rnd() < .12 + .3 * moeilijk: s = "schuif"
            elif m > 300 and rnd() < .25 + .3 * moeilijk + .4 * ver: s = "breek"
            self.ring.append(dict(x=self.gx, y=y, x0=self.gx, y0=y, s=s, t=rnd() * 6, weg=0)); af = random.uniform(84 + 34 * moeilijk, 106 + 68 * moeilijk)
            if m > 15:
                r = rnd(); mx = self.gx + af / 2
                if r < .55: h = random.uniform(90, 150); [self.ding.append(dict(s="banaan", x=mx + i * 15 - 30, y=h + (i - 2) ** 2 * 5, t=0)) for i in range(5)]
                elif r < .55 + .06 * (1 - .7 * moeilijk): self.ding.append(dict(s="schild", x=mx, y=random.uniform(90, 150), t=0))
                elif r < .7 + .28 * moeilijk and m > 100: self.ding.append(dict(s="vogel", x=mx, y=random.uniform(70, 165), t=rnd() * 6))
            if m > 40 and rnd() < .3 - .24 * moeilijk: self.ding.append(dict(s="veer", x=self.gx + af * .5, y=222, t=0))
            if rnd() < ver * .8: self.ding.append(dict(s="vogel", x=self.gx + af * .8, y=random.uniform(60, 160), t=rnd() * 6))
            self.gx += af

    def stap(self, dt, nieuw):
        self.t += dt; self.zt -= dt
        if self.dood:
            self.dood -= dt; self.vy += 500 * dt; self.y += self.vy * dt; self.x += self.vx * dt * .4
            if self.dood <= 0: self.score = int(self.max / 10); self.af("AU! " + str(self.score) + " METER")
            return
        for r in self.ring:
            r["t"] += dt
            if r["s"] == "schuif": r["y"] = r["y0"] + math.sin(r["t"] * 1.6) * 22
        if "a" in self.vast and not self.vast_:
            k = [r for r in self.ring if -34 < r["x"] - self.x < 128 and math.dist((r["x"], r["y"]), (self.x, self.y)) < 142 and r["y"] < self.y + 10 and r["weg"] < 1]
            if k: r = min(k, key=lambda r: abs(r["x"] - self.x - 46) + abs(math.dist((r["x"], r["y"]), (self.x, self.y)) - 70) * .3); self.vast_ = r; self.L = max(34, math.dist((r["x"], r["y"]), (self.x, self.y))); self.stoot = True; self.piep(420, .08, "sinus", 640)
        if self.vast_ and ("a" not in self.vast or self.vast_["weg"] >= 1): self.vast_ = None; self.vx = max(self.vx, 0) * 1.07 + 14; self.vy = self.vy * 1.04 - 24; self.piep(600, .08, "sinus", 380)
        if "b" in nieuw and not self.vast_ and self.stoot: self.stoot = False; self.vx += 70; self.vy = -170; self.piep(300, .2, "sinus", 900); self.boem(self.x, self.y, WIT, 10, 60)
        for _ in range(3):
            h = dt / 3; self.vy += 430 * h
            if self.vast_:
                r = self.vast_; self.L += (klem(r["y"] * -1 + 176, 60, 118) - self.L) * h * 1.6
                self.vx += self.dx * 60 * h + (70 * h if self.vx > 0 and self.y > r["y"] + self.L * .5 else 0); self.x += self.vx * h; self.y += self.vy * h; dx, dy = self.x - r["x"], self.y - r["y"]; v = math.hypot(dx, dy) or 1
                if v > self.L: dx, dy = dx / v, dy / v; self.x, self.y = r["x"] + dx * self.L, r["y"] + dy * self.L; q = self.vx * dx + self.vy * dy; q > 0 and self.__dict__.update(vx=self.vx - q * dx, vy=self.vy - q * dy)
            else: self.x += self.vx * h; self.y += self.vy * h; self.vx += (self.dx * 26 - (self.vx - 230 if self.vx > 230 else 0)) * h
        s = math.hypot(self.vx, self.vy)
        if s > 390: self.vx *= 390 / s; self.vy *= 390 / s
        if self.vast_ and self.vast_["s"] == "breek": self.vast_["weg"] += dt / 1.5
        if self.y < 22: self.y = 22; self.vy = max(self.vy, 10)
        self.spoor = [(self.x, self.y)] + self.spoor[:9]
        for q in self.ding[:]:
            q["t"] += dt
            if q["s"] == "vogel": q["x"] -= 30 * dt; q["y"] += math.sin(q["t"] * 3) * 24 * dt
            if raakt(q["x"], q["y"], self.x, self.y, 17 if q["s"] != "veer" else 24):
                if q["s"] == "banaan": self.ban += 1; self.ding.remove(q); self.piep(900, .06, "sinus", 1300); self.boem(q["x"], q["y"], GEEL, 4, 40)
                elif q["s"] == "schild": self.schild = 1; self.ding.remove(q); self.piep(500, .3, "sinus", 1200)
                elif q["s"] == "veer" and self.vy > 0: self.vy = -330; self.vx = max(self.vx, 130); self.piep(200, .2, "sinus", 900)
                elif q["s"] == "vogel": self.ding.remove(q); self.au(False); self.boem(q["x"], q["y"], ROOD, 14, 90)
        if self.y > 226: self.au(True)
        self.max = max(self.max, self.x - 60); self.score = int(self.max / 10); z = min(4, self.score // 300)
        if z != self.zone: self.zone = z; self.zt = 2.4; [self.piep(h, .15 + i * .1, "sinus") for i, h in enumerate((523, 659, 784))]
        if self.ban >= 25: self.ban -= 25; self.schild = 1; self.piep(700, .4, "sinus", 1500)
        self.cam += (self.x - 96 + self.vx * .12 - self.cam) * min(1, dt * 5); self.ring = [r for r in self.ring if r["x"] > self.cam - 60]; self.ding = [q for q in self.ding if q["x"] > self.cam - 60]; self.bij()

    def au(self, val):
        if self.schild:
            self.schild = 0; self.piep(300, .3, "sinus", 900); self.boem(self.x, self.y, CYAAN, 24, 100)
            if val: self.vy = -360; self.vx = max(self.vx, 140); self.stoot = True
            return
        if not val: self.vx *= .4; self.vy = 60; self.vast_ = None; self.piep(200, .2, "blok", 90); return
        self.dood = .8; self.vast_ = None; self.vy = -200; self.piep(260, .5, "blok", 60)

    def lucht(self, d):
        n, a, b, k1, k2 = ZONE[self.zone]; d.verloop(0, 240, a, b); r = random.Random(self.zone + 1)
        if self.zone in (0, 1): d.glad(240, 60, 26, meng(b, WIT, .6))
        if self.zone == 4: [d.glad(r.random() * 320, r.random() * 200, .8, WIT) for _ in range(60)]; d.glad(250, 70, 30, (230, 130, 90)); d.glad(242, 62, 21, (244, 156, 110))
        for i in range(5):
            x = 32 + i * 64; k = meng(b, k1, .45); h = r.randint(70, 130)
            if self.zone == 0: d.blok(x - 4, 240 - h, 8, h, k); [d.glad(x + q * 15, 240 - h - (6 if q == 0 else -4), 17, k) for q in (-1, 0, 1)]
            elif self.zone == 1: [d.blok(x - 30 + q * 6, 240 - 20 - q * 22, 60 - q * 12, 22, k) for q in range(4)]
            elif self.zone == 2: d.vlak([(x - 32, 240), (x - 6, 240 - h), (x + 6, 240 - h), (x + 32, 240)], k); d.vlak([(x - 6, 240 - h), (x + 6, 240 - h), (x + 2, 262 - h), (x - 3, 256 - h)], (255, 150, 60))
            else: d.vlak([(x - 26, 240), (x, 240 - h), (x + 26, 240)], k); d.vlak([(x, 240 - h), (x + 26, 240), (x + 6, 240)], meng(k, ZWART, .12))

    def aap(self, v, zwaai):
        b, l = (122, 78, 48), (232, 188, 140); v.been(9, 24, 3, 28, b, 2.4); v.been(3, 28, 2, 23, b, 2.4); v.been(12, 25, 9, 31, b, 4); v.been(18, 25, 22, 31, b, 4)
        if zwaai: v.been(13, 17, 15, 3, b, 4); v.been(18, 18, 24, 22, b, 4); v.rond(15, 3, 2.6, l)
        else: v.been(11, 18, 3, 13, b, 4); v.been(19, 18, 27, 13, b, 4)
        v.bol(15, 22, 6, 6.6, b); v.bol(15, 23, 3.6, 4.4, l); v.rond(8.4, 12, 3, b); v.rond(8.4, 12, 1.6, l); v.rond(21.6, 12, 3, b); v.rond(21.6, 12, 1.6, l); v.rond(15, 11.5, 7, b); v.bol(15, 13.4, 5.4, 4.4, l); v.bol(12.8, 10.6, 2.6, 2.8, l); v.bol(17.2, 10.6, 2.6, 2.8, l); v.rond(13.2, 10.8, 1.2, NACHT); v.rond(17.2, 10.8, 1.2, NACHT); v.vak(12.6, 14.4, 5, 1.6, (150, 60, 50), .8); v.vak(9, 5, 12, 2.6, ROOD, 1)

    def teken(self, d):
        n, a, b, k1, k2 = ZONE[self.zone]; self.achter(d, "l%d" % self.zone, self.lucht, self.cam * .2); cx = self.cam; tm = self.t
        for i in range(int(cx // 40), int((cx + 320) // 40) + 2):
            x = i * 40 - cx; h = math.sin(i * 2.4) * 7; d.glad(x, 6 + h, 24, k2)
            if self.zone in (2,): d.blok(x - 20, 228 + math.sin(tm * 2 + i) * 2, 41, 14, (255, 130, 50)); d.blok(x - 20, 228 + math.sin(tm * 2 + i) * 2, 41, 2, GEEL)
            elif self.zone == 4: i % 2 and d.ster(x, 236, 8, (150, 90, 210))
            else: [d.vlak([(x - 20 + q * 10, 240), (x - 15 + q * 10, 226 + math.sin(i + q) * 3), (x - 10 + q * 10, 240)], (228, 232, 240) if self.zone != 0 else (190, 70, 90)) for q in range(4)]
        d.blok(0, 0, 320, 10, k2)
        for r in self.ring:
            x, y = r["x"] - cx, r["y"]
            if not -20 < x < 340: continue
            d.lijn(x, 0, x, y - 6, meng(k2, WIT, .3), 1.6); k = dict(vast=GEEL, schuif=CYAAN, breek=ORANJE)[r["s"]]; k = meng(k, ROOD, r["weg"]) if r["s"] == "breek" else k; x += math.sin(tm * 50) * r["weg"] * 2
            if r["weg"] < 1: d.glad(x, y, 7.4, NACHT); d.glad(x, y, 6.2, k); d.glad(x, y, 3, k2)
        for q in self.ding:
            x, y = q["x"] - cx, q["y"]
            if not -20 < x < 340: continue
            if q["s"] == "banaan": self.plaat(d, "banaan", x, y + math.sin(tm * 4 + q["x"]) * 1.5, 16, 16, lambda v: (v.vorm([(8 + math.cos(q * .35 + .1) * 7, 4 + math.sin(q * .35 + .1) * 9) for q in range(9)] + [(8 + math.cos(q * .35 + .1) * 6.4, 3 + math.sin(q * .35 + .1) * 4) for q in range(8, -1, -1)], GEEL), v.rond(14.6, 4, 1.4, BRUIN), v.rond(1.4, 4.4, 1.2, BRUIN)))
            if q["s"] == "schild": d.glad(x, y, 9, CYAAN); d.glad(x, y, 6.6, (210, 250, 255)); d.hart(x, y, 4, ROOD)
            if q["s"] == "vogel": p = int(q["t"] * 10) % 4; self.plaat(d, ("vogel", p), x, y, 26, 20, lambda v: (v.bol(13, 11, 8, 5.4, ROOD), v.vorm([(6, 10), (0, 12), (6, 13.6)], GEEL), v.rond(8.6, 9.4, 1.6, WIT), v.rond(8.2, 9.6, .9, NACHT), v.vorm([(11, 10), (19, 10), (17, [1, 6, 18, 6][p])], (150, 34, 50))))
            if q["s"] == "veer": d.blok(x - 14, 218, 28, 5, ROOD); d.blok(x - 14, 218, 28, 2, (255, 150, 140)); [d.lijn(x - 9 + i * 6, 223, x - 5 + i * 6, 232, LICHT, 1.6) for i in range(4)]
        self.spetters(d, cx)
        for i, (x, y) in enumerate(self.spoor[1:]): d.glad(x - cx, y, 4 - i * .4, meng(b, (122, 78, 48), .35 - i * .03))
        x, y = self.x - cx, self.y; w = self.vast_
        if w: h = math.degrees(math.atan2(self.x - w["x"], self.y - w["y"])); d.lijn(w["x"] - cx, w["y"], x, y, (190, 140, 80), 2)
        else: h = -klem(self.vy * .08, -30, 30)
        self.plaat(d, ("aap", bool(w)), x + (math.sin(math.radians(h)) * 12 if w else 0), y + (math.cos(math.radians(h)) * 12 if w else 0), 30, 34, lambda v: self.aap(v, bool(w)), draai=-h)
        if self.schild: gfxdraw.aacircle(d.s, *d.p(x, y + (8 if w else 0)), round(20 * d.f), CYAAN); gfxdraw.aacircle(d.s, *d.p(x, y + (8 if w else 0)), round(20 * d.f) - 1, CYAAN)
        if not w and not self.dood:
            k = [r for r in self.ring if -34 < r["x"] - self.x < 128 and math.dist((r["x"], r["y"]), (self.x, self.y)) < 142 and r["y"] < self.y + 10 and r["weg"] < 1]
            if k: r = min(k, key=lambda r: abs(r["x"] - self.x - 46) + abs(math.dist((r["x"], r["y"]), (self.x, self.y)) - 70) * .3); gfxdraw.aacircle(d.s, *d.p(r["x"] - cx, r["y"]), round((11 + math.sin(tm * 8) * 1.5) * d.f), WIT)
        d.schim(f"{self.score} m", 160, 12, 18, GEEL); d.schim(f"{self.ban}/25", 24, 14, 11, lijn="links"); d.glad(14, 21, 4.6, GEEL)
        if self.zt > 0: d.schim(n, 160, 70, 24)
        if self.score < 25 and self.modus == "spel": d.schim("Houd A vast om te zwaaien", 160, 186, 13); d.schim("Laat los als je omhoog gaat", 160, 203, 12, LICHT)


start(App, id='slingeraap', naam='SLINGERAAP', kleur=(120, 180, 70), uitleg='Aap Bobo slingert door de jungle. Grijp een ring, zwaai, en laat op het goede moment los. Hoe verder je komt, hoe gekker het bos: tempels, vulkaan en ruimte!', knop='A vasthouden = grijpen en zwaaien, A loslaten = vliegen, B = duikstoot (1x per vlucht)')
