"""REKENMACHINE: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False; T = ["7", "8", "9", ":", "(", "4", "5", "6", "x", ")", "1", "2", "3", "-", "wortel", "0", ",", "%", "+", "="]
    def begin(self): self.t, self.c, self.uit = "", [0, 0], ""; self.data.setdefault("oud", [])
    def reken(self, t):
        import re
        q = re.findall(r"\d+(?:\.\d+)?|[-+x:()%w]", t.replace(",", ".").replace("wortel", "w")); i = [0]
        def nu(): return q[i[0]] if i[0] < len(q) else ""
        def pak(): i[0] += 1; return q[i[0] - 1]
        def som():
            v = keer()
            while nu() in ("+", "-"): v = v + keer() if pak() == "+" else v - keer()
            return v
        def keer():
            v = een()
            while nu() in ("x", ":", "(", "w"):
                if nu() in "(w": v *= een()
                elif pak() == "x": v *= een()
                else: v /= een()
            return v
        def een():
            k = pak()
            if k == "-": return -een()
            if k == "w": return math.sqrt(een())
            if k == "(":
                v = som()
                if pak() != ")": raise ValueError
            else: v = float(k)
            while nu() == "%": pak(); v /= 100
            return v
        v = som()
        if i[0] != len(q): raise ValueError
        return f"{round(v, 9):.10g}".replace(".", ",")
    def doe(self, k):
        if k == "=":
            try: self.uit = self.reken(self.t); self.data["oud"] = ([f"{self.t} = {self.uit}"] + self.data["oud"])[:3]; self.klaar = True
            except ZeroDivisionError: self.uit = "Delen door 0 kan niet"
            except (ValueError, IndexError, OverflowError): self.uit = "Dat klopt niet"
        else:
            if getattr(self, "klaar", False): self.t = self.uit if k in "+-x:%" else ""; self.klaar = False
            if len(self.t) < 40: self.t += k
            self.uit = ""
        self.piep(500, .03, "sinus")
    def terug(self):
        if self.t: self.t = "" if getattr(self, "klaar", False) else self.t[:-6] if self.t.endswith("wortel") else self.t[:-1]; self.klaar = False; self.uit = ""; return True
    def stap(self, dt, nieuw):
        for k in nieuw:
            self.loop(k, self.c, 5, 4)
            if k == "a": self.doe(self.T[self.c[1] * 5 + self.c[0]])
            if k == "x": self.t = self.uit = ""; self.klaar = False
            if k == "y": self.doe("=")
    def teken(self, d):
        d.vul((26, 32, 44)); d.blok(8, 8, 304, 70, (214, 230, 200)); [d.tekst(q, 306, 10 + i * 12, 9, (120, 140, 110), lijn="rechts") for i, q in enumerate(self.data["oud"][:2][::-1])]; t = self.t
        while d.breedte(t, 14) > 286: t = t[1:]
        d.tekst(t, 306, 34, 14, ZWART, lijn="rechts"); d.tekst(self.uit, 306, 52, 18, ZWART, lijn="rechts")
        for i, t in enumerate(self.T): x, y = 8 + i % 5 * 61, 86 + i // 5 * 35; op = [i % 5, i // 5] == self.c; d.blok(x, y, 59, 33, WIT if op else ORANJE if t == "=" else (60, 72, 94) if t.isdigit() or t == "," else (86, 104, 136)); d.mid(t, y + 7, 15 if len(t) < 3 else 11, ZWART if op else WIT, x=x + 29)
        d.mid("A toets   B laatste weg   X alles weg   Y =", 227, 9, GRIJS)


start(App, id='rekenmachine', naam='REKENMACHINE', kleur=(70, 120, 190), uitleg='Gewoon goed rekenen, met haakjes, procenten en wortels.', knop='A = toets, X = wissen, Y = uitrekenen')
