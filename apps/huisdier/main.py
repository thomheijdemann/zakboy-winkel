"""MOPPIE: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False; D_ = ["Eten", "Spelen", "Wassen", "Slapen"]
    def begin(self):
        q = self.data
        if "eten" not in q: q.update(naam="Moppie", eten=70, blij=70, schoon=80, fut=80, xp=0, tijd=time.time(), slaap=0)
        u = klem((time.time() - q["tijd"]) / 3600, 0, 48); self.weg(u, q); q["tijd"] = time.time(); self.c, self.doe_, self.t, self.x, self.g, self.o = 0, None, 0.0, 160.0, 1, 0; self.zeg, self.zt = ("Ik heb je gemist!", 3) if u > 3 else ("Hoi!", 2)
    def weg(self, u, q):
        for k, v in (("eten", 4), ("blij", 3), ("schoon", 2)): q[k] = max(5, q[k] - v * u * (.4 if q["slaap"] else 1))
        q["fut"] = klem(q["fut"] + (14 if q["slaap"] else -3) * u, 5, 100); q["xp"] += u * 2 * (sum(q[k] for k in ("eten", "blij", "schoon")) / 300)
    def stap(self, dt, nieuw):
        q = self.data; self.t += dt; self.zt -= dt; self.weg(dt / 3600 * (30 if q["slaap"] else 6), q); q["tijd"] = time.time()
        if self.doe_:
            self.doe_[1] -= dt
            if self.doe_[1] <= 0: self.doe_ = None
        elif not q["slaap"]:
            self.o -= dt
            if self.o <= 0: self.o = 1 + rnd() * 3; self.g = kies([-1, 0, 1])
            self.x = klem(self.x + self.g * 26 * dt, 70, 250)
        for k in nieuw:
            if k in ("links", "rechts"): self.c = (self.c + RICHT[k][0]) % 4
            if k == "x": self.typ("Hoe heet je huisdier?", lambda t: (q.__setitem__("naam", t[:12]), self.bewaar()), q["naam"]); return
            if k == "a" and not self.doe_:
                if q["slaap"]:
                    q["slaap"] = 0; self.zeg, self.zt = ("Goeiemorgen!" if q["fut"] > 60 else "Gaap... nu al?"), 2
                    if self.c == 3: continue
                n = ("eten", "blij", "schoon")[self.c] if self.c < 3 else ""
                if self.c == 3: q["slaap"] = 1; self.piep(300, .8, "sinus", 150); self.bewaar(); continue
                if q[n] > 95: self.zeg, self.zt = ["Ik zit vol!", "Even rust...", "Ik glim al!"][self.c], 2; continue
                if self.c == 1 and q["fut"] < 12: self.zeg, self.zt = "Ik ben te moe...", 2; continue
                q[n] = min(100, q[n] + 22); q["xp"] += 3; q["fut"] -= 8 if self.c == 1 else 0; q["schoon"] -= 4 if self.c == 1 else 0; self.doe_ = [self.c, 1.8]; self.zeg, self.zt = ["Mjam!", "Joepie!", "Bubbels!"][self.c], 1.8; self.piep(500 + self.c * 150, .3, "sinus", 1000); self.bewaar()
    def teken(self, d):
        q = self.data; sl = q["slaap"]; d.vul((40, 44, 80) if sl else (170, 214, 230)); d.blok(0, 160, 320, 50, (60, 70, 60) if sl else (140, 190, 110)); d.blok(20, 60, 50, 44, (20, 24, 50) if sl else (220, 244, 255)); d.rand(20, 60, 50, 44, BRUIN, 3); d.blok(44, 60, 2, 44, BRUIN); lv = int(math.sqrt(q["xp"] / 10)) + 1; r = min(40, 18 + lv * 2.4); y = 164 - r - (abs(math.sin(self.t * 8)) * 18 if self.doe_ and self.doe_[0] == 1 else 0) + math.sin(self.t * 2) * 1.5; x = self.x; K = (130, 206, 120); d.rond(x, 166, r * .8, meng((60, 70, 60) if sl else (140, 190, 110), ZWART, .15)) if 0 else 0
        for s in (-1, 1): d.vorm([(x + s * r * .4, y - r * .8), (x + s * r * .95, y - r * 1.4), (x + s * r * .95, y - r * .3)], meng(K, ZWART, .15)); d.rond(x + s * r * .5, y + r * .92, r * .28, meng(K, ZWART, .25))
        d.rond(x, y, r, K); d.rond(x, y + r * .3, r * .6, (210, 240, 190)); bl = sum(q[k] for k in ("eten", "blij", "schoon")) / 3; kn = sl or int(self.t * 10) % 37 == 0
        for s in (-1, 1):
            if kn: d.blok(x + s * r * .36 - r * .15, y - r * .2, r * .3, 2, ZWART)
            else: d.rond(x + s * r * .36, y - r * .22, r * .19, WIT); d.rond(x + s * r * .36 + self.g * 1.5, y - r * .22, r * .11, ZWART)
            d.rond(x + s * r * .62, y + r * .08, r * .12, ROZE)
        if self.doe_ and self.doe_[0] == 0: d.rond(x, y + r * .22, r * (.12 + .1 * abs(math.sin(self.t * 12))), (120, 40, 40)); d.rond(x + r + 6, y + 6, 7, ROOD)
        else: d.blok(x - r * .16, y + r * .2, r * .32, 2, ZWART); z = -1 if bl > 45 else 1; d.blok(x - r * .24, y + r * .2 + z * 2, r * .1, 2, ZWART); d.blok(x + r * .14, y + r * .2 + z * 2, r * .1, 2, ZWART)
        if q["schoon"] < 35: [d.rond(x + math.sin(i * 2.4) * r * .6, y + math.cos(i * 2.4) * r * .6, 3, BRUIN) for i in range(5)]
        if self.doe_ and self.doe_[0] == 2: [d.rond(x + math.sin(i * 1.7 + self.t) * r * 1.1, y - r * .4 + math.cos(i * 2.3 + self.t * 2) * r, 4 + i % 3, WIT, 1) for i in range(9)]
        if self.doe_ and self.doe_[0] == 1: d.rond(x + math.sin(self.t * 4) * 60, 150 - abs(math.sin(self.t * 5)) * 50, 9, ROOD)
        if sl: [d.tekst("z", x + r + i * 9, y - r - i * 11 - math.sin(self.t * 2) * 3, 12 + i * 3) for i in range(3)]
        elif self.zt > 0: b = d.breedte(self.zeg, 11) + 14; X = klem(x + r, 4, 316 - b); d.blok(X, y - r - 24, b, 19, WIT); d.tekst(self.zeg, X + 7, y - r - 22, 11, ZWART)
        self.kop(d, q["naam"], f"Niveau {lv}")
        for i, (n, k) in enumerate((("Buik", "eten"), ("Blij", "blij"), ("Schoon", "schoon"), ("Fut", "fut"))): X = 8 + i * 78; v = q[k]; d.tekst(n, X, 22, 9, WIT if sl else ZWART); d.blok(X, 35, 70, 7, DONKER); d.blok(X, 35, .7 * v, 7, GROEN if v > 50 else ORANJE if v > 25 else ROOD); d.blok(X, 214, 70, 22, WIT if i == self.c else DONKER); d.mid("Wakker" if i == 3 and sl else self.D_[i], 217, 11, ZWART if i == self.c else WIT, x=X + 35)


start(App, id='huisdier', naam='MOPPIE', kleur=(120, 190, 110), uitleg='Moppie woont in je case. Geef eten, speel, was en laat slapen. Moppie groeit terwijl jij weg bent, en gaat nooit dood.', knop='Links/rechts = kiezen, A = doen, X = naam')
