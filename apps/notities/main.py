"""NOTITIES: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False
    def begin(self): self.l = self.data.setdefault("n", []); self.c, self.lees, self.weg = 0, False, False
    def terug(self):
        if self.lees or self.weg: self.lees = self.weg = False; return True
    def stap(self, dt, nieuw):
        for k in nieuw:
            if self.weg:
                if k == "a": self.l.pop(self.c); self.c = max(0, min(self.c, len(self.l) - 1)); self.bewaar()
                self.weg = self.lees = False; return
            if k == "x": self.typ("Nieuwe notitie", lambda t: (self.l.insert(0, [time.strftime("%d-%m"), t]), setattr(self, "c", 0), self.bewaar())); return
            if not self.l: continue
            if k in ("op", "neer"): self.c = (self.c + RICHT[k][1]) % len(self.l)
            if k == "a":
                if self.lees: n = self.l[self.c]; self.typ("Aanpassen", lambda t: (n.__setitem__(1, t), self.bewaar()), n[1]); return
                self.lees = True
            if k == "y": self.weg = True
    def teken(self, d):
        self.balk(d, None, "A aanpassen   B terug   Y weggooien" if self.lees else "A lezen   X nieuw   Y weggooien   B weg")
        if not self.l: d.mid("Nog niks opgeschreven", 100, 13, GRIJS); return d.mid("Druk op X voor een nieuwe notitie", 122, 11)
        if self.lees: d.blok(16, 34, 288, 184, (255, 236, 150)); d.blok(16, 34, 288, 20, (236, 200, 90)); d.tekst(self.l[self.c][0], 24, 37, 11, ZWART); d.lap(self.l[self.c][1], 26, 62, 14, 268, ZWART, 20)
        else: self.rijen(d, [(t, dag) for dag, t in self.l], self.c)
        if self.weg: d.blok(50, 90, 220, 60, ROOD); d.mid("Notitie weggooien?", 98, 14); d.mid("A = ja    andere knop = nee", 124, 11)


start(App, id='notities', naam='NOTITIES', kleur=(220, 180, 60), uitleg='Schrijf iets op voor later. Je notities blijven bewaard op de case.', knop='A = lezen, X = nieuw, Y = weggooien')
