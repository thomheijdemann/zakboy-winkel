"""GEHEIMSCHRIFT: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False
    def begin(self): self.t, self.s, self.om = self.data.get("t", "HALLO DAAR"), self.data.get("s", 3), 1; self.h = 0.0
    def cod(self, t, s): return "".join(chr((ord(c) - 65 + s) % 26 + 65) if "A" <= c <= "Z" else c for c in t.upper())
    def stap(self, dt, nieuw):
        self.h += (self.s - self.h) * min(1, dt * 9)
        for k in nieuw:
            if k in ("links", "rechts"): self.s = klem(self.s + RICHT[k][0], 1, 25); self.piep(700, .03)
            if k == "x": self.om = -self.om
            if k == "a": self.typ("Bericht" if self.om > 0 else "Geheim bericht", lambda t: setattr(self, "t", t)); return
            if k == "y": self.t = self.cod(self.t, self.s * self.om); self.om = -self.om
        self.data.update(t=self.t, s=self.s)
    def teken(self, d):
        self.balk(d, None, "A typen  < > sleutel  X maken/kraken  Y omwisselen  B weg"); cx, cy = 84, 126; d.rond(cx, cy, 78, (90, 70, 50)); d.rond(cx, cy, 58, (200, 170, 110))
        for i in range(26): a = i / 26 * 6.283; d.mid(chr(65 + i), cy - math.cos(a) * 68 - 6, 9, x=cx + math.sin(a) * 68); b = (i - self.h) / 26 * 6.283; d.mid(chr(65 + i), cy - math.cos(b) * 49 - 6, 9, ZWART, x=cx + math.sin(b) * 49)
        d.rond(cx, cy, 34, (60, 50, 44)); d.mid(str(self.s), cy - 13, 22, GEEL, True, cx); d.tekst("GEWOON" if self.om > 0 else "GEHEIM", 172, 34, 10, GRIJS); d.blok(172, 48, 142, 68, WIT); d.lap(self.t.upper()[:70], 178, 52, 11, 130, ZWART, 15); d.tekst("GEHEIM" if self.om > 0 else "GEWOON", 172, 122, 10, GEEL); d.blok(172, 136, 142, 68, GEEL); d.lap(self.cod(self.t, self.s * self.om)[:70], 178, 140, 11, 130, ZWART, 15); d.tekst(f"Sleutel {self.s}", 172, 208, 11)


start(App, id='geheimschrift', naam='GEHEIMSCHRIFT', kleur=(60, 60, 70), uitleg='Maak een geheim bericht met een draaischijf. Alleen wie de sleutel weet kan het lezen. Leuk voor vrienden, niet voor wachtwoorden.', knop='A = typen, links/rechts = sleutel, X = maken of kraken')
