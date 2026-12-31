"""Het schermtoetsenbord van ZAKBOY OS 2.0: waar sta je, en wat doet die toets. Tekenen doen s_instel.Typ en browser.py zelf.

Drie bladen: kleine letters, HOOFDLETTERS, en een blad met alle cijfers en leestekens. Onderaan altijd een rij met grote toetsen.
Een toets is (soort, tekst, plek, breed); plek en breed in tienden van de breedte. soort: teken, hoofd, tekens, letters, spatie, wis of klaar.
De apps uit de winkel gebruiken nog toetsen.Bord: die blijft zoals hij was.
"""
BLADEN = {
    "klein": ["qwertyuiop", "asdfghjkl-", "zxcvbnm.,/"],
    "groot": ["QWERTYUIOP", "ASDFGHJKL_", "ZXCVBNM:;?"],
    "tekens": ["1234567890", "!@#$%^&*()", "-_=+[]{}<>", ".,:;?/\\|'\""],
}
ONDER = [("spatie", "spatie", 4, 3), ("wis", "", 7, 1), ("klaar", "Klaar", 8, 2)]
LETTERS = [("hoofd", "ABC", 0, 2), ("tekens", "123", 2, 2)] + ONDER
TEKENS = [("letters", "abc", 0, 2), ("teken", "`", 2, 1), ("teken", "~", 3, 1)] + ONDER


class Bord:
    def __init__(self):
        self.blad, self.r, self.x = "klein", 0, 0.5

    @property
    def rijen(self):
        return [[("teken", c, i, 1) for i, c in enumerate(r)] for r in BLADEN[self.blad]] + [TEKENS if self.blad == "tekens" else LETTERS]

    @property
    def toets(self):
        """De toets waar je op staat."""
        rij = self.rijen[self.r]
        return next((t for t in rij if t[2] <= self.x < t[2] + t[3]), rij[-1])

    def beweeg(self, knop):
        """Geeft False als je boven de bovenste rij uit zou gaan; dan staat hij nu onderaan."""
        n = len(self.rijen)
        if knop in ("op", "neer"):
            self.r += 1 if knop == "neer" else -1
            binnen = self.r >= 0
            self.r %= n
            return binnen
        rij = self.rijen[self.r]
        t = rij[(rij.index(self.toets) + (1 if knop == "rechts" else -1)) % len(rij)]
        self.x = t[2] + t[3] / 2
        return True

    def zet(self, blad):
        """Ander blad; je blijft zoveel mogelijk op dezelfde plek staan (onderste rij blijft onderste rij)."""
        onder = self.r == len(self.rijen) - 1
        self.blad = blad
        self.r = len(self.rijen) - 1 if onder else min(self.r, len(self.rijen) - 2)

    def hoofd(self):
        self.zet("klein" if self.blad == "groot" else "groot")

    def tekens(self):
        self.zet("klein" if self.blad == "tekens" else "tekens")

    def druk(self):
        """A: geeft het teken, of "wis" of "klaar", of None als alleen het blad verandert."""
        soort, t = self.toets[:2]
        if soort in ("hoofd", "tekens", "letters"):
            self.hoofd() if soort == "hoofd" else self.tekens()
            return None
        return {"teken": t, "spatie": " "}.get(soort, soort)
