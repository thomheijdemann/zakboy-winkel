"""BLIKSEMSNEL: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    laag, eenheid, fps = True, " ms", 60
    def begin(self): self.l, self.st, self.t, self.w = [], "wacht", 0.0, 1.5 + rnd() * 3; self.s = 0
    def stap(self, dt, nieuw):
        self.t += dt; a = "a" in nieuw
        if self.st == "wacht":
            if a: self.st, self.t = "vroeg", 0; self.piep(150, .3)
            elif self.t > self.w: self.st = "nu"; self.s = None
        elif self.st == "nu":
            if self.s is None: self.s = time.monotonic(); return
            if a: self.l.append(max(1, int((time.monotonic() - self.s) * 1000))); self.st, self.t = "goed", 0; self.piep(800, .15, "sinus", 1200)
        elif self.t > 1.1:
            if len(self.l) == 5: self.score = sum(self.l) // 5; return self.af("BLIKSEM!" if self.score < 260 else "SNEL!" if self.score < 380 else "KLAAR", True)
            self.st, self.t, self.w = "wacht", 0, 1.2 + rnd() * 3
    def teken(self, d):
        k = dict(wacht=(150, 40, 44), nu=(40, 190, 90), vroeg=(90, 60, 110), goed=(40, 90, 170))[self.st]; d.vul(k); d.vorm([(180, 34), (120, 130), (158, 130), (140, 206), (204, 104), (166, 104)], GEEL if self.st == "nu" else meng(k, WIT, .15)); t = dict(wacht="Wacht...", nu="DRUK!", vroeg="Te vroeg!", goed=f"{self.l[-1]} ms" if self.l else "")[self.st]; d.mid(t, 100, 30, WIT, True); [d.blok(60 + i * 42, 212, 36, 18, WIT if i < len(self.l) else meng(k, ZWART, .3)) or (d.mid(str(self.l[i]), 214, 11, ZWART, x=78 + i * 42) if i < len(self.l) else 0) for i in range(5)]; self.kop(d, f"{len(self.l)}/5")


start(App, id='reactie', naam='BLIKSEMSNEL', kleur=(230, 200, 40), uitleg='Hoe snel ben jij? Druk zodra het scherm groen wordt. Vijf keer, en je gemiddelde telt.', knop='A = drukken, maar niet te vroeg!')
