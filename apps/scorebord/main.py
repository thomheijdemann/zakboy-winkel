"""SCOREBORD: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False
    def begin(self): self.p = self.data.setdefault("p", [["Rood", 0], ["Blauw", 0]]); self.c, self.nul = 0, False
    def terug(self):
        if self.nul: self.nul = False; return True
    def stap(self, dt, nieuw):
        for k in nieuw:
            if self.nul:
                if k == "a": [q.__setitem__(1, 0) for q in self.p]
                self.nul = False; continue
            q = self.p[self.c]
            if k in ("links", "rechts"): self.c = (self.c + RICHT[k][0]) % len(self.p)
            if k in ("op", "neer", "a"): q[1] = klem(q[1] + (1 if k != "neer" else -1), -999, 9999); self.piep(500 if k != "neer" else 250, .08, "sinus")
            if k == "r" and len(self.p) < 6: self.p.append([["Groen", "Geel", "Paars", "Oranje"][len(self.p) - 2], 0])
            if k == "l" and len(self.p) > 2: self.p.pop(); self.c = min(self.c, len(self.p) - 1)
            if k == "x": self.typ("Naam", lambda t: (q.__setitem__(0, t[:10]), self.bewaar()), q[0]); return
            if k == "y": self.nul = True
    def teken(self, d):
        n = len(self.p); r = 3 if n > 4 else 2; h = 1 if n == 2 else 2; B, H = 320 / (r if n != 3 else 3), 218 / (1 if n < 4 else 2); r = 3 if n == 3 else r; m = max(q[1] for q in self.p)
        d.vul(ZWART)
        for i, (t, s) in enumerate(self.p): x, y = i % r * B, i // r * H; d.blok(x + 1, y + 1, B - 2, H - 2, KLEUREN[[0, 1, 2, 3, 4, 5][i]] if t else 0); d.mid(d.knip(t, 14, B - 12), y + H / 2 - 50, 14, x=x + B / 2); ma = 48 if n == 2 and abs(s) < 1000 else 34 if B > 110 else 26; d.mid(str(s), y + H / 2 - ma * .5, ma, WIT, True, x + B / 2); d.mid("staat voor", y + H / 2 + 32, 10, x=x + B / 2) if s == m and [q[1] for q in self.p].count(m) == 1 else 0; d.rand(x, y, B, H, WIT, 4) if i == self.c else 0
        d.tekst("op/neer punten  L/R spelers  X naam  Y alles op 0  B weg", 8, 224, 9, GRIJS)
        if self.nul: d.blok(50, 80, 220, 60, ZWART); d.rand(50, 80, 220, 60, WIT); d.mid("Alles op nul?", 90, 15); d.mid("A = ja    andere knop = nee", 114, 11)


start(App, id='scorebord', naam='SCOREBORD', kleur=(40, 130, 80), uitleg='Hou de stand bij van voetbal, een bordspel of een wedstrijdje. Tot zes spelers.', knop='Pijltjes = speler en punten, L/R = aantal spelers, X = naam')
