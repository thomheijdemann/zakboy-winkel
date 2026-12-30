"""KERKER VAN KROM: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    M = [("Rat", BRUIN, 3, 1), ("Slijm", GROEN, 5, 2), ("Bot", LICHT, 8, 3), ("Schim", PAARS, 10, 5), ("Krom", ROOD, 60, 9)]
    def begin(self): self.diep, self.hp, self.mhp, self.kr, self.xp, self.lv, self.dr, self.log = 0, 20, 20, 3, 0, 1, 1, "Zoek de trap naar beneden."; self.graaf()
    def graaf(self):
        self.diep += 1; self.B, self.H = 32, 22
        while True:
            self.v = set(); km = []
            for _ in range(60):
                b, h = random.randint(4, 8), random.randint(3, 5); x, y = random.randint(1, self.B - b - 1), random.randint(1, self.H - h - 1)
                if all(x + b < a - 1 or a + c < x - 1 or y + h < e - 1 or e + f < y - 1 for a, e, c, f in km) and len(km) < 7: km.append((x, y, b, h))
            if len(km) > 3: break
        for x, y, b, h in km: self.v |= {(i, j) for i in range(x, x + b) for j in range(y, y + h)}
        m = [(x + b // 2, y + h // 2) for x, y, b, h in km]
        for (a, b), (c, e) in zip(m, m[1:]): self.v |= {(i, b) for i in range(min(a, c), max(a, c) + 1)} | {(c, j) for j in range(min(b, e), max(b, e) + 1)}
        self.x, self.y = m[0]; self.trap = m[-1]; vrij = [p for p in self.v if abs(p[0] - self.x) + abs(p[1] - self.y) > 6 and p != self.trap]; random.shuffle(vrij); self.mon = {}; self.gezien = set()
        for p in vrij[:4 + self.diep]: s = klem(int(rnd() * (self.diep * .55 + .8)), 0, 3); self.mon[p] = [s, self.M[s][2] + self.diep // 2]
        self.it = {p: kies(["drank", "drank", "zwaard", "hart", "goud", "goud"]) for p in vrij[-4:]}
        if self.diep == 8: self.mon[self.trap] = [4, 60]; self.log = "Je hoort KROM brullen..."
        self.kijk()
    def kijk(self):
        self.licht = set()
        for i in range(48):
            a = i * .1309; x, y = self.x + .5, self.y + .5
            for _ in range(12):
                p = (int(x), int(y)); self.licht.add(p)
                if p not in self.v: break
                x += math.cos(a) * .55; y += math.sin(a) * .55
        self.gezien |= self.licht
    def stap(self, dt, nieuw):
        for k in nieuw:
            if k in RICHT: self.zet((self.x + RICHT[k][0], self.y + RICHT[k][1]))
            elif k == "a" and self.dr: self.dr -= 1; self.hp = min(self.mhp, self.hp + 12); self.log = "Je drinkt: +12 leven"; self.piep(400, .2, "sinus", 800); self.beurt()
            elif k == "b": self.hp = min(self.mhp, self.hp + (rnd() < .3)); self.beurt()
            if self.modus != "spel": return
    def zet(self, p):
        if p in self.mon:
            m = self.mon[p]; sl = random.randint(1, self.kr) + self.lv; m[1] -= sl; self.log = f"Je raakt {self.M[m[0]][0]}: {sl}"; self.piep(200, .08, "ruis"); self.boem(*self.sch(p), self.M[m[0]][1], 8)
            if m[1] <= 0:
                del self.mon[p]; self.xp += m[0] + 1; self.score += (m[0] + 1) * 10; self.log = f"{self.M[m[0]][0]} verslagen!"
                if m[0] == 4: self.score += 500; return self.af("KROM IS VERSLAGEN", True)
                if self.xp >= self.lv * 5: self.xp = 0; self.lv += 1; self.mhp += 5; self.hp = self.mhp; self.log = f"Niveau {self.lv}! Je bent sterker."; self.piep(500, .4, "sinus", 1000)
        elif p in self.v:
            self.x, self.y = p; i = self.it.pop(p, None)
            if i: self.piep(800, .1, "sinus", 1100)
            if i == "drank": self.dr += 1; self.log = "Een drankje (A = drinken)"
            if i == "zwaard": self.kr += 2; self.log = "Een beter zwaard!"
            if i == "hart": self.mhp += 5; self.hp += 5; self.log = "Meer leven!"
            if i == "goud": self.score += 25; self.log = "25 goud"
            if p == self.trap: self.score += 50; self.piep(500, .4, naar=150); self.log = f"Diepte {self.diep + 1}"; return self.graaf()
        else: return
        self.beurt()
    def beurt(self):
        nw = {}
        for p, m in list(self.mon.items()):
            a, b = self.x - p[0], self.y - p[1]; n = p
            if abs(a) + abs(b) == 1: s = random.randint(0, self.M[m[0]][3] + self.diep // 4); self.hp -= s; self.log = f"{self.M[m[0]][0]} slaat: {s}" if s else f"{self.M[m[0]][0]} mist"
            elif p in self.licht: o = [(p[0] + (a > 0) - (a < 0), p[1]), (p[0], p[1] + (b > 0) - (b < 0))]; o = o if abs(a) > abs(b) else o[::-1]; n = next((q for q in o if q in self.v and q not in self.mon and q not in nw and q != (self.x, self.y)), p)
            elif rnd() < .3: q = (p[0] + random.randint(-1, 1), p[1]); n = q if q in self.v and q not in self.mon and q not in nw and q != (self.x, self.y) else p
            nw[n] = m
        self.mon = nw; self.kijk()
        if self.hp <= 0: self.hp = 0; self.af("JE BENT GEVALLEN")
    def sch(self, p): return p[0] * 18 - self.cam()[0] + 9, p[1] * 18 - self.cam()[1] + 9
    def cam(self): return klem(self.x * 18 - 151, 0, self.B * 18 - 320), klem(self.y * 18 - 110, -18, self.H * 18 - 218)
    def teken(self, d):
        d.vul(ZWART); cx, cy = self.cam()
        for p in self.gezien:
            x, y = p[0] * 18 - cx, p[1] * 18 - cy
            if -18 < x < 320 and 0 < y < 222: l = p in self.licht; d.blok(x, y, 18, 18, ((86, 78, 100) if l else (44, 40, 54)) if p in self.v else ((140, 120, 150) if l else (66, 58, 74))); d.blok(x, y + 13, 18, 5, (96, 80, 106) if l else (50, 44, 58)) if p not in self.v else d.blok(x + (p[0] * 7 + p[1] * 5) % 13, y + 7, 3, 2, (104, 96, 118) if l else (52, 48, 62))
        if self.trap in self.gezien: x, y = self.sch(self.trap); [d.blok(x - 7 + i * 3, y - 6 + i * 4, 14 - i * 3, 4, LICHT) for i in range(4)]
        for p, i in self.it.items():
            if p in self.gezien: x, y = self.sch(p); k = dict(drank=ROZE, zwaard=LICHT, hart=ROOD, goud=GEEL)[i]; (d.lijn(x - 5, y + 5, x + 5, y - 5, k, 3), d.lijn(x - 5, y, x, y + 5, BRUIN, 2)) if i == "zwaard" else (d.rond(x, y + 1, 5, k), d.blok(x - 2, y - 8, 4, 5, WIT if i == "drank" else k))
        for p, m in self.mon.items():
            if p in self.licht: x, y = self.sch(p); r = 8 if m[0] == 4 else 6; d.blok(x - r, y - r + 1, r * 2, r * 2, self.M[m[0]][1]); d.blok(x - 4, y - 3, 3, 3, ZWART); d.blok(x + 1, y - 3, 3, 3, ZWART); d.blok(x - 7, y - 10, 14 * m[1] / max(m[1], self.M[m[0]][2] + self.diep // 2), 2, ROOD)
        x, y = self.sch((self.x, self.y)); d.blok(x - 5, y - 2, 10, 10, BLAUW); d.rond(x, y - 4, 5, (240, 200, 160)); d.blok(x - 5, y - 9, 10, 4, LICHT); d.lijn(x + 6, y + 6, x + 6, y - 6, WIT, 2)
        self.teken_vonken(d); self.kop(d, f"Leven {self.hp}/{self.mhp}", f"Kracht {self.kr}  Drank {self.dr}", f"Diepte {self.diep}"); d.blok(0, 222, 320, 18, DONKER); d.tekst(self.log, 6, 224, 10); d.tekst(str(self.score), 314, 224, 10, GEEL, lijn="rechts")


start(App, id='kerker', naam='KERKER VAN KROM', kleur=(90, 80, 110), uitleg='Daal af in een kerker die elke keer anders is. Jij doet een stap, dan de monsters. Zoek de trap, word sterker, versla Krom op diepte 8!', knop='Pijltjes = lopen en slaan, A = drankje, B = wachten')
