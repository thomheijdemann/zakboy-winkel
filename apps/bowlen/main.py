"""KEGELBAAN: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self): self.worp, self.f, self.x, self.h, self.fase, self.t, self.txt = [], [], 160.0, 0.0, "plek", 0, ""; self.zet()
    def zet(self): self.keg = [dict(x=160 + (i - r / 2) * 19, y=92 - r * 15, vx=0, vy=0, om=0) for r in range(4) for i in range(r + 1)]
    def punten(self):
        w, i, t, uit = [q for f in self.f for q in f] + self.worp, 0, 0, []
        for b in range(10):
            if i >= len(w): break
            if b == 9: t += sum(w[i:]); uit.append(t); break
            if w[i] == 10: t += sum(w[i:i + 3]); i += 1
            else: s = sum(w[i:i + 2]); t += s + (w[i + 2] if s == 10 and i + 2 < len(w) else 0); i += 2
            uit.append(t)
        return uit
    def stap(self, dt, nieuw):
        self.t += dt
        if self.fase == "plek":
            self.x = klem(self.x + self.dx * 60 * dt, 122, 198); self.bal = None
            if "a" in nieuw: self.fase, self.t = "richt", 0
        elif self.fase == "richt":
            self.h = math.sin(self.t * 2.2) * .2
            if "a" in nieuw: self.bal = [self.x, 212.0, math.sin(self.h) * 215, -math.cos(self.h) * 215]; self.fase, self.w = "rol", 0; self.piep(70, .8, "ruis")
        elif self.fase == "rol":
            b = self.bal; self.w += dt; b[0] += b[2] * dt; b[1] += b[3] * dt; b[2] += self.dx * 16 * dt
            if b[1] > 105 and not 116 < b[0] < 204: b[2] = 0; b[0] = klem(b[0], 109, 211)
            goot = b[0] <= 110 or b[0] >= 210
            for i, k in enumerate(self.keg):
                k["x"] += k["vx"] * dt; k["y"] += k["vy"] * dt; k["vx"] *= 1 - 2.2 * dt; k["vy"] *= 1 - 2.2 * dt
                for p, r, m in ([(b, 15, 1)] if not goot else []) + [(q, 11, 0) for q in self.keg[:i]]:
                    px, py = (p[0], p[1]) if m else (p["x"], p["y"]); a = math.hypot(k["x"] - px, k["y"] - py)
                    if 0 < a < r and k["y"] > -30:
                        nx, ny = (k["x"] - px) / a, (k["y"] - py) / a; pv = (p[2], p[3]) if m else (p["vx"], p["vy"]); s = (pv[0] - k["vx"]) * nx + (pv[1] - k["vy"]) * ny
                        if s > 0:
                            k["vx"] += nx * s * (1.25 if m else .95); k["vy"] += ny * s * (1.25 if m else .95)
                            if m: b[2] -= nx * s * .22; b[3] -= ny * s * .22
                            else: p["vx"] -= nx * s * .95; p["vy"] -= ny * s * .95; p["om"] = p["om"] or s > 12
                            k["om"] = k["om"] or s > 12; self.piep(350 + rnd() * 200, .06, "ruis")
            if self.w > 3.2: self.klaar_worp()
        elif self.fase == "uit" and self.t > 1.3: self.fase = "plek"; self.txt = ""
    def klaar_worp(self):
        n = sum(1 for k in self.keg if k["om"]); self.keg = [dict(k, vx=0, vy=0) for k in self.keg if not k["om"]]; self.worp.append(n); w, lb = self.worp, len(self.f) == 9; self.txt = "ALLES OM!" if n == 10 else "REST OM!" if not self.keg else f"{n} om"; self.fase, self.t = "uit", 0
        if not self.keg: self.boem(160, 80, GEEL, 30); self.piep(500, .4, "sinus", 1000)
        klaar = len(w) == 3 or len(w) == 2 and sum(w) < 10 if lb else len(w) == 2 or w[0] == 10
        if klaar:
            self.f.append(w); self.worp = []; self.zet(); self.score = self.punten()[-1]
            if lb: self.af("KLAAR", self.score >= 100)
        elif not self.keg: self.zet()
    def teken(self, d):
        d.vul((50, 40, 56)); d.blok(102, 36, 116, 204, DONKER); d.blok(116, 36, 88, 204, (214, 164, 104)); [d.blok(116 + i * 11, 36, 1, 204, (190, 138, 82)) for i in range(8)]; [d.vorm([(136 + i * 12, 160 - abs(2 - i) * -5), (133 + i * 12, 168 - abs(2 - i) * -5), (139 + i * 12, 168 - abs(2 - i) * -5)], ROOD) for i in range(5)]
        for k in self.keg:
            if k["y"] > 20: d.rond(k["x"], k["y"], 5, WIT if not k["om"] else LICHT); d.rond(k["x"], k["y"], 2, ROOD)
        if self.fase in ("plek", "richt") or not self.bal: bx, by = self.x, 212
        else: bx, by = self.bal[0], self.bal[1]
        if self.fase == "richt": d.lijn(self.x, 206, self.x + math.sin(self.h) * 90, 206 - math.cos(self.h) * 90, GEEL, 2)
        if by > 30: d.rond(bx, by, 9, BLAUW); d.rond(bx - 2, by - 3, 1.5, ZWART); d.rond(bx + 2, by - 3, 1.5, ZWART)
        d.blok(0, 0, 320, 36, DONKER); p = self.punten()
        for i in range(10):
            w = self.f[i] if i < len(self.f) else self.worp if i == len(self.f) else []; d.rand(i * 32, 0, 32, 35, GRIJS if i != len(self.f) else GEEL, 1); t = "".join("X" if q == 10 else "/" if j and w[j - 1] + q == 10 and w[j - 1] != 10 else str(q) for j, q in enumerate(w)); d.tekst(t, i * 32 + 16, 3, 10, lijn="midden"); d.tekst(str(p[i]) if i < len(self.f) else "", i * 32 + 16, 17, 11, GEEL, lijn="midden")
        if self.txt: d.mid(self.txt, 120, 24, GEEL, True)
        d.tekst({"plek": "Kies je plek, dan A", "richt": "A = gooien!", "rol": "Pijltje = effect"}.get(self.fase, ""), 4, 226, 9); self.teken_vonken(d)


start(App, id='bowlen', naam='KEGELBAAN', kleur=(170, 100, 50), uitleg='Tien beurten bowlen met echte botsende kegels en de echte puntentelling.', knop='Links/rechts = plek, A = richting vast, A = gooien')
