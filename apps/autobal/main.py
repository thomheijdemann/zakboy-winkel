"""AUTOBAL: een eigen app van ZAKBOY OS."""
from zak2 import *


PLOEG = [("Blauwe Bliksems", (58, 118, 220)), ("Polderpaarden", (64, 180, 90)), ("Hete Banden", (240, 140, 40)), ("Paarse Pijlen", (140, 84, 208)), ("IJskoud FC", (60, 190, 200)), ("De Kampioenen", (226, 62, 56))]
VX, VY, VB, VH, DOEL = 24, 34, 592, 372, 62           # het veld, groter dan het scherm
EXTRA = [("Snelle motor", "top", "Je hebt een hogere topsnelheid"), ("Grote tank", "tank", "Je turbo gaat langer mee"), ("Zware bumper", "kracht", "De bal vliegt harder weg"), ("Betere banden", "grip", "Je draait sneller")]


class App(Zak2):
    fps = 40

    def begin(self): self.nr, self.beter, self.kies_, self.keus = 1, dict(top=0, tank=0, kracht=0, grip=0), None, 0; self.score = 0; self.wedstrijd()

    def wedstrijd(self): self.goals, self.klok_, self.extra = [0, 0], 90.0, False; self.pads = [[VX + VB * a, VY + VH * b, 0] for a in (.12, .5, .88) for b in (.14, .86)]; self.aftrap()

    def aftrap(self):
        mx, my = VX + VB / 2, VY + VH / 2; self.bal = [mx, my, 0, 0, 0, 0]; self.wacht = 1.6; self.goal_t = 0; self.sporen = getattr(self, "sporen", [])[-60:]
        self.autos = [dict(i=i, t=i // 2, x=mx + (-1 if i < 2 else 1) * (150 + 60 * (i % 2)), y=my + (-46 if i % 2 else 34) + random.uniform(-14, 14), h=0 if i < 2 else math.pi, vx=0, vy=0, tur=60, fo=0, ft=0, z=0, vz=0, tt=0, dood=0) for i in range(4)]; self.cx = getattr(self, "cx", 100); self.cy = getattr(self, "cy", 60)

    def rij(self, a, dt, wil, gas, turbo, rem, sprong):
        """wil = de hoek waar je heen wilt (of None). Mens en computer: zelfde regels."""
        b = self.beter if a["i"] == 0 else dict(top=a["t"] * self.nr * .35, tank=0, kracht=a["t"] * self.nr * .25, grip=0); v = a["vx"] * math.cos(a["h"]) + a["vy"] * math.sin(a["h"]); top = 150 + 13 * b["top"]
        if wil is not None: e = (wil - a["h"] + math.pi) % 6.2832 - math.pi; s = (4.3 + b["grip"] * .7) * (1.6 if rem else 1); a["h"] += klem(e, -s * dt, s * dt)
        tu = turbo and a["tur"] > 0 and gas
        if tu: a["tur"] -= 34 / (1 + b["tank"] * .35) * dt; top *= 1.55
        a["tu"] = tu; f = 420 if tu else 260; c, s = math.cos(a["h"]), math.sin(a["h"])
        if gas and v < top: a["vx"] += c * f * dt; a["vy"] += s * f * dt
        zij = -a["vx"] * s + a["vy"] * c; g = min(1, dt * (2.4 if rem else 7)); a["vx"] += s * zij * g; a["vy"] -= c * zij * g; w = 1 - dt * (2.6 if rem else .9 if gas else 1.7); a["vx"] *= w; a["vy"] *= w
        if sprong and a["z"] <= 0: a["vz"] = 130; a["i"] or self.piep(300, .1, "sinus", 600)
        a["vz"] -= 420 * dt; a["z"] = max(0, a["z"] + a["vz"] * dt); a["x"] += a["vx"] * dt; a["y"] += a["vy"] * dt
        for q, v0, L, r in (("x", VX, VB, 9), ("y", VY, VH, 9)):
            if a[q] < v0 + r or a[q] > v0 + L - r:
                if q == "x" and abs(a["y"] - VY - VH / 2) < DOEL / 2 + 8: a["x"] = klem(a["x"], VX - 14, VX + VB + 14); continue
                a[q] = klem(a[q], v0 + r, v0 + L - r); a["v" + q] *= -.4
        a["tur"] = min(100, a["tur"] + dt * 4)
        for p in self.pads:
            if p[2] <= 0 and raakt(p[0], p[1], a["x"], a["y"], 16) and a["tur"] < 95: p[2] = 7; a["tur"] = 100; a["i"] or self.piep(600, .15, "sinus", 1100)
        if tu and rnd() < .6: self.vonken.append([a["x"] - c * 10, a["y"] - s * 10, -c * 40, -s * 40, .3, kies([ORANJE, GEEL]), 0])

    def denk(self, a, dt):
        b, ik = self.bal, a["t"]; r = 1 if ik == 0 else -1; doel = VX + (VB if ik == 0 else 0); eigen = VX + (0 if ik == 0 else VB); my = VY + VH / 2; maat = next(q for q in self.autos if q["t"] == ik and q is not a); a["tt"] -= dt
        kun = .42 + .1 * self.nr if ik else .75; t = min(1.1, math.dist((a["x"], a["y"]), b[:2]) / 190); bx, by = b[0] + b[2] * t, klem(b[1] + b[3] * t, VY + 10, VY + VH - 10); dichtst = math.dist((a["x"], a["y"]), b[:2]) <= math.dist((maat["x"], maat["y"]), b[:2]) + (20 if a["i"] % 2 else 0)
        L = math.dist((doel, my), (bx, by)) or 1; ax, ay = bx - (doel - bx) / L * 20, by - (my - by) / L * 20                 # achter de bal gaan staan
        if not dichtst: tx, ty = (eigen + bx) / 2, my + (by - my) * .5
        elif (a["x"] - bx) * r > -4: tx, ty = bx - r * 46, by + (30 if a["y"] > by else -30)
        elif math.dist((a["x"], a["y"]), (ax, ay)) < 20: tx, ty = bx + r * 20, by + (by - ay)
        else: tx, ty = ax, ay
        a["ft"] -= dt
        if a["ft"] <= 0: a["ft"] = random.uniform(.3, .8); a["fo"] = random.uniform(-1, 1) * (1 - kun) * 1.3          # niemand stuurt altijd precies goed
        w = math.atan2(ty - a["y"], tx - a["x"]) + a["fo"]; e = abs((w - a["h"] + math.pi) % 6.2832 - math.pi); v = math.dist((tx, ty), (a["x"], a["y"]))
        self.rij(a, dt * (.82 + .18 * kun), w, v > 14, e < .4 and v > 60 and dichtst and a["tur"] > 20 + 40 * (1 - kun), e > 1.4, dichtst and b[4] > 16 and v < 46 and rnd() < dt * 5 * kun)

    def stap(self, dt, nieuw):
        if self.kies_ is not None:
            for k in nieuw:
                if k in ("op", "neer"): self.keus = (self.keus + (1 if k == "neer" else -1)) % len(self.kies_)
                if k == "a" and self.kies_: self.beter[self.kies_[self.keus][1]] += 1; self.kies_ = None; self.nr += 1; self.piep(700, .3, "sinus", 1300); self.wedstrijd(); return
            return
        a, b = self.autos[0], self.bal; self.cx += (klem(a["x"] * .6 + b[0] * .4 - 160, 0, 320) - self.cx) * min(1, dt * 5); self.cy += (klem(a["y"] * .6 + b[1] * .4 - 129, -4, 210) - self.cy) * min(1, dt * 5)
        for p in self.pads: p[2] -= dt
        if self.wacht > 0:
            o = self.wacht; self.wacht -= dt
            if self.wacht <= 0: self.piep(880, .3, "sinus")
            return
        if self.goal_t:
            self.goal_t -= dt
            if self.goal_t <= 0:
                self.goal_t = 0
                if self.extra or self.klok_ <= 0 and self.goals[0] != self.goals[1]: return self.eind_()
                self.aftrap()
            return self.rol_bal(dt, False)
        self.klok_ -= dt
        if self.klok_ <= 0 and not self.extra:
            if self.goals[0] != self.goals[1]: return self.eind_()
            self.extra = True; self.piep(500, .4, "sinus", 900)
        wil = math.atan2(self.dy, self.dx) if self.dx or self.dy else None; self.rij(a, dt, wil, wil is not None or "a" in self.vast, "a" in self.vast, "b" in self.vast, "x" in nieuw)
        for q in self.autos[1:]: self.denk(q, dt)
        for i, p in enumerate(self.autos):
            for q in self.autos[i + 1:]:
                x, y = q["x"] - p["x"], q["y"] - p["y"]; L = math.hypot(x, y)
                if 0 < L < 19 and abs(p["z"] - q["z"]) < 12: x, y, s = x / L, y / L, (19 - L) / 2; p["x"] -= x * s; p["y"] -= y * s; q["x"] += x * s; q["y"] += y * s; v = (p["vx"] - q["vx"]) * x + (p["vy"] - q["vy"]) * y; v > 0 and (p.update(vx=p["vx"] - x * v * .8, vy=p["vy"] - y * v * .8), q.update(vx=q["vx"] + x * v * .8, vy=q["vy"] + y * v * .8))
        self.rol_bal(dt, True)

    def rol_bal(self, dt, telt):
        b = self.bal; my = VY + VH / 2
        for a in self.autos if telt else ():
            x, y = b[0] - a["x"], b[1] - a["y"]; L = math.hypot(x, y) or 1
            if L < 21 and abs(b[4] - a["z"]) < 20:
                x, y = x / L, y / L; b[0], b[1] = a["x"] + x * 21, a["y"] + y * 21; v = (a["vx"] - b[2]) * x + (a["vy"] - b[3]) * y; k = 1.02 + .1 * (self.beter["kracht"] if a["i"] == 0 else self.nr * .2 * a["t"])
                if v > 0:
                    b[2] += x * v * k; b[3] += y * v * k; b[5] = max(b[5], v * .32 + (60 if a["z"] > 2 else 0)); a["vx"] -= x * v * .25; a["vy"] -= y * v * .25; self.piep(200 + v, .07, "sinus", 120); v > 160 and self.boem(b[0], b[1], WIT, 8, 80)
        L = math.hypot(b[2], b[3])
        if L > 330: b[2] *= 330 / L; b[3] *= 330 / L
        b[0] += b[2] * dt; b[1] += b[3] * dt; b[5] -= 300 * dt; b[4] += b[5] * dt; w = 1 - dt * (.62 if b[4] <= .5 else .2); b[2] *= w; b[3] *= w
        if b[4] < 0: b[4] = 0; b[5] = -b[5] * .6 if b[5] < -30 else 0
        if not VY + 12 < b[1] < VY + VH - 12: b[1] = klem(b[1], VY + 12, VY + VH - 12); b[3] *= -.85; telt and self.piep(180, .05, "sinus")
        in_doel = abs(b[1] - my) < DOEL / 2 and b[4] < 40
        if not VX + 12 < b[0] < VX + VB - 12:
            if not in_doel: b[0] = klem(b[0], VX + 12, VX + VB - 12); b[2] *= -.85
            elif not VX - 4 < b[0] < VX + VB + 4 and telt:
                w = 0 if b[0] > 300 else 1; self.goals[w] += 1; self.goal_t = 2.2; self.wie = w; self.score += 100 * (w == 0); [self.boem(b[0], b[1], PLOEG[0 if w == 0 else self.nr][1], 30, 190) for _ in range(3)]; [self.piep(h, .3 + i * .1, "sinus") for i, h in enumerate((523, 659, 784) if w == 0 else (300, 250, 200))]
                for a in self.autos: q = math.atan2(a["y"] - b[1], a["x"] - b[0]); s = max(0, 260 - math.dist((a["x"], a["y"]), b[:2])); a["vx"] += math.cos(q) * s; a["vy"] += math.sin(q) * s
            b[0] = klem(b[0], VX - 16, VX + VB + 16)
        for a in self.autos if not telt else (): a["x"] = klem(a["x"] + a["vx"] * dt, VX + 9, VX + VB - 9); a["y"] = klem(a["y"] + a["vy"] * dt, VY + 9, VY + VH - 9); a["vx"] *= .95; a["vy"] *= .95

    def eind_(self):
        if self.goals[0] < self.goals[1]: return self.af(f"VERLOREN MET {self.goals[0]}-{self.goals[1]}")
        self.score += 200
        if self.nr == 5: return self.af("KAMPIOEN!", True)
        self.kies_ = random.sample(EXTRA, 3); self.keus = 0

    # --- tekenen
    def veld(self, d):
        """Het hele veld op een groot vel."""
        B, Hh = VX * 2 + VB, VY * 2 + VH + 10; s = pygame.Surface((B * d.f, Hh * d.f)); v = Verf(s, d.f); v.vul((26, 32, 44)); r = random.Random(1)
        for i in range(700): v.rond(r.random() * B, r.random() * Hh, 2.4, meng(kies(KLEUREN), (26, 32, 44), .45))
        v.vak(VX - 6, VY - 6, VB + 12, VH + 12, (60, 70, 92), 8); g = (58, 150, 84)
        for i in range(8): v.blok(VX + i * VB / 8, VY, VB / 8, VH, g if i % 2 else meng(g, WIT, .07))
        for x, k in ((VX - 22, PLOEG[0][1]), (VX + VB, PLOEG[self.nr][1])): v.vak(x, VY + VH / 2 - DOEL / 2, 22, DOEL, meng(k, ZWART, .25), 3); [v.lijn(x + i * 5.5, VY + VH / 2 - DOEL / 2, x + i * 5.5, VY + VH / 2 + DOEL / 2, meng(k, WIT, .4), .7) for i in range(5)]
        w = (214, 240, 220); v.rand(VX + 2, VY + 2, VB - 4, VH - 4, w, 2); v.blok(VX + VB / 2 - 1, VY, 2, VH, w); v.rond(VX + VB / 2, VY + VH / 2, 46, w, 2); v.rond(VX + VB / 2, VY + VH / 2, 4, w); [v.rand(x, VY + VH / 2 - 70, 60, 140, w, 2) for x in (VX, VX + VB - 60)]
        [v.blok(x, VY + VH / 2 - DOEL / 2, 3, DOEL, k) for x, k in ((VX, PLOEG[0][1]), (VX + VB - 3, PLOEG[self.nr][1]))]; return s.convert() if pygame.display.get_surface() else s

    def auto(self, v, k):
        v.vak(3, 3, 6, 4, NACHT, 1); v.vak(3, 13, 6, 4, NACHT, 1); v.vak(16, 3, 6, 4, NACHT, 1); v.vak(16, 13, 6, 4, NACHT, 1); v.vak(1, 4.4, 25, 11.2, k, 4); v.vak(8, 6, 10, 8, meng(k, ZWART, .35), 2); v.vak(15, 6.4, 4, 7.2, (170, 226, 250), 1.4); v.vak(1, 8.8, 25, 2.4, meng(k, WIT, .6), 0); v.vak(8, 8.8, 7, 2.4, meng(k, WIT, .3), 0); v.vak(0, 3, 3, 14, meng(k, ZWART, .2), 1)

    def teken(self, d):
        if getattr(self, "_vm", None) != (self.nr, d.f): self._v, self._vm = self.veld(d), (self.nr, d.f)
        d.vul((26, 32, 44)); cx, cy = self.cx, self.cy - 18; d.s.blit(self._v, (round(d.ox - cx * d.f), round(d.oy - cy * d.f))); tm = pygame.time.get_ticks() / 1000
        for p in self.pads: k = ORANJE if p[2] <= 0 else (60, 100, 76); d.glad(p[0] - cx, p[1] - cy, 9 if p[2] <= 0 else 6, k); p[2] <= 0 and d.vlak([(p[0] - cx + a, p[1] - cy + b) for a, b in ((1, -6), (-4, 1), (-.5, 1), (-1, 6), (4, -1), (.5, -1))], WIT)
        b = self.bal; self.spetters(d, cx, cy)
        for a in sorted(self.autos, key=lambda q: q["z"]):
            k = PLOEG[0 if a["t"] == 0 else self.nr][1]; x, y = a["x"] - cx, a["y"] - cy
            if a["i"] == 0: gfxdraw.aacircle(d.s, *d.p(x, y), round(17 * d.f), WIT)
            if a["z"] > 1: d.glad(x, y + 3, 8, (40, 104, 60))
            self.plaat(d, ("auto", k, a["i"] == 0), x, y - a["z"] * .7, 27, 20, lambda v: self.auto(v, k), draai=math.degrees(a["h"]), schaal=1.25 + round(a["z"] / 60, 1))
        x, y = b[0] - cx, b[1] - cy; d.glad(x + b[4] * .2, y + 3 + b[4] * .1, 11, (36, 96, 56)); r = 12 + b[4] * .08; y -= b[4] * .8; d.glad(x, y, r, (236, 238, 244)); q = (b[0] + b[1]) / 14
        for i in range(5): h = q + i * 1.2566; d.glad(x + math.cos(h) * r * .6, y + math.sin(h) * r * .6, r * .2, (70, 80, 110))
        d.glad(x, y, r * .25, (70, 80, 110))
        if not (0 < x < 320 and 18 < y < 240): h = math.atan2(y - 129, x - 160); px, py = klem(160 + math.cos(h) * 400, 12, 308), klem(129 + math.sin(h) * 400, 32, 226); d.glad(px, py, 7, GEEL); d.glad(px, py, 4, WIT)
        d.blok(0, 0, 320, 20, NACHT); d.vlak([(96, 0), (146, 0), (146, 20), (90, 20)], PLOEG[0][1]); d.vlak([(174, 0), (224, 0), (230, 20), (174, 20)], PLOEG[self.nr][1]); d.mid(str(self.goals[0]), 0, 16, x=122); d.mid(str(self.goals[1]), 0, 16, x=198); d.mid("Extra" if self.extra else tijd(max(0, math.ceil(self.klok_))), 3, 10 if self.extra else 12, GEEL if self.klok_ < 15 else WIT)
        d.tekst("Jij", 6, 3, 11); d.tekst(d.knip(PLOEG[self.nr][0], 10, 82), 314, 3, 10, lijn="rechts"); d.meter(8, 224, 90, 10, self.autos[0]["tur"] / 100, ORANJE)
        if self.wacht > 0: d.schim("Klaar..." if self.wacht > .5 else "Rijden!", 160, 70, 26, GEEL); d.schim(f"Wedstrijd {self.nr} van 5", 160, 104, 13)
        if self.goal_t: d.schim("GOAL!" if self.wie == 0 else "Tegengoal", 160, 80, 36 if self.wie == 0 else 26, GEEL if self.wie == 0 else LICHT)
        if self.kies_ is not None:
            d.waas(150); d.schim(f"Gewonnen met {self.goals[0]}-{self.goals[1]}!", 160, 30, 20, GEEL); d.mid("Kies iets voor je auto", 60, 13)
            for i, (n, _, u) in enumerate(self.kies_): op = i == self.keus; d.vlak([(40, 86 + i * 44), (280, 86 + i * 44), (280, 124 + i * 44), (40, 124 + i * 44)], self.kleur if op else NACHT); d.tekst(n, 52, 89 + i * 44, 14, WIT); d.tekst(u, 52, 107 + i * 44, 10, WIT if op else LICHT)


start(App, id='autobal', naam='AUTOBAL', kleur=(58, 150, 120), uitleg="Voetbal met raketauto's! Twee tegen twee, met een reuzenbal. Win van vijf ploegen en word kampioen. Na elke zege kies je een verbetering voor je auto.", knop='Pijltjes = rijden, A = turbo, B = remmen en scherp draaien, X = sprong tegen de bal')
