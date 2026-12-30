"""HOGER OF LAGER: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self): self.k = [(s, n) for s in range(4) for n in range(2, 15)]; random.shuffle(self.k); self.oud, self.nu, self.sl, self.t, self.txt = [], self.k.pop(), 3, 1, ""
    def stap(self, dt, nieuw):
        self.t += dt
        if self.t < .35: return
        for k in nieuw:
            if k == "x" and self.sl: self.sl -= 1; self.oud.append(self.nu); self.nu = self.k.pop(); self.t = 0; self.txt = "Overgeslagen"; self.piep(300, .1, "ruis"); return
            if k in ("op", "neer"):
                n = self.k.pop(); g = n[1] == self.nu[1] or (n[1] > self.nu[1]) == (k == "op"); self.oud.append(self.nu); gl = n[1] == self.nu[1]; self.nu = n; self.t = 0
                if not g: self.piep(150, .3); return self.af("HELAAS")
                self.score += 1; self.txt = "Gelijk, mag ook!" if gl else "Goed!"; self.piep(400 + self.score * 30, .15, "sinus", 900); self.boem(160, 120, GROEN, 12)
                if not self.k: return self.af("HELE STAPEL!", True)
                return
    def kaart(self, d, x, y, q, s):
        d.blok(x, y, 48 * s, 66 * s, WIT); d.rand(x, y, 48 * s, 66 * s, GRIJS, 1); k = ROOD if q[0] < 2 else ZWART; t = {11: "B", 12: "V", 13: "H", 14: "A"}.get(q[1], str(q[1])); d.tekst(t, x + 5 * s, y + 2 * s, int(16 * s), k); X, Y = x + 25 * s, y + 42 * s; r = 6 * s
        if q[0] == 1: d.vorm([(X, Y - 2 * r), (X + 1.6 * r, Y), (X, Y + 2 * r), (X - 1.6 * r, Y)], k)
        elif q[0] == 0: d.rond(X - .9 * r, Y - .5 * r, r, k); d.rond(X + .9 * r, Y - .5 * r, r, k); d.vorm([(X - 1.8 * r, Y), (X + 1.8 * r, Y), (X, Y + 2 * r)], k)
        else: d.rond(X - r, Y + .4 * r, r, k); d.rond(X + r, Y + .4 * r, r, k); d.blok(X - .3 * r, Y, .6 * r, 2 * r, k); (d.rond(X, Y - r, r, k) if q[0] == 3 else d.vorm([(X - 1.8 * r, Y), (X + 1.8 * r, Y), (X, Y - 2.2 * r)], k))
    def teken(self, d):
        d.vul((110, 34, 44))
        for i, q in enumerate(self.oud[-6:]): self.kaart(d, 8 + i * 17, 90, q, .8)
        b = min(1, self.t * 4); self.kaart(d, 160 + (1 - b) * 120 - 10, 62, self.nu, 1.7); d.blok(266, 80, 44, 62, (50, 80, 150)); d.rand(266, 80, 44, 62, WIT, 2); d.mid(str(len(self.k)), 100, 14, x=288); d.vorm([(191, 32), (201, 48), (181, 48)], GROEN); d.vorm([(191, 208), (201, 192), (181, 192)], ORANJE); d.tekst("hoger", 206, 34, 11); d.tekst("lager", 206, 192, 11); d.mid(self.txt, 196, 12, GEEL, x=70); self.teken_vonken(d); self.kop(d, f"Reeks {self.score}", f"Overslaan (X): {self.sl}")


start(App, id='hogerlager', naam='HOGER OF LAGER', kleur=(170, 50, 60), uitleg='Is de volgende kaart hoger of lager? Haal een lange reeks. Drie keer mag je een kaart overslaan.', knop='Op = hoger, neer = lager, X = overslaan')
