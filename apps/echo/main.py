"""ECHOKAMER: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    R = ["op", "rechts", "neer", "links"]; K = [CYAAN, ORANJE, PAARS, GROEN]; H = [523, 392, 262, 330]
    def begin(self): self.r, self.i, self.t, self.st, self.aan = [random.randrange(4), random.randrange(4)], 0, -.8, "voor", {}; self.om = False
    def speel(self, n): self.aan[n] = .25; self.piep(self.H[n], .3, "snaar"); self.boem(*self.pl(n), self.K[n], 6)
    def pl(self, n): return (160 + [0, 84, 0, -84][n], 126 + [-58, 0, 58, 0][n])
    def stap(self, dt, nieuw):
        self.aan = {k: v - dt for k, v in self.aan.items() if v > dt}; self.t += dt
        if self.st == "voor":
            if self.t > max(.3, .62 - len(self.r) * .02):
                self.t = 0
                if self.i < len(self.r): self.speel(self.r[self.i]); self.i += 1
                else: self.st, self.i = "na", 0
        else:
            d = self.r[::-1] if self.om else self.r
            for k in nieuw:
                if k in self.R:
                    n = self.R.index(k); self.speel(n)
                    if n != d[self.i]: self.piep(120, .5); return self.af("NET VERKEERD")
                    self.i += 1
                    if self.i == len(d): self.score += len(d) * (2 if self.om else 1); self.r.append(random.randrange(4)); self.i, self.t, self.st = 0, -1.0, "voor"; self.om = len(self.r) > 4 and rnd() < .35; return
    def teken(self, d):
        d.vul((26, 24, 48))
        for n in range(4): x, y = self.pl(n); a = n in self.aan; r = 32 if a else 28; d.rond(x, y + 5, r, meng(self.K[n], ZWART, .6)); d.rond(x, y, r, self.K[n] if a else meng(self.K[n], ZWART, .35)); d.rond(x, y, r - 7, WIT if a else meng(self.K[n], WIT, .3)); v = RICHT[self.R[n]]; d.vorm([(x + v[0] * 9, y + v[1] * 9), (x - v[0] * 6 + v[1] * 8, y - v[1] * 6 + v[0] * 8), (x - v[0] * 6 - v[1] * 8, y - v[1] * 6 - v[0] * 8)], self.K[n])
        d.mid("LUISTER" if self.st == "voor" else "ANDERSOM!" if self.om else "JIJ", 118, 13 if self.om or self.st == "voor" else 18, GEEL if self.om else WIT); self.teken_vonken(d); self.kop(d, self.score, f"{len(self.r)} klanken", "Achterstevoren" if self.om else "")


start(App, id='echo', naam='ECHOKAMER', kleur=(80, 70, 170), uitleg='Vier trommels spelen een ritme voor. Speel het precies na. Elke ronde komt er een klank bij, en soms moet het achterstevoren!', knop='Pijltjes = trommels')
