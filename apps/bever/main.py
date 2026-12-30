"""BEVER KNAAGT: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self): self.k, self.b, self.t, self.hap, self.blok = -1, [0, 0, 0] + [self.tak() for _ in range(7)], 5.0, 0, []
    def tak(self): return kies([-1, 0, 0, 1])
    def stap(self, dt, nieuw):
        self.t -= dt * (1 + self.score / 90); self.hap -= dt
        for q in self.blok: q[0] += q[2] * dt; q[1] += q[3] * dt; q[3] += 500 * dt
        self.blok = [q for q in self.blok if q[1] < 250]
        for k in nieuw:
            s = -1 if k in ("links", "b", "l") else 1 if k in ("rechts", "a", "r") else 0
            if not s: continue
            self.k, self.hap = s, .08
            if self.b[1] == s and self.b[0] != s: pass
            if self.b[0] == s: return self.dood()
            self.b = self.b[1:] + [self.tak() if self.b[-1] == 0 else 0 if rnd() < .55 else self.b[-1]]; self.score += 1; self.t = min(5, self.t + .28); self.blok.append([160, 180, -s * 170, -120]); self.piep(300 + rnd() * 60, .05, "ruis"); self.boem(160 + s * 18, 186, (230, 190, 130), 5)
            if self.b[0] == s: return self.dood()
        if self.t <= 0: self.af("TIJD OM")
    def dood(self): self.boem(160 + self.k * 44, 180, ROOD, 20); self.af("TAK OP JE HOOFD")
    def teken(self, d):
        d.vul((170, 220, 200)); d.blok(0, 204, 320, 36, (90, 150, 80))
        for i in range(6): d.blok(i * 60 + 10, 120, 12, 90, (120, 160, 130)); d.rond(i * 60 + 16, 110, 26, (130, 180, 140))
        for i, b in enumerate(self.b):
            y = 176 - i * 28; d.blok(142, y, 36, 28, BRUIN); d.blok(148, y + 6, 3, 14, (110, 70, 40)); d.blok(164, y + 12, 3, 12, (110, 70, 40))
            if b: d.blok(178 if b > 0 else 92, y + 8, 50, 10, (110, 72, 44)); d.rond(160 + b * 66, y + 10, 12, (60, 150, 70))
        for q in self.blok: d.blok(q[0] - 18, q[1], 36, 26, BRUIN)
        x, s = 160 + self.k * (40 - (6 if self.hap > 0 else 0)), -self.k; d.blok(x - 13, 176, 26, 28, (150, 96, 56)); d.blok(x - 10, 160, 20, 18, (166, 110, 66)); d.blok(x + s * 6 - 2, 166, 3, 4, ZWART); d.blok(x + s * 9 - 3, 172, 7, 4, ROZE); d.blok(x + s * 9 - 2, 176, 4, 5, WIT); d.vorm([(x - s * 12, 200), (x - s * 34, 194), (x - s * 34, 206), (x - s * 12, 206)], (90, 60, 40))
        self.teken_vonken(d); self.kop(d, "", f"Beste {self.beste or 0}"); d.mid(str(self.score), 24, 28, WIT, True); d.blok(90, 6, 140, 7, ZWART); d.blok(90, 6, max(0, self.t) * 28, 7, ROOD if self.t < 1.5 else GROEN)


start(App, id='bever', naam='BEVER KNAAGT', kleur=(120, 80, 40), uitleg='Knaag de boom om! Stap op tijd naar de andere kant, want er komen takken omlaag. Hoe sneller je knaagt, hoe meer tijd.', knop='Links en rechts (of B en A) = knagen aan die kant')
