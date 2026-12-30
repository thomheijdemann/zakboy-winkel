"""De app store van ZAKBOY OS: lijst ophalen, apps binnenhalen, nakijken en weggooien. Zonder scherm (dat doet zakboy.py).

Elk bestand moet precies de vingerafdruk (sha256) hebben die in de lijst staat, anders komt het er niet op.
Soorten: spel (een rom in ZAKBOY > spellen), python (een eigen programma), site (een website als app).
"""
import hashlib
import json
import os
import re
import shutil
import tarfile
import urllib.request

ADRES = os.environ.get("ZAKBOY_WINKEL", "https://thomheijdemann.github.io/zakboy-winkel/winkel.json")
MAX = 40 * 1024 * 1024
SOORTEN = ("spel", "python", "site")
SYSTEEM = {"gb": ".gb", "gbc": ".gbc", "gba": ".gba", "nes": ".nes", "snes": ".sfc"}


class Fout(Exception):
    """Een fout die je zo aan de speler kunt laten zien."""


def _open(url, wacht=25):
    if not url.startswith("https://") and not os.environ.get("ZAKBOY_WINKEL"):
        raise Fout("Dit adres is niet veilig.")
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "ZAKBOY-OS"}), timeout=wacht)


def klopt(a):
    """Alleen nette regels uit de lijst: zo kan een app nooit buiten zijn eigen map schrijven."""
    try:
        if not re.fullmatch(r"[a-z0-9-]{1,40}", a["id"]) or a["soort"] not in SOORTEN or not isinstance(a["versie"], int) or not a["naam"]:
            return False
        for b in a.get("bestanden", []):
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 ._-]{0,60}", b["naam"]) or not re.fullmatch(r"[0-9a-f]{64}", b["sha256"]):
                return False
            if not 0 < b["maat"] <= MAX or not isinstance(b["url"], str):
                return False
        if a["soort"] == "spel":
            return len(a["bestanden"]) == 1 and a["bestanden"][0]["naam"].endswith(SYSTEEM[a["systeem"]])
        if a["soort"] == "python":
            return any(b["naam"] == "main.py" for b in a["bestanden"])
        return a["url"].startswith("https://")
    except (KeyError, TypeError, AttributeError):
        return False


class Winkel:
    def __init__(self, data, thuis):
        self.data, self.thuis = data, thuis
        self.map = os.path.join(os.path.dirname(os.path.dirname(thuis)), ".local", "share", "zakboy-apps")
        self.lijst_pad, self.heb_pad = os.path.join(thuis, "winkel.json"), os.path.join(thuis, "apps.json")
        self.heb = {i: a for i, a in self._lees(self.heb_pad, {}).items() if klopt(a)}
        self.lijst = [a for a in self._lees(self.lijst_pad, []) if klopt(a)]

    @staticmethod
    def _lees(pad, anders):
        try:
            with open(pad, encoding="utf-8") as f:
                r = json.load(f)
            return r if isinstance(r, type(anders)) else anders
        except (OSError, ValueError):
            return anders

    @staticmethod
    def _schrijf(pad, wat):
        os.makedirs(os.path.dirname(pad), exist_ok=True)
        with open(pad + ".nieuw", "w", encoding="utf-8") as f:
            json.dump(wat, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(pad + ".nieuw", pad)

    def ververs(self):
        """Haalt de nieuwste lijst op. Lukt dat niet, dan blijft de vorige staan."""
        with _open(ADRES) as r:
            ruw = json.loads(r.read(2_000_000))
        self.lijst = [a for a in ruw.get("apps", []) if klopt(a)]
        self._schrijf(self.lijst_pad, self.lijst)

    def stand(self, a):
        """'nieuw' (heb je niet), 'heb' of 'update'."""
        mijn = self.heb.get(a["id"])
        if not mijn:
            return "nieuw"
        return "update" if a["versie"] > mijn["versie"] else "heb"

    def maat(self, a):
        return sum(b["maat"] for b in a.get("bestanden", []))

    def _pad_spel(self, a):
        return os.path.join(self.data, "spellen", a["systeem"], a["bestanden"][0]["naam"])

    def app_map(self, a):
        return os.path.join(self.map, a["id"])

    def haal(self, a, voortgang=lambda deel: None):
        if not klopt(a):
            raise Fout("Deze app klopt niet.")
        nodig, gehad = self.maat(a), 0
        plek = self.data if a["soort"] == "spel" else os.path.expanduser("~")
        if shutil.disk_usage(plek).free < nodig * 3 + 20 * 1024 * 1024:
            raise Fout("Er is te weinig ruimte.")
        tijdelijk = self.app_map(a) + ".nieuw"
        shutil.rmtree(tijdelijk, ignore_errors=True)
        os.makedirs(tijdelijk)
        try:
            for b in a.get("bestanden", []):
                som, n, doel = hashlib.sha256(), 0, os.path.join(tijdelijk, b["naam"])
                with _open(b["url"]) as r, open(doel, "wb") as f:
                    while stuk := r.read(65536):
                        n += len(stuk)
                        if n > b["maat"]:
                            break
                        som.update(stuk)
                        f.write(stuk)
                        voortgang((gehad + n) / nodig)
                if n != b["maat"] or som.hexdigest() != b["sha256"]:
                    raise Fout("Het bestand klopt niet.\nEr is niets veranderd.")
                gehad += n
                if b["naam"].endswith(".tgz"):
                    with tarfile.open(doel) as t:
                        t.extractall(tijdelijk, filter="data")
                    os.remove(doel)
            if a["soort"] == "spel":
                doel = self._pad_spel(a)
                os.makedirs(os.path.dirname(doel), exist_ok=True)
                shutil.copyfile(os.path.join(tijdelijk, a["bestanden"][0]["naam"]), doel + ".nieuw")
                os.replace(doel + ".nieuw", doel)
            elif a["soort"] == "python":
                shutil.rmtree(self.app_map(a), ignore_errors=True)
                os.rename(tijdelijk, self.app_map(a))
            os.sync() if hasattr(os, "sync") else None
        finally:
            shutil.rmtree(tijdelijk, ignore_errors=True)
        self.heb[a["id"]] = a
        self._schrijf(self.heb_pad, self.heb)

    def weg(self, a):
        mijn = self.heb.pop(a["id"], None)
        if not mijn:
            return
        self._schrijf(self.heb_pad, self.heb)
        if mijn["soort"] == "spel":          # je opgeslagen spel (in ZAKBOY > opgeslagen) blijft staan
            try:
                os.remove(self._pad_spel(mijn))
            except OSError:
                pass
        else:
            shutil.rmtree(self.app_map(mijn), ignore_errors=True)

    def apps(self):
        """Wat er in het menu Apps hoort: alles behalve spellen, die staan al bij Spellen."""
        return sorted((a for a in self.heb.values() if a["soort"] != "spel"), key=lambda a: a["naam"].lower())
