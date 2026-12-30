"""De plaatjes van de winkel: ophalen in een eigen draad, nakijken en bewaren op de kaart. Zonder scherm; het beeld wacht hier nooit op.

    pad, onderweg = platen.pad(app)     meteen klaar: het bestand (of None), en of er nog een (nieuwer) plaatje aankomt
    platen.vul(apps)                    ook de rest alvast halen, achteraan in de rij
    platen.opruimen(apps)               alles weg wat niet bij deze apps hoort
    platen.klaar = functie              wordt geroepen als er een plaatje is dat iemand wilde zien
    platen.bezet = functie              zolang die True geeft (er draait een spel) wordt er niets gehaald

In winkel.json: "plaat": {"url", "sha256", "maat"}. Klopt daar iets niet, dan blijft de app gewoon te halen en komt de getekende hoes.
"""
import hashlib
import os
import re
import threading
import time

GROOTST = 300_000


def info(a):
    """(bestandsnaam, regel) van het plaatje van een app, of None als er geen is of als de regel raar is."""
    p = a.get("plaat")
    try:
        if re.fullmatch(r"[0-9a-f]{64}", p["sha256"]) and type(p["maat"]) is int and 0 < p["maat"] <= GROOTST and isinstance(p["url"], str):
            return f"{a['id']}-{p['sha256'][:12]}.png", p
    except (KeyError, TypeError):
        pass
    return None


class Lijn:
    """Een open verbinding voor veel kleine bestanden achter elkaar: elke keer opnieuw verbinden kost de Pi veel meer tijd."""

    def __init__(self):
        self.wie = self.c = None

    def dicht(self):
        if self.c:
            self.c.close()
        self.wie = self.c = None

    def haal(self, url, maat):
        import http.client
        from urllib.parse import urlsplit
        d = urlsplit(url)
        if d.scheme != "https" and not os.environ.get("ZAKBOY_WINKEL"):
            raise ValueError("geen https")
        oud = self.wie == (d.scheme, d.netloc)
        for keer in range(1 + oud):          # een oude verbinding kan intussen dicht zijn: dan een keer opnieuw
            if self.wie != (d.scheme, d.netloc):
                self.dicht()
                soort = http.client.HTTPSConnection if d.scheme == "https" else http.client.HTTPConnection
                self.wie, self.c = (d.scheme, d.netloc), soort(d.netloc, timeout=15)
            try:
                self.c.request("GET", d.path, headers={"User-Agent": "ZAKBOY-OS"})
                r = self.c.getresponse()
                t = r.read(maat + 1)
                if r.status != 200 or not r.isclosed():
                    self.dicht()
                if r.status != 200:
                    raise ValueError(f"antwoord {r.status}")
                return t
            except (OSError, http.client.HTTPException):
                self.dicht()
                if not oud or keer:
                    raise


class Platen:
    def __init__(self, map_):
        self.map, self.er, self.wil, self.mis, self.gevraagd = map_, None, [], set(), set()
        self.rust, self.draad, self.slot = 0.0, None, threading.Condition()
        self.klaar, self.bezet = lambda: None, lambda: False

    def _kijk(self):
        if self.er is None:
            er = {}
            try:
                with os.scandir(self.map) as rij:
                    er = {f.name: f.stat().st_size for f in rij if f.name.endswith(".png")}
            except OSError:
                pass
            self.er = er

    def pad(self, a):
        i = info(a)
        self._kijk()
        if i and self.er.get(i[0]) == i[1]["maat"]:
            return os.path.join(self.map, i[0]), False
        voor = re.compile(re.escape(a["id"]) + r"-[0-9a-f]{12}\.png")
        oud = next((n for n in list(self.er) if voor.fullmatch(n) and not (i and n == i[0])), None)
        komt = bool(i) and i[0] not in self.mis and time.monotonic() >= self.rust
        if komt:
            self.gevraagd.add(i[0])
            self._wil([i], vooraan=True)
        return os.path.join(self.map, oud) if oud else None, komt

    def vul(self, apps):
        self._kijk()
        r = [i for i in map(info, apps) if i and i[0] not in self.mis and self.er.get(i[0]) != i[1]["maat"]]
        if r and time.monotonic() >= self.rust:
            self._wil(r, vooraan=False)

    def _wil(self, r, vooraan):
        with self.slot:
            namen = {i[0] for i in r}
            if vooraan:
                self.wil = r + [i for i in self.wil if i[0] not in namen]
            else:
                al = {i[0] for i in self.wil}
                self.wil += [i for i in r if i[0] not in al]
            if self.draad is None:
                self.draad = threading.Thread(target=self._werk, daemon=True)
                self.draad.start()
            self.slot.notify_all()

    def _werk(self):
        lijn = Lijn()
        while True:
            with self.slot:
                if not self.wil:
                    self.slot.wait(20)
                if not self.wil:             # een tijd niets te doen: opruimen, de volgende vraag begint een nieuwe draad
                    self.draad = None
                    lijn.dicht()
                    return
                naam, p = self.wil.pop(0)
            while self.bezet():
                time.sleep(1)
            if self.er.get(naam) == p["maat"]:
                continue
            try:
                t = lijn.haal(p["url"], p["maat"])
                if len(t) != p["maat"] or hashlib.sha256(t).hexdigest() != p["sha256"]:
                    raise ValueError("het plaatje klopt niet")
            except ValueError as fout:       # deze is niet goed: niet blijven proberen
                print("plaat:", naam, fout, flush=True)
                self.mis.add(naam)
            except Exception as fout:        # geen internet: even rust, straks opnieuw als iemand erom vraagt
                print("platen:", repr(fout), flush=True)
                with self.slot:
                    self.wil, self.rust = [], time.monotonic() + 30
            else:
                try:
                    os.makedirs(self.map, exist_ok=True)
                    doel = os.path.join(self.map, naam)
                    with open(doel + ".nieuw", "wb") as f:
                        f.write(t)
                    os.replace(doel + ".nieuw", doel)
                    self.er[naam] = len(t)
                except OSError as fout:      # volle kaart
                    print("plaat:", naam, fout, flush=True)
                    self.mis.add(naam)
            if naam in self.gevraagd:
                self.gevraagd.discard(naam)
                self.klaar()

    def opruimen(self, apps):
        """Na een nieuwe lijst: plaatjes van verdwenen apps weg. Een oude versie blijft tot de nieuwe er is."""
        self._kijk()
        self.mis, self.rust = set(), 0.0
        goed = {a["id"]: info(a) for a in apps}
        for n in list(self.er):
            wie = n[:-17]                    # <id>-<12 tekens>.png
            i = goed.get(wie)
            if wie not in goed or i and i[0] != n and self.er.get(i[0]) == i[1]["maat"]:
                try:
                    os.remove(os.path.join(self.map, n))
                except OSError:
                    pass
                self.er.pop(n, None)
