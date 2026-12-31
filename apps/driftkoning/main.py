"""DRIFTKONING 3D: een eigen app van ZAKBOY OS."""
from zak2 import *


import numpy as np
M = 1024
BANEN = [("Weide-ring", (96, 176, 84), (108, 190, 94), (98, 100, 112), (118, 190, 240), (206, 232, 248), [(180, 520), (170, 250), (330, 140), (560, 170), (640, 320), (820, 330), (880, 520), (800, 740), (560, 720), (460, 860), (260, 820)], "boom"),
         ("Zandpiste", (226, 186, 118), (216, 174, 104), (150, 112, 82), (250, 176, 104), (255, 226, 170), [(140, 600), (150, 300), (300, 150), (460, 240), (480, 430), (640, 480), (700, 260), (860, 200), (900, 460), (860, 780), (620, 860), (470, 700), (330, 860)], "cactus"),
         ("IJsmeer", (226, 238, 250), (212, 228, 244), (142, 176, 214), (120, 160, 214), (226, 238, 250), [(160, 480), (250, 200), (500, 130), (760, 170), (890, 380), (740, 510), (560, 430), (440, 560), (620, 700), (860, 740), (700, 900), (360, 880), (180, 740)], "den"),
         ("Lavaweg", (70, 40, 50), (82, 46, 52), (112, 98, 108), (54, 20, 40), (214, 84, 50), [(150, 700), (140, 400), (260, 330), (330, 160), (560, 130), (600, 330), (460, 440), (560, 580), (760, 480), (800, 200), (920, 330), (900, 760), (700, 880), (400, 760), (300, 880)], "rots"),
         ("Nachtstad", (32, 36, 66), (38, 42, 76), (72, 76, 100), (14, 16, 40), (86, 60, 130), [(140, 540), (140, 160), (400, 150), (420, 380), (600, 380), (620, 150), (880, 160), (890, 480), (700, 560), (720, 720), (900, 800), (780, 900), (460, 880), (440, 640), (300, 640), (260, 860), (150, 800)], "toren")]
NAMEN = ["Jij", "Bliksem", "Taart", "Kikker", "Moos", "Prins", "Zuster", "Bonk"]
KL = [(236, 96, 40), (248, 206, 50), (240, 120, 170), (64, 180, 90), (60, 190, 200), (140, 84, 208), (240, 240, 244), (58, 118, 220)]
PUNT = [10, 8, 6, 5, 4, 3, 2, 1]
BREED = 34


def glijd(p, n=14):
    """Een vloeiende lus door de punten."""
    u, L = [], len(p)
    for i in range(L):
        a, b, c, e = p[i - 1], p[i], p[(i + 1) % L], p[(i + 2) % L]
        for j in range(n):
            t = j / n
            u.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - e[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + e[q]) * t ** 3) for q in (0, 1)))
    s = [0]                                       # daarna even grote stappen
    for i in range(len(u)): s.append(s[-1] + math.dist(u[i], u[(i + 1) % len(u)]))
    N = int(s[-1] / 16); v = []; j = 0
    for i in range(N):
        w = s[-1] * i / N
        while s[j + 1] < w: j += 1
        t = (w - s[j]) / (s[j + 1] - s[j]); a, b = u[j], u[(j + 1) % len(u)]; v.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return v


def kartmodel(k):
    d = (44, 46, 58)
    return samen3(doos3(3, 3.6, 3.2, d, 0, -4, 4.1), doos3(3, 3.6, 3.2, d, 0, -4, -4.1), doos3(2.4, 3, 3, d, 0, 4.6, 4), doos3(2.4, 3, 3, d, 0, 4.6, -4), doos3(6, 2.4, 13, k, 1.2, 0, 0, meng(k, WIT, .25)), doos3(8, 1.2, 1.8, WIT, 5.6, -6), doos3(3.8, 3.4, 2.6, meng(k, ZWART, .3), 3.4, -1.6), doos3(3.2, 3, 3, (246, 206, 170), 6.4, -1.2, 0, k))


class App(Zak2):
    fps, standen = 30, ("Rustig", "Snel", "Razend")

    def begin(self): self.baan, self.punten = 0, [0] * 8; self.model = [kartmodel(k) for k in KL]; self.oog = Oog(230, 160, 78); self.laad()

    def laad(self):
        self.naam_b, g1, g2, weg, lucht, laag, p, self.ding = BANEN[self.baan]; self.lijn = L = glijd(p); self.n = len(L); self.rondes = max(3, math.ceil(7900 / (self.n * 16))); r = random.Random(self.baan + 5)
        s = pygame.Surface((M * 2, M * 2), 0, 32); s.fill(g1)        # de kaart is twee keer zo fijn als de wereld
        for i in range(16):
            for j in range(i % 2, 16, 2): s.fill(g2, (i * 128, j * 128, 128, 128))
        for _ in range(500): pygame.draw.circle(s, meng(g1, WIT if r.random() < .5 else ZWART, .1), (r.randrange(M * 2), r.randrange(M * 2)), r.randint(4, 12))
        for i in range(0, self.n): pygame.draw.circle(s, ROOD if i // 2 % 2 else WIT, (L[i][0] * 2, L[i][1] * 2), BREED * 2 + 9)
        for w in (0, .5):
            for i in range(self.n): a, b = L[i], L[(i + 1) % self.n]; pygame.draw.circle(s, weg, (2 * a[0] + (b[0] - a[0]) * w * 2, 2 * a[1] + (b[1] - a[1]) * w * 2), BREED * 2)
        self.richt = [math.atan2(L[(i + 1) % self.n][0] - L[i - 1][0], L[(i + 1) % self.n][1] - L[i - 1][1]) for i in range(self.n)]
        h = self.richt[0]; c, q = math.cos(h), math.sin(h)
        for i in range(-8, 8):
            for j in range(3): x, y = L[0][0] + c * i * 4.2 + q * (j * 4 - 6), L[0][1] - q * i * 4.2 + c * (j * 4 - 6); pygame.draw.rect(s, WIT if (i + j) % 2 else NACHT, (x * 2, y * 2, 10, 10))
        for i in range(self.n):                    # streep in het midden
            if i % 4 < 2: a, b = [q * 2 for q in L[i]], [q * 2 for q in L[(i + 1) % self.n]]; pygame.draw.line(s, meng(weg, WIT, .45), a, b, 5)
        s = pygame.transform.smoothscale(pygame.transform.smoothscale(s, (M, M)), (M * 2, M * 2))      # zachte randen: van dichtbij geen blokjes
        self.vel = pygame.surfarray.array2d(s).astype(np.uint32).ravel(); self.mini = None
        self.op_weg = np.zeros((M, M), bool); t = pygame.Surface((M, M), 0, 8); [pygame.draw.circle(t, 1, q, BREED + 6) for q in L]; self.op_weg = pygame.surfarray.array2d(t) > 0
        self.turbo_p = [i for i in range(self.n // 5, self.n, self.n // 4)]
        self.kist = [[L[i][0] + math.cos(self.richt[i]) * z, L[i][1] - math.sin(self.richt[i]) * z, 0] for i in range(self.n // 6, self.n - 6, self.n // 5) for z in (-20, 0, 20)]
        self.deco = []
        while len(self.deco) < 46:
            x, y = r.randrange(20, M - 20), r.randrange(20, M - 20)
            if min(raakt(x, y, a, b, BREED + 24) for a, b in L) == 0 and not any(raakt(x, y, a, b, BREED + 22) for a, b in L): self.deco.append((x, y, .8 + r.random() * .6))
        self.karts = []
        for i in range(8):
            plek = 7 - i if i else 0; plek = {0: 7}.get(i, i - 1); q = -(2 + plek // 2 * 1.6 + plek % 2 * .8); j = int(q); a = L[j]; h = self.richt[j]; z = 13 if plek % 2 else -13
            self.karts.append(dict(i=i, x=a[0] + math.cos(h) * z, y=a[1] - math.sin(h) * z, h=h, v=0, w=j % self.n, ronde=-1, dr=0, lad=0, tur=0, tol=0, schild=0, truc=None, klaar=0, baan=z, kun=.93 + .012 * ((i * 5) % 7), stuur=0, tt=rnd() * 6))
        self.olie, self.raket = [], []; self.telt = 3.6; self.t = 0; self.over = 0; self.melding, self.meld_t = "", 0; self.bh = self.karts[0]["h"]; self.uitslag = None

    def ver(self, k): return k["ronde"] * self.n + k["w"]

    def rang(self): return sorted(self.karts, key=lambda k: (k["klaar"] or 9999, -self.ver(k)))

    def zeg(self, t): self.melding, self.meld_t = t, 1.4

    def tollen(self, k):
        if k["schild"] > 0: k["schild"] = 0; return
        if k["tol"] <= 0: k["tol"] = 1.1; k["dr"] = k["lad"] = k["tur"] = 0; k["i"] or self.piep(300, .4, "blok", 90)

    def truc(self, k):
        t, k["truc"] = k["truc"], None
        if not k["i"]: self.piep(520, .12, "sinus", 900)
        if t == "turbo": k["tur"] = 1.5
        if t == "schild": k["schild"] = 7
        if t == "olie": self.olie.append([k["x"] - math.sin(k["h"]) * 16, k["y"] - math.cos(k["h"]) * 16, k["i"], .6])
        if t == "raket": self.raket.append([k["x"] + math.sin(k["h"]) * 14, k["y"] + math.cos(k["h"]) * 14, k["h"], k["i"], 4, k["w"]])

    def stuur_kart(self, k, dt, gas, rem, dx, drift):
        """Een stap van een kart. Mens en computer rijden met precies dezelfde regels."""
        top = [128, 150, 172][self.stand] * (k["kun"] if k["i"] else 1); xi, yi = int(k["x"]) & 1023, int(k["y"]) & 1023; weg = self.op_weg[xi, yi]
        if k["tol"] > 0: k["tol"] -= dt; gas = rem = drift = False; dx = 0; k["v"] *= 1 - 2.2 * dt
        if k["tur"] > 0: k["tur"] -= dt; top *= 1.38; k["v"] += 260 * dt
        elif not weg: top *= .5
        if gas and k["v"] < top: k["v"] += (top - k["v"]) * 1.15 * dt + 14 * dt
        else: k["v"] -= (k["v"] - (top if gas else 0)) * (1.6 if gas else .8) * dt
        if rem: k["v"] = max(-24, k["v"] - 190 * dt)
        if drift and not k["dr"] and dx and k["v"] > top * .5: k["dr"] = dx; k["lad"] = 0
        if k["dr"] and (not drift or k["v"] < 50):
            if k["lad"] > .75: k["tur"] = 1.2 if k["lad"] > 1.6 else .6; k["i"] or self.piep(400, .25, "sinus", 1100)
            k["dr"] = 0
        k["stuur"] += (dx - k["stuur"]) * min(1, dt * 9); g = min(1, abs(k["v"]) / 60) * (1 if k["v"] >= 0 else -1); glad = .82 if self.baan == 2 else 1
        if k["dr"]: k["lad"] += dt * (1.15 if dx == k["dr"] else .7); k["h"] += (k["dr"] * 1.45 + k["stuur"] * .95) * g * dt
        else: k["h"] += k["stuur"] * 1.75 * glad * g * dt
        k["x"] = klem(k["x"] + math.sin(k["h"]) * k["v"] * dt, 8, M - 8); k["y"] = klem(k["y"] + math.cos(k["h"]) * k["v"] * dt, 8, M - 8); k["schild"] -= dt
        b, w = 1e9, k["w"]
        for q in range(-3, 9):
            j = (k["w"] + q) % self.n; a = raakt_ver(k, self.lijn[j])
            if a < b: b, w = a, j
        if b > 200 ** 2 or b > 90 ** 2 and k["i"]:            # helemaal weg: terug op de baan
            a = self.lijn[k["w"]]; k.update(x=a[0], y=a[1], h=self.richt[k["w"]], v=20)
        elif w != k["w"]:
            if k["w"] - w > self.n / 2:
                k["ronde"] += 1
                if k["ronde"] == self.rondes and not k["klaar"]: k["klaar"] = self.t; k["i"] or self.zeg("Finish!")
                elif not k["i"] and k["ronde"]: self.zeg("Laatste ronde!" if k["ronde"] == self.rondes - 1 else f"Ronde {k['ronde'] + 1}"); self.piep(880, .25, "sinus")
            elif w - k["w"] > self.n / 2: k["ronde"] -= 1
            k["w"] = w
        for q in self.turbo_p:
            if raakt(k["x"], k["y"], *self.lijn[q], 17) and k["tur"] < .5: k["tur"] = .9; k["i"] or self.piep(500, .2, "sinus", 1000)
        for q in self.kist:
            if q[2] <= 0 and raakt(k["x"], k["y"], q[0], q[1], 13):
                q[2] = 5
                if not k["truc"]: achter = self.rang().index(k); k["truc"] = kies(["turbo", "raket", "turbo", "raket", "schild"] if achter > 3 else ["olie", "schild", "turbo", "olie", "raket"]); k["i"] or self.piep(800, .15, "sinus", 1200)

    def computer(self, k, dt):
        L, n = self.lijn, self.n; k["tt"] -= dt; w = k["w"]; vooruit = 4 + int(k["v"] / 42)
        if k["tt"] < 0: k["tt"] = 1.5 + rnd() * 3; k["baan"] = random.uniform(-20, 20)
        for o in self.olie:
            if raakt(o[0], o[1], *L[(w + 5) % n], 40): h = self.richt[(w + 5) % n]; z = (o[0] - L[(w + 5) % n][0]) * math.cos(h) - (o[1] - L[(w + 5) % n][1]) * math.sin(h); k["baan"] = -17 if z > 0 else 17
        j = (w + vooruit) % n; h = self.richt[j]; tx, ty = L[j][0] + math.cos(h) * k["baan"], L[j][1] - math.sin(h) * k["baan"]
        e = (math.atan2(tx - k["x"], ty - k["y"]) - k["h"] + math.pi) % 6.2832 - math.pi; bocht = (self.richt[(w + 9) % n] - self.richt[w] + math.pi) % 6.2832 - math.pi
        if k["truc"] and rnd() < dt * .5: self.truc(k)
        self.stuur_kart(k, dt, abs(e) < 1 or k["v"] < 60, abs(e) > .8 and k["v"] > 100, 1 if e > .06 else -1 if e < -.06 else 0, abs(bocht) > .7 and e * bocht > 0 and abs(e) > .12)
        verschil = self.ver(k) - self.ver(self.karts[0]); k["v"] *= 1 - klem(verschil / 60, -.6, .9) * .12 * dt * (1 if self.stand < 2 else .6)

    def stap(self, dt, nieuw):
        ik = self.karts[0]; self.meld_t -= dt
        if self.uitslag:
            self.over += dt
            if self.over > .6 and ("a" in nieuw or "start" in nieuw):
                if self.baan == 4: pl = sorted(range(8), key=lambda i: -self.punten[i]).index(0) + 1; self.score = self.punten[0]; self.data["_stand"] = self.stand; return self.af(f"{pl}e IN DE BEKER" if pl > 1 else "DE BEKER IS VAN JOU!", pl <= 3)
                self.baan += 1; self.laad()
            return
        o = self.telt; self.telt -= dt
        if self.telt > 0:
            if int(o) != int(self.telt) and o < 4: self.piep(440, .12, "sinus")
            if "a" in nieuw and .9 < self.telt < 1.5: ik["tur"] = .8       # precies op tijd gas = snelle start
            return
        if o > 0: self.piep(880, .35, "sinus"); self.zeg("Rijden!")
        self.t += dt; v = self.vast
        if ik["klaar"]:
            self.over += dt; self.computer(ik, dt)
            if self.over > 2.6:
                r = self.rang(); self.uitslag = [k["i"] for k in r]; self.over = 0
                for p, k in enumerate(r): self.punten[k["i"]] += PUNT[p]
                return
        else:
            if "y" in nieuw and ik["truc"]: self.truc(ik)
            self.stuur_kart(ik, dt, "a" in v, "b" in v, self.dx, "x" in v or "r" in v)
        for k in self.karts[1:]: self.computer(k, dt)
        for i, a in enumerate(self.karts):
            for b in self.karts[i + 1:]:
                x, y = b["x"] - a["x"], b["y"] - a["y"]; q = x * x + y * y
                if 0 < q < 144: q = math.sqrt(q); s = (12 - q) / 2 / q; a["x"] -= x * s; a["y"] -= y * s; b["x"] += x * s; b["y"] += y * s
        for q in self.kist: q[2] -= dt
        for q in self.olie[:]:
            q[3] -= dt
            for k in self.karts:
                if (q[3] < 0 or k["i"] != q[2]) and raakt(k["x"], k["y"], q[0], q[1], 11): self.tollen(k); self.olie.remove(q); break
        for q in self.raket[:]:
            q[4] -= dt; w = min(range(q[5] - 2, q[5] + 8), key=lambda j: raakt_ver(dict(x=q[0], y=q[1]), self.lijn[j % self.n])) % self.n; q[5] = w; tx, ty = self.lijn[(w + 3) % self.n]
            for k in self.karts:
                if k["i"] != q[3] and raakt(k["x"], k["y"], q[0], q[1], 80) and math.sin(q[2]) * (k["x"] - q[0]) + math.cos(q[2]) * (k["y"] - q[1]) > 0: tx, ty = k["x"], k["y"]
            q[2] += klem((math.atan2(tx - q[0], ty - q[1]) - q[2] + math.pi) % 6.2832 - math.pi, -5 * dt, 5 * dt); q[0] += math.sin(q[2]) * 270 * dt; q[1] += math.cos(q[2]) * 270 * dt
            if q[4] < 0: self.raket.remove(q); continue
            for k in self.karts:
                if k["i"] != q[3] and raakt(k["x"], k["y"], q[0], q[1], 12): self.tollen(k); q[3] or self.zeg("Raak!"); self.raket.remove(q); break
        self.bh += ((ik["h"] - self.bh + math.pi) % 6.2832 - math.pi) * min(1, dt * 7)

    # --- tekenen
    def lucht(self, d):
        b = BANEN[self.baan]; d.verloop(0, 80, b[4], b[5]); r = random.Random(self.baan)
        if self.baan == 4: [d.glad(r.random() * 320, r.random() * 60, .8, WIT) for _ in range(40)]
        for laag, h, m in ((0, 26, .3), (1, 14, .65)):
            x = 0; pt = [(0, 80)]; k = meng(b[5], b[1], m)
            if self.baan == 4:
                while x < 320: w = r.randint(12, 26); w = min(w, 320 - x); y = 80 - r.random() * h - 6; pt += [(x, y), (x + w, y)]; x += w
            else: f = r.random() * 6; pt += [(x, 78 - (h * (.5 + .5 * math.sin(x / 320 * 6.2832 * (3 + laag) + f)) * (.6 + .4 * math.sin(x / 320 * 6.2832 + f)))) for x in range(0, 321, 4)]
            d.vlak(pt + [(320, 80)], k)

    def plant(self, v):
        s = self.ding
        if s == "boom": v.vak(17, 34, 6, 14, (120, 80, 50), 1); v.bol(20, 21, 16, 17, (54, 132, 66)); v.bol(16, 15, 9, 8, (86, 168, 84))
        if s == "cactus": v.been(20, 8, 20, 46, (70, 140, 80), 9); v.been(8, 20, 8, 30, (70, 140, 80), 6); v.been(8, 30, 20, 32, (70, 140, 80), 6); v.been(32, 14, 32, 25, (70, 140, 80), 6); v.been(32, 25, 20, 27, (70, 140, 80), 6)
        if s == "den": v.vak(17, 38, 6, 10, (110, 80, 60), 1); [v.vorm([(20 - q * 5 - 4, 18 + q * 11), (20, q * 9), (24 + q * 5, 18 + q * 11)], (48, 110, 100)) for q in (2, 1, 0)]; v.vorm([(14, 13), (20, 0), (26, 13)], WIT)
        if s == "rots": v.vorm([(2, 48), (8, 22), (18, 8), (30, 18), (38, 48)], (92, 62, 72)); v.vorm([(18, 8), (30, 18), (38, 48), (22, 48)], (64, 42, 54)); v.lijn(14, 48, 17, 30, (255, 120, 50), 2)
        if s == "toren": v.vak(6, 2, 28, 46, (54, 60, 104), 1); [v.vak(10 + i * 8, 7 + j * 8, 4, 4, (255, 214, 110) if (i * 3 + j * 5) % 4 else (80, 86, 130), .5) for i in range(3) for j in range(5)]

    def grond(self, d, ik, h):
        """De baan plat neerleggen: per punt op het scherm uitrekenen welk stukje kaart daar ligt."""
        W, H = (213, 54) if self.zuinig else (320, 81); q = 320 / W
        if getattr(self, "_rek", None) is None or self._vel.get_width() != W:
            y = (np.arange(H, dtype=np.float32) + .5) * 2 * q; z = 18 * 230 / y; x = (np.arange(W, dtype=np.float32) + .5)[:, None] * q - 160
            self._rek = z[None, :], x * (z / 230)[None, :]; self._vel = pygame.Surface((W, H), 0, 32)
        Z, X = self._rek; c, s = math.cos(h), math.sin(h); u = ((X * c + Z * s + self.oog.x) * 2).astype(np.int32); v = ((Z * c - X * s + self.oog.z) * 2).astype(np.int32)
        a = self.vel[((u & 2047) << 11) + (v & 2047)]; buiten = (u | v) & ~2047 != 0
        if buiten.any(): a[buiten] = self._vel.map_rgb(BANEN[self.baan][1])
        pygame.surfarray.blit_array(self._vel, a); d.s.blit(pygame.transform.smoothscale(self._vel, (320 * d.f, 162 * d.f)), (d.ox, d.oy + 78 * d.f))

    def teken(self, d):
        ik = self.karts[0]; h = self.bh + (math.pi if "l" in self.vast and self.modus == "spel" else 0); o = self.oog; o.zet(ik["x"] - math.sin(h) * 34, 18, ik["y"] - math.cos(h) * 34, h)
        self.achter(d, "lucht%d" % self.baan, self.lucht, (h / 6.2832 * 640) % 320); self.grond(d, ik, h); tm = pygame.time.get_ticks() / 1000; ding = []
        def zie(x, y, hg, fn, ver=620):
            p = o.punt(x, hg, y)
            if p and p[2] < ver and -60 < p[0] < 380: ding.append((p[2], p, fn))
        for x, y, m in self.deco: zie(x, y, 0, lambda p, m=m: self.plaat(d, "plant%d" % self.baan, p[0], p[1] - 24 * m * 26 / p[2] * 6, 40, 48, self.plant, schaal=max(.06, round(m * 156 / p[2], 1 if p[2] < 120 else 2))) if p[2] > 12 else None)
        for q in self.kist:
            if q[2] <= 0:
                def kist(v): v.vak(1, 1, 22, 22, (250, 170, 40), 4); v.vak(3, 3, 18, 18, (255, 214, 90), 3); v.tekst("?", 12, 2, 15, (190, 90, 20), lijn="midden")
                zie(q[0], q[1], 6 + math.sin(tm * 4 + q[0]) * 1.4, lambda p: self.plaat(d, "kist", p[0], p[1], 24, 24, kist, schaal=max(.05, round(100 / p[2], 2))), 420)
        for q in self.olie: zie(q[0], q[1], .2, lambda p: self.plaat(d, "olie", p[0], p[1], 30, 10, lambda v: (v.bol(15, 5, 14, 4.4, (30, 24, 44)), v.bol(11, 4, 4, 1.2, (120, 90, 170))), schaal=max(.05, round(150 / p[2], 2))), 320)
        for q in self.raket: zie(q[0], q[1], 5, lambda p: (d.glad(p[0], p[1], 900 / p[2], (255, 150, 50)), d.glad(p[0], p[1], 500 / p[2], ROOD)), 500)
        for q in self.turbo_p:
            (x, y), g = self.lijn[q], self.richt[q]; c, s = math.cos(g), math.sin(g); pt = [o.punt(x + c * a + s * b, .1, y - s * a + c * b) for a, b in ((-13, -8), (0, 6), (13, -8), (13, 0), (0, 14), (-13, 0))]
            if None not in pt and pt[0][2] < 420: d.vlak([(p[0], p[1]) for p in pt], (90, 230, 250) if int(tm * 6) % 2 else (250, 240, 120))
        for k in self.karts:
            def kart(p, k=k):
                r = 9 * 230 / p[2]; pygame.draw.ellipse(d.s, meng(BANEN[self.baan][3], ZWART, .45), (*d.p(p[0] - r, p[1] - r * .28), round(2 * r * d.f), round(r * .6 * d.f)))
                if p[2] > (170 if self.zuinig else 330): d.blok(p[0] - r * .7, p[1] - r, r * 1.4, r, KL[k["i"]]); return
                o.model(d, self.model[k["i"]], k["x"], 0, k["y"], k["h"] + k["dr"] * .32 + k["stuur"] * .1 + (k["tol"] * 11 if k["tol"] > 0 else 0), k["stuur"] * -.06)
                if k["tur"] > 0: [(d.glad(p[0] + q * r * .3, p[1] - r * .3, r * (.13 + rnd() * .07), (255, 150, 40)), d.glad(p[0] + q * r * .3, p[1] - r * .3, r * .07, (255, 250, 190))) for q in (-1, 1)]      # twee uitlaten
                if k["dr"] and k["lad"] > .75: [d.glad(p[0] + (rnd() - .5) * r * 2, p[1] - rnd() * r * .5, 1.4, (90, 200, 255) if k["lad"] < 1.6 else (255, 150, 40)) for _ in range(4)]
                if k["schild"] > 0: gfxdraw.aacircle(d.s, *d.p(p[0], p[1] - r * .5), round(r * 1.2 * d.f), (120, 230, 255)); gfxdraw.aacircle(d.s, *d.p(p[0], p[1] - r * .5), round(r * 1.2 * d.f) - 1, (120, 230, 255))
            zie(k["x"], k["y"], 0, kart)
        for _, p, f in sorted(ding, key=lambda q: -q[0]): f(p)
        r = self.rang(); pl = r.index(ik) + 1; d.schim(f"{pl}e", 34, 196, 30, GEEL if pl < 4 else WIT); d.schim(f"Ronde {klem(ik['ronde'] + 1, 1, self.rondes)}/{self.rondes}", 8, 4, 12, lijn="links"); d.schim(tijd(self.t), 160, 4, 12)
        if self.mini is None or self.mini.get_width() != 56 * d.f:
            v = pygame.Surface((56 * d.f * 3,) * 2, pygame.SRCALPHA); v.fill((255, 255, 255, 0)); s = 56 * d.f * 3 / M; pygame.draw.lines(v, WIT, True, [(a * s, (M - b) * s) for a, b in self.lijn], 9); self.mini = pygame.transform.smoothscale(v, (56 * d.f,) * 2)
        d.s.blit(self.mini, d.p(260, 4)); s = 56 / M
        for k in r[::-1]: d.glad(260 + k["x"] * s, 4 + (M - k["y"]) * s, 2.8 if not k["i"] else 1.9, KL[k["i"]])
        d.vlak([(280, 196), (314, 196), (314, 230), (280, 230)], NACHT); self.plaat(d, ("truc", ik["truc"]), 297, 213, 30, 30, lambda v: truc_beeld(v, ik["truc"])); d.meter(230, 220, 44, 8, max(0, ik["v"]) / 200, CYAAN)
        if self.telt > 0: d.schim(str(int(self.telt)) if self.telt >= 1 else "Klaar...", 160, 60, 40 if self.telt >= 1 else 24, GEEL); d.schim(self.naam_b, 160, 28, 16)
        elif self.meld_t > 0: d.schim(self.melding, 160, 40, 24, GEEL)
        if self.uitslag:
            d.waas(110); d.vlak([(40, 22), (280, 22), (280, 220), (40, 220)], NACHT); d.mid(self.naam_b, 26, 16, GEEL)
            for j, i in enumerate(self.uitslag): y = 50 + j * 18; d.glad(58, y + 7, 5, KL[i]); d.tekst(f"{j + 1}.  {NAMEN[i]}", 70, y, 12, GEEL if not i else WIT); d.tekst(f"+{PUNT[j]}   {self.punten[i]}", 266, y, 12, LICHT, lijn="rechts")
            d.mid("A = volgende baan" if self.baan < 4 else "A = de beker!", 200, 12)


def raakt_ver(k, p): return (k["x"] - p[0]) ** 2 + (k["y"] - p[1]) ** 2


def truc_beeld(v, t):
    if t == "turbo": v.vorm([(17, 2), (6, 17), (14, 17), (11, 28), (24, 12), (16, 12)], GEEL)
    if t == "raket": v.vorm([(15, 2), (21, 11), (21, 22), (9, 22), (9, 11)], ROOD); v.rond(15, 13, 3, WIT); v.vorm([(9, 17), (4, 26), (9, 22)], ORANJE); v.vorm([(21, 17), (26, 26), (21, 22)], ORANJE); v.vorm([(11, 22), (15, 29), (19, 22)], GEEL)
    if t == "olie": v.bol(15, 19, 12, 7, (110, 80, 160)); v.vorm([(15, 3), (22, 17), (8, 17)], (110, 80, 160)); v.bol(11, 18, 3, 2, (190, 160, 230))
    if t == "schild": v.rond(15, 15, 12, (90, 200, 250), 2.4); v.rond(15, 15, 5, (190, 240, 255))
    if not t: v.rond(15, 15, 2, GRIJS)


start(App, id='driftkoning', naam='DRIFTKONING 3D', kleur=(226, 62, 56), uitleg='Kart-race in 3D tegen zeven anderen. Vijf banen, elk drie of meer rondes, en punten voor de beker. Drift door de bocht voor een turbo en pak kisten met trucjes!', knop='A = gas, B = rem, X of R vasthouden = driften, Y = trucje, L = omkijken')
