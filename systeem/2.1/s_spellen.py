"""Spellen: de lijst, het snelmenu van een spel en de drie eigen spelletjes."""
import os

from basis import Bericht, KLEUR, Lijst, SYSTEMEN, Scherm, deel_pad, zoek_spellen
from spelletjes import ALLE


def ding_van(naam, s, wat):
    """Een rij uit de lijst als "ding": zo staat hij ook in de instellingen (laatst, recent)."""
    return {"soort": "eigen", "naam": naam} if s == "eigen" else {"soort": "spel", "naam": naam, "systeem": s, "pad": deel_pad(wat)}


class Spellen(Lijst):
    titel, kleur = "Spellen", KLEUR["spellen"]

    @property
    def hulp(self):
        r = self.rij
        return [("a", "Speel"), ("y", "Ster weg" if r and self.icoon(r) else "Ster"), ("b", "Terug")]

    def maak(self):
        return self.fav_eerst([(s.naam, "eigen", s) for s in ALLE] + zoek_spellen())

    def sleutel(self, rij):
        return "eigen:" + rij[0] if rij[1] == "eigen" else "spel:" + deel_pad(rij[2])

    def kant(self, rij):
        d = ding_van(*rij)
        return dict(plaat=self.os.plaatje(d), kop=rij[0], tekst=self.os.uitleg(d, waar=True))

    def toets(self, k):
        if k == "y":
            self.ster()
        else:
            super().toets(k)

    def kies(self, rij):
        d = ding_van(*rij)
        if d["soort"] == "spel" and (self.os.stand_van(d, "auto") or self.os.stand_van(d)):
            self.os.duw(SnelMenu(self.os, d, bezig=False))      # je was al bezig: verder of opnieuw?
        else:
            self.os.start_ding(d, verder=False)


class SnelMenu(Lijst):
    """Home tijdens een spel. RetroArch bewaart bij het stoppen precies waar je was (.state.auto); opslaan is daar een kopie van
    maken op de plek van Select + X (.state). Zo hoeft er niets over het spel heen getekend te worden."""
    kleur, hulp = KLEUR["spellen"], [("a", "Kies"), ("<>", "Geluid"), ("b", "Menu")]
    ICOON = {"verder": "verder", "op": "bewaar", "laad": "halen", "volume": "geluid", "nieuw": "opnieuw", "stop": "stop"}

    def __init__(self, os_, spel, bezig=True):
        self.spel, self.bezig, self.gelukt, self.vuil = spel, bezig, "", False
        self.titel = spel["naam"]
        super().__init__(os_)

    def maak(self):
        r = []
        if self.os.stand_van(self.spel, "auto"):
            r.append(("Verder spelen", "verder"))
            if self.bezig:
                r.append(("Opslaan", "op"))
        if self.os.stand_van(self.spel):
            r.append(("Opgeslagen laden", "laad"))
        return r + [("Geluid", "volume"), ("Opnieuw beginnen", "nieuw"), ("Stoppen" if self.bezig else "Terug", "stop")]

    def icoon(self, rij):
        return self.ICOON[rij[1]]

    def rechts_van(self, rij):
        return {"volume": f"{self.os.inst['volume']}%", "op": self.gelukt}.get(rij[1], "")

    def kant(self, rij):
        return dict(plaat=self.os.plaatje(self.spel), tekst={
            "verder": "Ga door waar je was.", "op": "Bewaar waar je nu bent.", "laad": "Terug naar wat je zelf hebt opgeslagen.", "volume": "Links is zachter, rechts is harder.",
            "nieuw": "Vanaf het begin. Wat je zelf opsloeg blijft bewaard.", "stop": "Je plek is al bewaard." if self.bezig else "Terug naar de lijst."}[rij[1]])

    def toets(self, k):
        if k in ("links", "rechts"):
            self.os.volume(self.os.inst["volume"] + (10 if k == "rechts" else -10), bewaar=False)
            self.vuil = True
        else:
            if self.vuil:
                self.vuil = False
                self.os.inst.bewaar()        # een keer, niet bij elke druk
            super().toets(k)

    def kies(self, rij):
        wat = rij[1]
        if wat == "volume":
            return
        if wat == "op":
            goed = self.os.kopieer_stand(self.spel, "auto", "")
            self.gelukt, self.melding = ("klaar", "Opgeslagen!") if goed else ("", "Opslaan lukt niet. Is de kaart vol?")
            self.rijen = self.maak()
            return
        if wat == "laad" and not self.os.kopieer_stand(self.spel, "", "auto"):
            return self.os.duw(Bericht(self.os, "Laden", "Dat lukte niet.\nIs de kaart vol?", icoon="fout"))
        self.os.terug()
        if wat != "stop":
            self.os.start_spel(self.spel, verder=wat != "nieuw")


class SpelScherm(Scherm):
    """Een van de eigen spelletjes. B = terug, je score wordt bewaard."""

    def __init__(self, os_, soort):
        super().__init__(os_)
        self.spel = soort(os_.inst["scores"])

    @property
    def beweegt(self):
        return not self.spel.klaar

    def handtekening(self):
        return self.spel.klaar

    def tik(self, dt, knoppen):
        if "b" in knoppen:
            self.os.inst.bewaar()
            return self.os.terug()
        if not self.spel.klaar:
            self.spel.stap(dt, knoppen, self.os.vast)
            if self.spel.klaar:
                self.os.inst.bewaar()
        elif "a" in knoppen:
            self.spel.begin()

    def teken(self, u):
        self.spel.beeld(u)


def plaat_van_stand(os_, d):
    """De schermfoto die RetroArch bij het bewaren maakt: eerst van waar je stopte, anders van wat je zelf opsloeg."""
    for soort in ("auto", ""):
        p = os_.stand_van(d, soort)
        if p and os.path.isfile(p + ".png"):
            return p + ".png"
    return None


def systeem_naam(d):
    return SYSTEMEN[d["systeem"]][4]
