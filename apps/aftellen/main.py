"""NOG EVEN!: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False
    def begin(self):
        import datetime
        self.dt = datetime; self.l = self.data.setdefault("d", []); self.c, self.k = 0, None
        if "eerste" not in self.data: self.data["eerste"] = 1; j = datetime.date.today().year; self.l += [["Kerst", 12, 25], ["Nieuwjaar", 1, 1], ["Dierendag", 10, 4]]
    def nog(self, q):
        v = self.dt.date.today()
        for j in range(v.year, v.year + 9):
            try:
                e = self.dt.date(j, q[1], q[2])
                if e >= v: return (e - v).days
            except ValueError: pass
        return 999
    M = "januari februari maart april mei juni juli augustus september oktober november december".split()
    def terug(self):
        if self.k: self.k = None; return True
    def stap(self, dt, nieuw):
        for k in nieuw:
            if self.k:
                q = self.k
                if k in ("op", "neer"): q[1] = (q[1] - 1 - RICHT[k][1]) % 12 + 1
                if k in ("links", "rechts"): q[2] = (q[2] - 1 + RICHT[k][0]) % 31 + 1
                q[2] = min(q[2], [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][q[1] - 1]) if k != "links" else min(q[2], [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][q[1] - 1])
                if k == "a": self.l.append(q); self.l.sort(key=self.nog); self.k = None; self.bewaar(); self.piep(500, .2, "sinus", 1000)
                continue
            if k in ("a", "x"): v = self.dt.date.today(); self.typ("Waar tel je naar af?", lambda t: setattr(self, "k", [t[:24], v.month, v.day])); return
            if self.l and k in ("op", "neer"): self.c = (self.c + RICHT[k][1]) % len(self.l)
            if self.l and k == "y": self.l.pop(self.c); self.c = max(0, self.c - 1); self.bewaar()
    def teken(self, d):
        self.balk(d, None, "op/neer maand   < > dag   A bewaren   B stop" if self.k else "A nieuw   Y weghalen   B weg")
        if self.k: d.mid(self.k[0], 60, 16, GEEL); d.mid(f"{self.k[2]} {self.M[self.k[1] - 1]}", 100, 24, WIT, True); return d.mid(f"nog {self.nog(self.k)} nachtjes", 150, 14)
        l = sorted(self.l, key=self.nog)
        if l != self.l: self.l[:] = l
        if not self.l: return d.mid("Druk op A en kies een leuke dag", 110, 12, GRIJS)
        v = klem(self.c - 2, 0, max(0, len(self.l) - 4))
        for i, q in enumerate(self.l[v:v + 4]): y = 34 + i * 47; n = self.nog(q); k = KLEUREN[(i + v) % 8]; d.blok(8, y, 304, 43, k); d.rand(8, y, 304, 43, WIT, 3) if i + v == self.c else 0; d.tekst(d.knip(q[0], 15, 190), 18, y + 5, 15); d.tekst(f"{q[2]} {self.M[q[1] - 1]}", 18, y + 25, 10); d.tekst("VANDAAG!" if n == 0 else str(n), 304, y + 3 if n else y + 10, 24 if n else 17, WIT, True, "rechts"); d.tekst("nachtje" if n == 1 else "nachtjes", 304, y + 29, 9, lijn="rechts") if n else 0


start(App, id='aftellen', naam='NOG EVEN!', kleur=(230, 90, 140), uitleg='Hoeveel nachtjes nog? Tel af naar verjaardagen, vakantie en andere leuke dagen.', knop='A of X = nieuw, pijltjes = datum, Y = weg')
