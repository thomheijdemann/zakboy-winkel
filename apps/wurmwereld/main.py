"""WURMWERELD: een eigen app van ZAKBOY OS."""
from zak2 import *


W = 1500
NM = ["Slurp", "Krul", "Noedel", "Gijs", "Wokkel", "Spaghet", "Tante To", "Kronkel", "Bami", "Lint", "Zjef", "Pier", "Veter", "Slier", "Dropje", "Macaroni"]
PAL = [((255, 120, 60), (255, 206, 90)), ((90, 170, 255), (180, 230, 255)), ((120, 220, 110), (220, 250, 130)), ((230, 90, 170), (255, 180, 220)), ((160, 110, 250), (220, 190, 255)), ((250, 210, 70), (255, 246, 180)), ((70, 220, 210), (200, 255, 240)), ((240, 80, 80), (255, 170, 140))]


class App(Zak2):
    fps, standen = 40, ("Rustig", "Druk", "Gevaarlijk")

    def begin(self):
        self.kl = self.data.get("kl", 0) % len(PAL); self.eten = {}; self.n = 0; self.score = 0; self.wrm = [self.worm(0)] + [self.worm(i) for i in range(1, [10, 13, 16][self.stand])]; self.t = 0; self.op = 0; self.top = 0; self.zm = 1.0
        for _ in range(420): self.voer(random.uniform(20, W - 20), random.uniform(20, W - 20), 1)

    def worm(self, i):
        x, y = (W / 2, W / 2) if i == 0 else (random.uniform(150, W - 150), random.uniform(150, W - 150))
        while i and raakt(x, y, W / 2, W / 2, 260): x, y = random.uniform(150, W - 150), random.uniform(150, W - 150)
        h = rnd() * 6.28; return dict(i=i, x=x, y=y, h=h, m=10.0 if i == 0 else random.choice([8, 10, 14, 20, 34]) * 1.0, sp=[(x - math.cos(h) * k * 4, y - math.sin(h) * k * 4) for k in range(12)], k=self.kl if i == 0 else random.randrange(len(PAL)), dood=False, wil=h, tt=0, snel=False, rest=0, naam="Jij" if i == 0 else NM[(i - 1) % len(NM)])

    def voer(self, x, y, m, k=None): self.n += 1; c = (int(x // 50), int(y // 50)); self.eten.setdefault(c, []).append((x, y, m, kies(KLEUREN) if k is None else k)); return c

    def dik(self, w): return 5 + min(9, w["m"] ** .5 * .55)

    def loop_(self, w, dt):
        s = (4.4 - min(2, w["m"] / 90)); w["h"] += klem((w["wil"] - w["h"] + math.pi) % 6.2832 - math.pi, -s * dt, s * dt); v = 82
        if w["snel"] and w["m"] > 11:
            v = 148; w["m"] -= 2.6 * dt
            if rnd() < 3 * dt: self.voer(*w["sp"][-1], .6, PAL[w["k"]][1])
        w["x"] += math.cos(w["h"]) * v * dt; w["y"] += math.sin(w["h"]) * v * dt; w["rest"] += v * dt
        while w["rest"] >= 4: w["rest"] -= 4; w["sp"].insert(0, (w["x"], w["y"]))
        n = int(10 + w["m"] * 1.5); del w["sp"][n:]
        r = self.dik(w) + 7; a, b = int(w["x"] // 50), int(w["y"] // 50)
        for i in (a - 1, a, a + 1):
            for j in (b - 1, b, b + 1):
                q = self.eten.get((i, j))
                if not q: continue
                over = [e for e in q if not raakt(e[0], e[1], w["x"], w["y"], r)]
                if len(over) < len(q):
                    w["m"] += sum(e[2] for e in q) - sum(e[2] for e in over); self.n -= len(q) - len(over); self.eten[(i, j)] = over
                    if w["i"] == 0: self.piep(500 + min(700, int(w["m"]) * 4), .04, "sinus")

    def denk(self, w, dt):
        w["tt"] -= dt; r = 60 + self.dik(w); L = self.rooster
        def dicht(h, ver=r):
            """Zit daar een ander of de rand?"""
            for q in (.4, .7, 1):
                x, y = w["x"] + math.cos(h) * ver * q, w["y"] + math.sin(h) * ver * q
                if not 16 < x < W - 16 or not 16 < y < W - 16: return True
                a, b = int(x // 30), int(y // 30)
                for i in (a, a + (1 if x % 30 > 15 else -1)):
                    for j in (b, b + (1 if y % 30 > 15 else -1)):
                        if any(p[2] is not w and raakt(p[0], p[1], x, y, self.dik(w) + p[3] + 5) for p in L.get((i, j), ())): return True
            return False
        if (w["i"] + int(self.t * 40)) % (4 - self.stand): return
        if dicht(w["h"]):
            for d in (.5, -.5, 1, -1, 1.6, -1.6, 2.4, -2.4):
                if not dicht(w["h"] + d): w["wil"] = w["h"] + d; w["tt"] = .25; w["snel"] = False; return
            w["wil"] = w["h"] + 2; return
        if w["tt"] > 0: return
        w["tt"] = .3 + rnd() * .5; ik = self.wrm[0]; w["snel"] = False
        if self.stand and not ik["dood"] and w["m"] > 24 and raakt(ik["x"], ik["y"], w["x"], w["y"], 260) and rnd() < .25 * self.stand:
            w["wil"] = math.atan2(ik["y"] + math.sin(ik["h"]) * 90 - w["y"], ik["x"] + math.cos(ik["h"]) * 90 - w["x"]); w["snel"] = rnd() < .5; return
        a, b = int(w["x"] // 50), int(w["y"] // 50); best = None
        for i in range(a - 2, a + 3):
            for j in range(b - 2, b + 3):
                for e in self.eten.get((i, j), ()):
                    v = math.dist(e[:2], (w["x"], w["y"])); h = abs((math.atan2(e[1] - w["y"], e[0] - w["x"]) - w["h"] + math.pi) % 6.2832 - math.pi); s = v + h * 40 - e[2] * 25
                    if v > 12 and (best is None or s < best[0]): best = (s, e)
        w["wil"] = math.atan2(best[1][1] - w["y"], best[1][0] - w["x"]) if best else math.atan2(W / 2 - w["y"], W / 2 - w["x"]) + random.uniform(-1, 1)

    def ontplof(self, w):
        w["dood"] = True; w["weg"] = 3 + rnd() * 3; k = PAL[w["k"]][1]; stuk = max(1, len(w["sp"]) // 40)
        for x, y in w["sp"][::stuk]: self.voer(klem(x + random.uniform(-6, 6), 6, W - 6), klem(y + random.uniform(-6, 6), 6, W - 6), max(.8, w["m"] * .55 / (len(w["sp"]) / stuk)), k)

    def stap(self, dt, nieuw):
        self.t += dt; ik = self.wrm[0]; ik["snel"] = "a" in self.vast
        if "x" in nieuw: self.kl = self.data["kl"] = ik["k"] = (ik["k"] + 1) % len(PAL)
        if self.dx or self.dy: ik["wil"] = math.atan2(self.dy, self.dx)
        self.rooster = L = {}
        for w in self.wrm:
            if not w["dood"]:
                r = self.dik(w)
                for p in w["sp"][::2]: L.setdefault((int(p[0] // 30), int(p[1] // 30)), []).append((p[0], p[1], w, r))
        for w in self.wrm:
            if w["dood"]:
                if w["i"]:
                    w["weg"] -= dt
                    if w["weg"] < 0: w.update(self.worm(w["i"]))
                continue
            if w["i"]: self.denk(w, dt)
            self.loop_(w, dt); r = self.dik(w); a, b = int(w["x"] // 30), int(w["y"] // 30); bots = not 4 < w["x"] < W - 4 or not 4 < w["y"] < W - 4; wie = None
            for i in (a - 1, a, a + 1):
                for j in (b - 1, b, b + 1):
                    for p in L.get((i, j), ()):
                        if p[2] is not w and not p[2]["dood"] and raakt(p[0], p[1], w["x"], w["y"], (r + p[3]) * .8): bots = True; wie = p[2]
            if bots:
                self.ontplof(w); vlak_ = raakt(w["x"], w["y"], ik["x"], ik["y"], 260); vlak_ and self.piep(200, .3, "ruis", 60)
                if wie is ik: self.op += 1; self.piep(700, .25, "sinus", 1400)
        if self.n < 420 and rnd() < .8: self.voer(random.uniform(20, W - 20), random.uniform(20, W - 20), 1)
        if ik["dood"]: self.score = int(self.top); return self.af("PLOF!")
        self.top = max(self.top, ik["m"]); self.score = int(ik["m"]); z = klem(1.12 - ik["m"] / 700, .72, 1.1); self.zm += (z - self.zm) * dt

    def teken(self, d):
        z = self.zm; ik = self.wrm[0]; cx, cy = ik["x"] - 160 / z, ik["y"] - 122 / z; d.vul((20, 28, 48)); tm = self.t; b, h = 320 / z, 240 / z
        for i in range(int(cx // 80), int((cx + b) // 80) + 1):
            for j in range(int(cy // 70), int((cy + h) // 70) + 1): d.glad((i * 80 + (j % 2) * 40 - cx) * z, (j * 70 - cy) * z, 15 * z, (25, 35, 60))
        for x, y, bb, hh in ((-400, -400, 400, W + 800), (W, -400, 400, W + 800), (0, -400, W, 400), (0, W, W, 400)):
            x0, y0, x1, y1 = klem((x - cx) * z, 0, 320), klem((y - cy) * z, 0, 240), klem((x + bb - cx) * z, 0, 320), klem((y + hh - cy) * z, 0, 240)
            if x1 > x0 and y1 > y0: d.blok(x0, y0, x1 - x0, y1 - y0, (92, 36, 62))
        for i in range(int(cx // 50), int((cx + b) // 50) + 1):
            for j in range(int(cy // 50), int((cy + h) // 50) + 1):
                for e in self.eten.get((i, j), ()): r = (1.9 + min(3, e[2]) * .8 + math.sin(tm * 5 + e[0]) * .35) * z; x, y = (e[0] - cx) * z, (e[1] - cy) * z; d.glad(x, y, r + 1.4 * z, meng(e[3], (20, 28, 48), .6)); d.glad(x, y, r, meng(e[3], WIT, .25))
        for w in sorted(self.wrm, key=lambda q: q["m"]):
            if w["dood"]: continue
            r = self.dik(w) * z; k1, k2 = PAL[w["k"]]; sp = w["sp"]; rand = meng(k1, NACHT, .55); st = 2 if len(sp) < 160 else 3; q = [(i, (sp[i][0] - cx) * z, (sp[i][1] - cy) * z) for i in range(len(sp) - 1, -1, -st)]; q = [p for p in q if -20 < p[1] < 340 and -20 < p[2] < 260]
            for i, x, y in q[::2]: d.rond(x, y, r * (1 if i < len(sp) - 9 else .5 + .05 * (len(sp) - i)) + 1.1, rand)
            for i, x, y in q: d.glad(x, y, r * (1 if i < len(sp) - 9 else .5 + .05 * (len(sp) - i)), k1 if i // 6 % 2 else k2)
            x, y = (w["x"] - cx) * z, (w["y"] - cy) * z
            if -30 < x < 350 and -30 < y < 270:
                d.glad(x, y, r * 1.08, k1)
                for s in (-1, 1): a = w["h"] + s * .7; ex, ey = x + math.cos(a) * r * .6, y + math.sin(a) * r * .6; d.glad(ex, ey, r * .36, WIT); d.glad(ex + math.cos(w["wil"]) * r * .13, ey + math.sin(w["wil"]) * r * .13, r * .19, NACHT)
                if w["i"] and r > 4: d.tekst(w["naam"], x, y - r - 13, 8, LICHT, lijn="midden")
        d.schim(f"Lengte {int(ik['m'])}", 8, 220, 14, GEEL, lijn="links"); self.op and d.schim(f"{self.op} geknoopt", 8, 204, 11, lijn="links")
        for i, w in enumerate(sorted((q for q in self.wrm if not q["dood"]), key=lambda q: -q["m"])[:5]): d.schim(f"{i + 1}. {w['naam']}  {int(w['m'])}", 314, 4 + i * 13, 9, GEEL if w is ik else LICHT, lijn="rechts")
        d.glad(296, 216, 18, (36, 48, 78)); [d.glad(280 + w["x"] / W * 32, 200 + w["y"] / W * 32, 2.2 if w is ik else 1.3, GEEL if w is ik else (150, 160, 190)) for w in self.wrm if not w["dood"] and math.dist((w["x"], w["y"]), (W / 2, W / 2)) < W * .52]


start(App, id='wurmwereld', naam='WURMWERELD', kleur=(60, 190, 140), uitleg='Word de langste worm van de wereld! Eet lichtjes en laat anderen tegen jou aan botsen. Raak je zelf een ander, dan ontplof je in lekkers voor de rest.', knop='Pijltjes = sturen, A = sprint (kost lengte), X = andere kleur')
