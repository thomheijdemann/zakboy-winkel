"""WERELDREIS: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    L = [q.split(":") for q in "Nederland:Amsterdam|Belgie:Brussel|Duitsland:Berlijn|Frankrijk:Parijs|Spanje:Madrid|Portugal:Lissabon|Italie:Rome|Griekenland:Athene|Engeland:Londen|Ierland:Dublin|Noorwegen:Oslo|Zweden:Stockholm|Finland:Helsinki|Denemarken:Kopenhagen|Polen:Warschau|Oostenrijk:Wenen|Zwitserland:Bern|Tsjechie:Praag|Hongarije:Boedapest|Kroatie:Zagreb|IJsland:Reykjavik|Oekraine:Kyiv|Turkije:Ankara|Marokko:Rabat|Egypte:Cairo|Kenia:Nairobi|Ghana:Accra|Senegal:Dakar|Japan:Tokio|China:Beijing|India:New Delhi|Thailand:Bangkok|Vietnam:Hanoi|Indonesie:Jakarta|Zuid-Korea:Seoul|Australie:Canberra|Nieuw-Zeeland:Wellington|Canada:Ottawa|Verenigde Staten:Washington|Mexico:Mexico-Stad|Cuba:Havana|Brazilie:Brasilia|Argentinie:Buenos Aires|Chili:Santiago|Peru:Lima|Colombia:Bogota|Suriname:Paramaribo".split("|")]
    def begin(self): self.rij = random.sample(self.L, len(self.L)); self.i, self.leven, self.t, self.uit, self.vl = -1, 3, 0, None, 0.0; self.nieuw_()
    def nieuw_(self): self.i += 1; self.q = self.rij[self.i]; self.k = random.sample([h for l, h in self.L if h != self.q[1]], 3) + [self.q[1]]; random.shuffle(self.k); self.c, self.uit, self.t = 0, None, 0
    def stap(self, dt, nieuw):
        self.t += dt; self.vl += dt * (3 if self.uit else .6)
        if self.uit is not None:
            if self.t > (1.1 if self.uit else 2.4):
                if self.leven <= 0: return self.af("REIS VOORBIJ")
                if self.i == len(self.rij) - 1: return self.af("DE HELE WERELD!", True)
                self.nieuw_()
            return
        for k in nieuw:
            if k in ("op", "neer"): self.c = (self.c + RICHT[k][1]) % 4
            if k == "a": self.uit = self.k[self.c] == self.q[1]; self.t = 0; self.score += self.uit; self.leven -= not self.uit; self.piep(500 if self.uit else 200, .3, "sinus", 1000 if self.uit else 90); return
    def teken(self, d):
        d.vul((130, 200, 235)); [(d.blok((i * 97 - self.vl * 60) % 400 - 60, 30 + i * 17 % 50, 46, 9, WIT), d.blok((i * 97 - self.vl * 60) % 400 - 48, 24 + i * 17 % 50, 24, 9, WIT)) for i in range(5)]; x, y = 70, 60 + math.sin(self.vl * 3) * 4; d.vorm([(x - 30, y - 14), (x - 20, y - 14), (x - 12, y), (x - 26, y)], ROOD); d.blok(x - 26, y - 6, 56, 13, WIT); d.rond(x + 30, y + 0.5, 6.5, WIT); d.vorm([(x - 4, y + 2), (x + 10, y + 2), (x - 8, y + 20), (x - 16, y + 20)], GRIJS); [d.rond(x - 14 + i * 9, y - 1, 2, BLAUW) for i in range(5)]
        d.blok(110, 34, 200, 52, ZWART); d.mid("De hoofdstad van", 38, 10, GRIJS, x=210); d.mid(self.q[0], 54, 18, GEEL, x=210)
        for i, h in enumerate(self.k): y = 98 + i * 32; k = GROEN if self.uit is not None and h == self.q[1] else ROOD if self.uit is False and i == self.c else WIT if i == self.c else DONKER; d.blok(20, y, 280, 28, k); d.mid(h, y + 5, 14, ZWART if k == WIT else WIT)
        self.kop(d, f"{self.score} landen", f"Leven {self.leven}")


start(App, id='hoofdsteden', naam='WERELDREIS', kleur=(40, 130, 160), uitleg='Vlieg de wereld rond! Weet jij de hoofdstad, dan vliegt je vliegtuig door naar het volgende land.', knop='Op/neer = kiezen, A = vliegen')
