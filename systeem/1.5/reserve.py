"""Reservekopie: opgeslagen spellen, scores en instellingen in een zip in ZAKBOY > reservekopie. Zonder scherm.

Wat erin gaat staat hieronder vast. Wifi, wachtwoorden en de inloggegevens van de browser zitten er NIET in.
"""
import os
import re
import zipfile

NAAM = re.compile(r"zakboy-(\d{4})\.zip")
BEWAAR = 8                                  # zoveel kopieen blijven er staan
MAX = 300 * 1024 * 1024
MAPPEN = ("opgeslagen", "bouwblok")         # in ZAKBOY op de kaart


def _map(data):
    return os.path.join(data, "reservekopie")


def _namen(data):
    try:
        return sorted((n for n in os.listdir(_map(data)) if NAAM.fullmatch(n)), reverse=True)
    except OSError:
        return []


def _bronnen(data, thuis):
    """(naam in de zip, echt pad)"""
    uit = []
    for m in MAPPEN:
        for map_, _, namen in os.walk(os.path.join(data, m)):
            for n in sorted(namen):
                if not n.endswith(".nieuw") and not n.startswith("."):
                    p = os.path.join(map_, n)
                    uit.append(("kaart/" + os.path.relpath(p, data).replace(os.sep, "/"), p))
    if os.path.isfile(os.path.join(thuis, "instellingen.json")):
        uit.append(("thuis/instellingen.json", os.path.join(thuis, "instellingen.json")))
    apps = os.path.join(thuis, "apps")
    if os.path.isdir(apps):
        uit += [("thuis/apps/" + n, os.path.join(apps, n)) for n in sorted(os.listdir(apps)) if n.endswith(".json")]
    return uit


def lijst(data):
    """Nieuwste eerst: [(tekst voor in het menu, naam)]"""
    uit = []
    for n in _namen(data):
        try:
            with zipfile.ZipFile(os.path.join(_map(data), n)) as z:
                d = max((i.date_time for i in z.infolist()), default=None)
                uit.append((f"nr {int(NAAM.fullmatch(n)[1])}, {d[2]}-{d[1]}-{d[0]}" if d else n, n))
        except (OSError, zipfile.BadZipFile):
            uit.append((n + " (stuk)", n))
    return uit


def maak(data, thuis):
    os.makedirs(_map(data), exist_ok=True)
    oud = _namen(data)
    naam = f"zakboy-{(int(NAAM.fullmatch(oud[0])[1]) + 1 if oud else 1) % 10000:04}.zip"
    doel, bron = os.path.join(_map(data), naam), _bronnen(data, thuis)
    try:
        with open(doel + ".nieuw", "wb") as f:
            with zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED, compresslevel=3, strict_timestamps=False) as z:
                for n, p in bron:
                    z.write(p, n)
            f.flush()
            os.fsync(f.fileno())
        os.replace(doel + ".nieuw", doel)
    finally:
        if os.path.exists(doel + ".nieuw"):
            os.remove(doel + ".nieuw")
    for n in _namen(data)[BEWAAR:]:
        os.remove(os.path.join(_map(data), n))
    return len(bron), naam


def _doel(n, data, thuis):
    """Alleen de vaste plekken: een geknoeide zip kan nergens anders schrijven."""
    d = n.split("/")
    if any(x in ("", ".", "..") or "\\" in x or ":" in x for x in d):
        return None
    if d[0] == "kaart" and len(d) > 2 and d[1] in MAPPEN:
        return os.path.join(data, *d[1:])
    if n == "thuis/instellingen.json" or len(d) == 3 and d[:2] == ["thuis", "apps"] and n.endswith(".json"):
        return os.path.join(thuis, *d[1:])
    return None


def zet_terug(data, thuis, naam):
    """Eerst alles nakijken, dan een kopie van nu maken, dan pas terugzetten."""
    if not NAAM.fullmatch(naam):
        raise ValueError(naam)
    with zipfile.ZipFile(os.path.join(_map(data), naam)) as z:
        i = [q for q in z.infolist() if not q.is_dir()]
        plek = [(q, _doel(q.filename, data, thuis)) for q in i]
        if not i or any(p is None for _, p in plek) or sum(q.file_size for q in i) > MAX or z.testzip():
            raise ValueError("deze zip klopt niet")
        inhoud = open(z.filename, "rb").read()
    maak(data, thuis)
    import io
    with zipfile.ZipFile(io.BytesIO(inhoud)) as z:          # maak() kan de oudste net opgeruimd hebben
        for q, p in plek:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p + ".nieuw", "wb") as f:
                f.write(z.read(q))
                f.flush()
                os.fsync(f.fileno())
            os.replace(p + ".nieuw", p)
    return len(plek)
