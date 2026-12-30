"""STIL WATER: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False
    S = [("Zilverling", LICHT, 8, 1), ("Modderbaars", BRUIN, 14, 1), ("Streepje", GEEL, 12, 1), ("Roodvin", ROOD, 20, 1.3), ("Blauwe snoet", BLAUW, 26, 1.5), ("Moskarper", GROEN, 38, 1.7), ("Paarse draak", PAARS, 34, 2), ("Maanvis", CYAAN, 45, 2.2), ("Oude reus", GRIJS, 90, 2.6), ("Gouden koning", ORANJE, 60, 3)]
    def begin(self): self.st, self.t, self.kracht, self.boek, self.tekst = "klaar", 0, 0, False, ""; self.data.setdefault("boek", {})
    def stap(self, dt, nieuw):
        self.t += dt
        if "x" in nieuw: self.boek = not self.boek
        if self.boek: return
        if self.st == "klaar" and "a" in nieuw: self.st, self.kracht = "gooi", 0
        elif self.st == "gooi":
            self.kracht = (self.kracht + dt * .9) % 2
            if "a" not in self.vast: k = 1 - abs(self.kracht - 1); self.ver = 120 + k * 170; self.st, self.w = "wacht", 1.5 + rnd() * 5; self.piep(300, .2, "ruis", 900); g = [3 / s[3] ** 2 * (.4 + k * (s[3] - .6)) for s in self.S]; self.vis = random.choices(range(10), g)[0]
        elif self.st == "wacht":
            self.w -= dt
            if "a" in nieuw: self.st, self.tekst = "uitslag", "Te vroeg! Wacht tot de dobber zakt."
            elif self.w < 0: self.st, self.w = "hap", .9; self.piep(700, .15, "sinus", 400)
        elif self.st == "hap":
            self.w -= dt
            if "a" in nieuw: self.st, self.span, self.af_, self.ruk = "strijd", 40.0, self.ver, 0
            elif self.w < 0: self.st, self.tekst = "uitslag", "Weg... Hij was je te snel af."
        elif self.st == "strijd":
            s = self.S[self.vis][3]; self.ruk -= dt
            if self.ruk < -1.2 - rnd(): self.ruk = .5 + rnd() * .4 * s
            trek = "a" in self.vast; self.span += ((48 if trek else -52) + (s * 26 if self.ruk > 0 and trek else 0)) * dt; self.af_ += (-34 / s ** .4 if trek else 9 * s) * dt + (s * 14 * dt if self.ruk > 0 else 0)
            if trek and int(self.t * 12) != int((self.t - dt) * 12): self.piep(200 + self.span * 4, .03)
            if self.span > 100: self.st, self.tekst = "uitslag", "KRAK! Je lijn is gebroken."; self.piep(150, .3, "ruis")
            elif self.span < 0 or self.af_ > 330: self.st, self.tekst = "uitslag", "Hij is losgeraakt."
            elif self.af_ < 78:
                n, _, m, _ = self.S[self.vis]; cm = round(m * (.7 + rnd() * .7), 1); b = self.data["boek"]; o = b.get(n, [0, 0]); b[n] = [o[0] + 1, max(o[1], cm)]; self.bewaar(); self.st, self.tekst = "uitslag", f"{n} van {cm} cm!" + (" Nieuwe soort!" if not o[0] else " Record!" if cm > o[1] else ""); self.piep(600, .3, "sinus", 1200); self.boem(100, 150, self.S[self.vis][1], 25)
        elif self.st == "uitslag" and "a" in nieuw: self.st = "klaar"
    def vis_(self, d, x, y, k, s=1): d.vorm([(x - 10 * s, y), (x, y - 6 * s), (x + 9 * s, y), (x, y + 6 * s)], k); d.vorm([(x + 7 * s, y), (x + 15 * s, y - 6 * s), (x + 15 * s, y + 6 * s)], k); d.rond(x - 5 * s, y - 1, 1, ZWART)
    def teken(self, d):
        if self.boek:
            self.balk(d, "VISBOEK", "X = terug naar het water")
            for i, (n, k, _, _) in enumerate(self.S):
                x, y = 8 + i % 2 * 156, 34 + i // 2 * 37; b = self.data["boek"].get(n); d.blok(x, y, 150, 33, DONKER); self.vis_(d, x + 20, y + 16, k if b else (62, 64, 74)); d.tekst(n if b else "???", x + 42, y + 3, 10); d.tekst(f"{b[0]}x  max {b[1]} cm" if b else "", x + 42, y + 17, 9, GRIJS)
            return
        d.vul((250, 200, 150)); d.rond(230, 78, 20, (255, 236, 190)); d.vorm([(0, 100), (60, 60), (130, 100), (190, 70), (270, 100), (320, 80), (320, 110), (0, 110)], (150, 130, 160))
        for i in range(7): d.blok(0, 104 + i * 20, 320, 20, meng((110, 150, 190), (26, 60, 100), i / 6))
        for i in range(14): x = (i * 53 + self.t * 7) % 340 - 20; d.blok(x, 112 + i * 29 % 120, 22, 1, (180, 205, 220))
        d.blok(0, 176, 84, 8, BRUIN); [d.blok(8 + i * 34, 184, 6, 40, (100, 64, 40)) for i in range(3)]
        d.blok(44, 148, 14, 22, ROOD); d.rond(51, 140, 8, (240, 200, 160)); d.blok(40, 132, 22, 4, GEEL); d.blok(45, 127, 12, 6, GEEL); d.blok(46, 168, 5, 9, DONKER); d.blok(53, 168, 5, 9, DONKER)
        b = 14 if self.st == "strijd" and "a" in self.vast else 0; d.lijn(56, 156, 96 - b, 116 + b, BRUIN, 2)
        if self.st in ("wacht", "hap", "strijd"):
            x = self.ver if self.st != "strijd" else self.af_; y = 158 + math.sin(self.t * 3) * 2 + (9 if self.st == "hap" else 0); d.lijn(96 - b, 116 + b, x, y, WIT)
            if self.st == "strijd": self.vis_(d, x + 6, y + 4 + math.sin(self.t * 16) * 3, self.S[self.vis][1], .8 + self.S[self.vis][3] * .15)
            else: d.rond(x, y, 4, ROOD); d.blok(x - 4, y - 5, 8, 4, WIT)
            if self.st == "hap": d.mid("!", y - 40, 26, ROOD, True, x)
        if self.st == "gooi": k = 1 - abs(self.kracht - 1); d.blok(20, 60, 104, 12, ZWART); d.blok(22, 62, 100 * k, 8, meng(GROEN, ROOD, k))
        if self.st == "strijd": d.blok(20, 206, 280, 14, ZWART); d.blok(22, 208, 276 * klem(self.span, 0, 100) / 100, 10, ROOD if self.span > 75 else GROEN); d.tekst("Lijn: niet laten breken!" if self.ruk <= 0 else "Hij trekt! Laat even los!", 22, 188, 10, WIT if self.ruk <= 0 else GEEL)
        if self.st == "uitslag": d.blok(20, 60, 280, 30, ZWART); d.mid(self.tekst, 67, 11)
        self.teken_vonken(d); self.kop(d, "STIL WATER", f"{len(self.data['boek'])}/10 soorten"); d.tekst({"klaar": "A vasthouden = gooien   X = visboek   B = stoppen", "wacht": "Wacht op de hap...", "hap": "A! NU!", "uitslag": "A = verder", "strijd": "A = binnenhalen, los = rust"}.get(self.st, "Laat los!"), 8, 226, 9)


start(App, id='vissen', naam='STIL WATER', kleur=(50, 130, 170), uitleg='Een rustig meer vol vissen. Gooi je lijn uit, wacht op de hap en haal hem binnen zonder dat je lijn breekt. Vang alle tien soorten!', knop='A = gooien, slaan en draaien. X = visboek')
