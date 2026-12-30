"""De indeling van het schermtoetsenbord (wifi-wachtwoord en browser gebruiken dezelfde)."""
KLEIN = ["1234567890", "qwertyuiop", "asdfghjkl-", "zxcvbnm.,/"]
GROOT = ["!@#$%^&*()", "QWERTYUIOP", "ASDFGHJKL_", "ZXCVBNM:;?"]
EXTRA = ["+=[]{}<>\\|", "'\"`~", "", ""]
BLADEN = [KLEIN, GROOT, EXTRA]


class Bord:
    """Waar sta je op het toetsenbord, en welk teken is dat."""

    def __init__(self):
        self.r, self.k, self.blad = 1, 0, 0

    @property
    def rijen(self):
        return [r for r in BLADEN[self.blad] if r]

    def beweeg(self, knop):
        rijen = self.rijen
        self.r = (self.r + {"op": -1, "neer": 1}.get(knop, 0)) % len(rijen)
        self.k = min(self.k, len(rijen[self.r]) - 1)
        self.k = (self.k + {"links": -1, "rechts": 1}.get(knop, 0)) % len(rijen[self.r])

    def wissel(self):
        self.blad = (self.blad + 1) % len(BLADEN)
        self.r = min(self.r, len(self.rijen) - 1)
        self.k = min(self.k, len(self.rijen[self.r]) - 1)

    @property
    def teken(self):
        return self.rijen[self.r][self.k]
