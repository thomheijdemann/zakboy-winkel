"""MORSEPOST: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    M = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", ".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --..".split()))
    W = "SOS HOI ZON VIS MAAN TREIN HELP KAT BOOT STER LAMP NACHT RADIO SCHIP KOMEET GEHEIM POST VUUR BERG ANKER".split()
    def begin(self): self.r = sorted(random.sample(self.W, 8), key=len); self.r = self.r; self.i, self.j, self.s, self.houd_, self.stil, self.mis, self.t = 0, 0, "", 0, 0, 0, 0
    def stap(self, dt, nieuw):
        self.t += dt; self.spiek = "x" in self.vast; l = self.r[self.i][self.j]; aan = "a" in self.vast
        if "b" in nieuw: self.s = self.s[:-1]
        if aan:
            if self.houd_ == 0 or int(self.houd_ * 16) != int((self.houd_ - dt) * 16): self.piep(600, .1, "sinus")
            self.houd_ += dt; self.stil = 0
        elif self.houd_:
            self.s += "-" if self.houd_ > .22 else "."; self.houd_ = 0
            if not self.M[l].startswith(self.s): self.mis += 1; self.s = ""; self.piep(150, .2)
            elif self.s == self.M[l]:
                self.s = ""; self.j += 1; self.score += 10; self.piep(900, .1, "sinus", 1200)
                if self.j == len(self.r[self.i]):
                    self.j = 0; self.i += 1; self.boem(160, 80, GEEL, 25)
                    if self.i == 8: self.i = 7; self.score = max(10, self.score - self.mis * 3); return self.af("BERICHT VERSTUURD", True)
    def code(self, d, x, y, c, k, s=1):
        for q in c: b = 9 if q == "-" else 3; d.blok(x, y, b * s, 4 * s, k); x += (b + 3) * s
        return x
    def teken(self, d):
        d.vul((44, 48, 34)); w = self.r[self.i]; l = w[self.j]; T = min(34, 300 / len(w)); x0 = 160 - len(w) * T / 2
        if getattr(self, "spiek", 0):
            for i, (a, c) in enumerate(self.M.items()): x, y = 14 + i % 4 * 77, 26 + i // 4 * 28; d.tekst(a, x, y, 14, GEEL if a == l else WIT); self.code(d, x + 20, y + 8, c, GEEL if a == l else LICHT)
            return self.kop(d, "SPIEKBRIEF")
        for i, q in enumerate(w): d.blok(x0 + i * T + 1, 40, T - 2, 36, GROEN if i < self.j else GEEL if i == self.j else DONKER); d.mid(q, 46, 20, ZWART if i <= self.j else GRIJS, x=x0 + i * T + T / 2)
        b = sum(9 if q == "-" else 3 for q in self.M[l]) * 3 + (len(self.M[l]) - 1) * 9; self.code(d, 160 - b / 2, 96, self.M[l], (90, 96, 76), 3); self.code(d, 160 - b / 2, 96, self.s, GEEL, 3); aan = self.houd_ > 0
        d.blok(110, 196, 100, 12, BRUIN); d.lijn(125, 190, 200, 182 + (6 if aan else 0), LICHT, 5); d.rond(200, 176 + (6 if aan else 0), 9, ROOD); d.blok(188, 192, 8, 5, GEEL); d.rond(60, 178, 22, GEEL if aan else (70, 74, 60)); d.blok(50, 196, 20, 12, GRIJS)
        if aan: d.blok(110, 140, min(100, self.houd_ * 230), 8, ORANJE if self.houd_ > .22 else GEEL); d.mid("streep" if self.houd_ > .22 else "punt", 150, 10)
        self.teken_vonken(d); self.kop(d, f"Woord {self.i + 1}/8", f"{self.mis} fout"); d.mid("A kort = punt    A lang = streep    X = spiekbrief", 222, 10, LICHT)


start(App, id='morse', naam='MORSEPOST', kleur=(100, 110, 60), uitleg='Leer morse en stuur echte berichten. Kort drukken is een punt, lang drukken is een streep.', knop='A = seinen, B = laatste wissen, X = spiekbrief')
