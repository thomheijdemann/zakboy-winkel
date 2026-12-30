"""WERELDKLOK: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False; L = [("Rotterdam", "Europe/Amsterdam"), ("Londen", "Europe/London"), ("Istanbul", "Europe/Istanbul"), ("Dubai", "Asia/Dubai"), ("New Delhi", "Asia/Kolkata"), ("Bangkok", "Asia/Bangkok"), ("Beijing", "Asia/Shanghai"), ("Tokio", "Asia/Tokyo"), ("Sydney", "Australia/Sydney"), ("Los Angeles", "America/Los_Angeles"), ("Mexico-Stad", "America/Mexico_City"), ("New York", "America/New_York"), ("Paramaribo", "America/Paramaribo"), ("Rio", "America/Sao_Paulo"), ("Kaapstad", "Africa/Johannesburg"), ("Nairobi", "Africa/Nairobi")]
    def begin(self): self.c = 0
    def nu(self, z):
        import datetime
        try:
            from zoneinfo import ZoneInfo
            return datetime.datetime.now(ZoneInfo(z))
        except Exception: return None
    def stap(self, dt, nieuw):
        for k in nieuw:
            if k in ("op", "neer"): self.c = (self.c + RICHT[k][1]) % len(self.L)
    def teken(self, d):
        self.balk(d, None, "op/neer kijken   B weg      De klok klopt als er wifi is geweest"); v = klem(self.c - 2, 0, len(self.L) - 5); h = self.nu(self.L[0][1])
        for i, (n, z) in enumerate(self.L[v:v + 5]):
            t = self.nu(z); y = 32 + i * 38; u = t.hour if t else 12; dag = 7 <= u < 19; d.blok(8, y, 304, 35, (90, 160, 220) if dag else (30, 34, 70)); d.rand(8, y, 304, 35, WIT, 2) if i + v == self.c else 0
            if dag: d.rond(28, y + 17, 9, GEEL)
            else: d.rond(28, y + 17, 9, LICHT); d.rond(32, y + 14, 8, (30, 34, 70)); [d.blok(46 + j * 37 % 200, y + 5 + j * 13 % 25, 1.5, 1.5, WIT) for j in range(6)]
            d.tekst(n, 48, y + 3, 14); d.tekst(f"{t.hour:02}:{t.minute:02}" if t else "?", 304, y + 6, 18, WIT, True, "rechts")
            if t and h: v2 = (t.utcoffset() - h.utcoffset()).total_seconds() / 3600; d.tekst("hier" if v + i == 0 else ("zelfde tijd" if v2 == 0 else f"{abs(v2):g} uur {'later' if v2 > 0 else 'vroeger'}".replace(".", ",")) + ("" if t.date() == h.date() else " (morgen)" if t.date() > h.date() else " (gisteren)"), 48, y + 21, 9, LICHT)


start(App, id='wereldklok', naam='WERELDKLOK', kleur=(50, 70, 140), uitleg='Hoe laat is het in Tokio of New York? Zie meteen waar het dag of nacht is.', knop='Op/neer = kijken')
