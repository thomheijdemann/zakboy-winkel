"""ADEMRUST: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False; R = [("Rust", (4, 0, 6, 0)), ("Slapen", (4, 7, 8, 0)), ("Scherp", (4, 4, 4, 4))]; W = ["Adem in", "Houd vast", "Adem uit", "Wacht"]
    def begin(self): self.i, self.f, self.t, self.n, self.tot = 0, 0, 0.0, 0, 0.0
    def stap(self, dt, nieuw):
        self.t += dt; self.tot += dt; r = self.R[self.i][1]
        if self.t >= r[self.f]:
            self.t = 0; self.f = (self.f + 1) % 4; self.n += self.f == 0
            while not r[self.f]: self.f = (self.f + 1) % 4; self.n += self.f == 0
            self.piep([330, 392, 262, 294][self.f], .8, "sinus")
        for k in nieuw:
            if k in ("links", "rechts"): self.i = (self.i + RICHT[k][0]) % 3; self.f, self.t, self.n = 0, 0, 0
            if k == "a": self.f, self.t, self.n, self.tot = 0, 0, 0, 0
    def teken(self, d):
        r = self.R[self.i][1]; p = self.t / max(.1, r[self.f]); p = (1 - math.cos(p * 3.1416)) / 2; g = [p, 1, 1 - p, 0][self.f]; d.vul(meng((20, 34, 60), (40, 84, 110), g))
        for k in range(8): a = k * .785 + self.tot * .12; d.rond(160 + math.cos(a) * (14 + g * 44), 116 + math.sin(a) * (14 + g * 44), 15 + g * 20, meng((70, 120, 170), (150, 210, 220), g if k % 2 else g * .7))
        d.rond(160, 116, 18 + g * 16, (240, 226, 170)); d.mid(str(int(r[self.f] - self.t + .99)), 107, 16, (60, 80, 90)); d.mid(self.W[self.f], 200, 16); d.mid(f"<  {self.R[self.i][0]}  >", 6, 12, LICHT); d.mid(f"{self.n} keer   {tijd(self.tot)}      B = weg", 224, 9, LICHT)


start(App, id='ademrust', naam='ADEMRUST', kleur=(70, 130, 170), uitleg='Even rustig worden. Adem mee met de bloem. Drie ritmes: rust, slapen en scherp.', knop='Links/rechts = ritme, A = opnieuw')
