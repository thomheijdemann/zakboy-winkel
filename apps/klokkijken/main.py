"""KLOKTOREN: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    standen = ("Hele en halve uren", "Kwartieren", "Alles")
    U = ["twaalf", "een", "twee", "drie", "vier", "vijf", "zes", "zeven", "acht", "negen", "tien", "elf"]
    def zeg(self, m):
        u, k = m // 60 % 12, m % 60; n = self.U[(u + 1) % 12]; T = {5: "vijf", 10: "tien", 15: "kwart"}
        return f"{self.U[u]} uur" if k == 0 else f"{T[k]} over {self.U[u]}" if k <= 15 else f"tien voor half {n}" if k == 20 else f"vijf voor half {n}" if k == 25 else f"half {n}" if k == 30 else f"vijf over half {n}" if k == 35 else f"tien over half {n}" if k == 40 else f"{T[60 - k]} voor {n}"
    def begin(self): self.m, self.nr, self.leven, self.uit, self.t = 0, 0, 3, None, 0; self.nieuw_()
    def nieuw_(self): s = [30, 15, 5][self.stand]; self.d = random.randrange(720 // s) * s; self.nr += 1; self.uit = None; self.dig = self.stand == 2 and rnd() < .3
    def stap(self, dt, nieuw):
        self.t += dt
        if self.uit is not None:
            if self.t > (1 if self.uit else 2.2):
                if self.leven <= 0: return self.af("DE KLOK STAAT STIL")
                self.nieuw_()
            return
        for k in nieuw:
            if k in RICHT: self.m = (self.m + RICHT[k][0] * 5 - RICHT[k][1] * 60) % 720; self.piep(900, .02)
            if k == "a":
                self.uit = self.m == self.d; self.t = 0; self.score += self.uit; self.leven -= not self.uit
                if self.uit: self.piep(520, .5, "snaar"); self.boem(90, 120, GEEL, 20)
                else: self.piep(180, .3); self.m = self.d
                return
    def teken(self, d):
        d.vul((120, 180, 220)); d.blok(20, 60, 140, 180, (170, 130, 90)); d.vorm([(10, 60), (170, 60), (90, 10)], (150, 60, 50)); d.rond(90, 126, 62, BRUIN); d.rond(90, 126, 57, WIT)
        for i in range(60): a = i * .10472; r = 50 if i % 5 else 47; d.lijn(90 + math.sin(a) * r, 126 - math.cos(a) * r, 90 + math.sin(a) * 54, 126 - math.cos(a) * 54, ZWART, 1 if i % 5 else 2)
        for i in range(1, 13): a = i * .5236; d.mid(str(i), 119 - math.cos(a) * 39, 11, ZWART, x=90 + math.sin(a) * 39)
        a = self.m / 720 * 6.2832; d.lijn(90, 126, 90 + math.sin(a) * 27, 126 - math.cos(a) * 27, ZWART, 5); a = self.m % 60 / 60 * 6.2832; d.lijn(90, 126, 90 + math.sin(a) * 45, 126 - math.cos(a) * 45, ROOD, 3); d.rond(90, 126, 4, ZWART)
        d.blok(184, 40, 130, 88, DONKER); d.mid("Zet de klok op", 46, 10, GRIJS, x=249); d.lap(f"{self.d // 60 or 12}:{self.d % 60:02}" if self.dig else self.zeg(self.d), 249, 66, 20 if self.dig else 14, 122, GEEL, 20, "midden")
        if self.uit is not None: d.blok(184, 136, 130, 30, GROEN if self.uit else ROOD); d.mid("Goed zo!" if self.uit else "Zo moet het", 143, 13, x=249)
        else: [d.tekst(t, 188, 140 + i * 16, 10, ZWART) for i, t in enumerate(["< >  5 minuten", "op/neer  een uur", "A  klaar"])]
        self.teken_vonken(d); self.kop(d, f"{self.score} goed", f"Leven {self.leven}")


start(App, id='klokkijken', naam='KLOKTOREN', kleur=(160, 120, 70), uitleg='Zet de wijzers van de toren goed. Leer kwart voor, tien over half en ook digitale tijd.', knop='Links/rechts = 5 minuten, op/neer = uur, A = klaar')
