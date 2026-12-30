"""ELKE DAG: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False
    def begin(self):
        import datetime
        self.D = datetime; self.l = self.data.setdefault("g", []); self.c, self.weg = 0, False
    def terug(self):
        if self.weg: self.weg = False; return True
    def reeks(self, q):
        v = self.D.date.today(); n = 0
        if v.isoformat() not in q[1]: v -= self.D.timedelta(1)
        while v.isoformat() in q[1]: n += 1; v -= self.D.timedelta(1)
        return n
    def stap(self, dt, nieuw):
        for k in nieuw:
            if self.weg:
                if k == "a": self.l.pop(self.c); self.c = max(0, self.c - 1); self.bewaar()
                self.weg = False; continue
            if k == "x" and len(self.l) < 12: self.typ("Wat wil je elke dag doen?", lambda t: (self.l.append([t[:20], []]), self.bewaar())); return
            if not self.l: continue
            if k in ("op", "neer"): self.c = (self.c + RICHT[k][1]) % len(self.l)
            if k == "y": self.weg = True
            if k == "a":
                q, v = self.l[self.c], self.D.date.today().isoformat()
                if v in q[1]: q[1].remove(v)
                else: q[1].append(v); q[1][:] = q[1][-400:]; self.piep(500, .3, "sinus", 1100); self.boem(280, 60, ORANJE, 25)
                self.bewaar()
    def teken(self, d):
        self.balk(d, None, "A vandaag gedaan   X nieuw   Y weghalen   B weg")
        if not self.l: d.mid("Druk op X en kies iets om elke dag te doen", 110, 12, GRIJS); return
        v = klem(self.c - 1, 0, max(0, len(self.l) - 4)); h = self.D.date.today()
        for i, q in enumerate(self.l[v:v + 4]):
            y = 32 + i * 48; op = i + v == self.c; d.blok(6, y, 308, 45, DONKER); d.rand(6, y, 308, 45, WIT, 2) if op else 0; d.tekst(q[0], 14, y + 4, 13); r = self.reeks(q); d.tekst(f"{r} {'dag' if r == 1 else 'dagen'} op rij", 306, y + 5, 11, ORANJE if r else GRIJS, lijn="rechts")
            for j in range(14): dag = h - self.D.timedelta(13 - j); g = dag.isoformat() in q[1]; d.blok(14 + j * 21, y + 24, 18, 15, ORANJE if g else (70, 74, 86)); d.mid("mdwdvzz"[dag.weekday()], y + 25, 9, ZWART if g else GRIJS, x=23 + j * 21)
        self.teken_vonken(d)
        if self.weg: d.blok(50, 90, 220, 60, ROOD); d.mid("Weghalen?", 98, 14); d.mid("A = ja    andere knop = nee", 124, 11)


start(App, id='gewoontes', naam='ELKE DAG', kleur=(240, 130, 50), uitleg='Wil je iets elke dag doen, zoals lezen of oefenen? Zet elke dag een kruisje en bouw een lange reeks.', knop='A = vandaag gedaan, X = nieuw, Y = weg')
