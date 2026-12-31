"""Reservekopie: opgeslagen spellen, scores en instellingen in een zip in ZAKBOY > reservekopie. Zonder scherm.

Wat erin gaat staat hieronder vast. Wifi, wachtwoorden en de inloggegevens van de browser zitten er NIET in.
"""
import errno
import os
import re
import shutil
import zipfile
import zlib

NAAM = re.compile(r"zakboy-(\d{4})\.zip")
BEWAAR = 8                                  # zoveel kopieen blijven er staan
MAX = 300 * 1024 * 1024
TERUG = ".terug.nieuw"                      # zo heet een bestand dat klaarstaat om teruggezet te worden
MAPPEN = ("opgeslagen", "bouwblok")         # in ZAKBOY op de kaart. Een map erbij? Dan weigert ZAKBOY 1.5 de kopie


class Stuk(ValueError):
    """De kopie zelf klopt niet. Er is niets veranderd."""


class Vol(OSError):
    """Er past niets meer bij. Er is niets veranderd."""


class Half(Exception):
    """Het ging mis tijdens het omwisselen en terugdraaien lukte ook niet. Alles van net zit in de kopie die in args staat."""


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


def _ruim_op(data, thuis):
    """Resten van een keer dat de stroom uitviel tijdens het terugzetten."""
    for begin in [os.path.join(data, m) for m in MAPPEN] + [os.path.join(thuis, "apps")]:
        for map_, _, namen in os.walk(begin):
            for n in namen:
                if n.endswith(TERUG):
                    _weg(os.path.join(map_, n))
    _weg(os.path.join(thuis, "instellingen.json" + TERUG))


def _weg(pad):
    try:
        os.remove(pad)
    except OSError:
        pass


def maak(data, thuis, houd=None):
    """houd = een kopie die niet opgeruimd mag worden, ook al is hij oud."""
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
        if n != houd:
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


def _schrijf(z, q, naar):
    os.makedirs(os.path.dirname(naar), exist_ok=True)
    with z.open(q) as g, open(naar, "wb") as f:              # in stukjes: de case heeft weinig geheugen
        shutil.copyfileobj(g, f, 1 << 16)
        f.flush()
        os.fsync(f.fileno())


def _lees(data, thuis, naam):
    """[(ding in de zip, echt pad)], of Stuk."""
    try:
        with zipfile.ZipFile(os.path.join(_map(data), naam)) as z:
            i = [q for q in z.infolist() if not q.is_dir()]
            plek = [(q, _doel(q.filename, data, thuis)) for q in i]
            if not i or any(p is None for _, p in plek) or sum(q.file_size for q in i) > MAX or z.testzip():
                raise Stuk("deze zip klopt niet")
            return plek
    except (zipfile.BadZipFile, zlib.error, EOFError, OSError, RuntimeError, NotImplementedError) as fout:
        raise Stuk(str(fout)) from fout


def _past(data, thuis, plek):
    """Vooraf: past de kopie van nu erbij, en alles wat we klaarzetten?"""
    nodig = {data: sum(os.path.getsize(p) for _, p in _bronnen(data, thuis)), thuis: 0}
    for q, p in plek:
        nodig[data if q.filename.startswith("kaart/") else thuis] += q.file_size + 4096
    os.makedirs(thuis, exist_ok=True)
    if os.stat(data).st_dev == os.stat(thuis).st_dev:
        nodig = {data: sum(nodig.values())}
    for waar, n in nodig.items():
        if shutil.disk_usage(waar).free < n + 2 * 1024 * 1024:
            raise Vol(errno.ENOSPC, "vol")


def zet_terug(data, thuis, naam):
    """Eerst alles nakijken, dan een kopie van nu maken, dan alles ernaast klaarzetten, en pas dan omwisselen.
    Gaat er iets mis, dan is er niets veranderd: Stuk, Vol of een gewone OSError. Alleen bij Half wel; dan staat alles in de kopie van nu."""
    if not NAAM.fullmatch(naam):
        raise Stuk(naam)
    _ruim_op(data, thuis)
    plek = _lees(data, thuis, naam)
    _past(data, thuis, plek)
    nu, klaar = None, []
    try:
        nu = maak(data, thuis, houd=naam)[1]
        with zipfile.ZipFile(os.path.join(_map(data), naam)) as z:
            for q, p in plek:
                klaar.append(p)
                _schrijf(z, q, p + TERUG)
        gedaan = []
        try:
            for _, p in plek:
                gedaan.append(p)
                os.replace(p + TERUG, p)
        except OSError:
            _draai_terug(data, thuis, nu, gedaan)
            raise
    except OSError as fout:
        if fout.errno == errno.ENOSPC:
            raise Vol(errno.ENOSPC, "vol") from fout
        raise
    finally:
        for p in klaar:
            _weg(p + TERUG)
    return len(plek)


def _draai_terug(data, thuis, nu, gedaan):
    """Wat al omgewisseld was weer zoals het was."""
    try:
        with zipfile.ZipFile(os.path.join(_map(data), nu)) as z:
            was = {_doel(q.filename, data, thuis): q for q in z.infolist()}
            for p in gedaan:
                if p in was:
                    _schrijf(z, was[p], p + TERUG)
                    os.replace(p + TERUG, p)
                elif os.path.exists(p):
                    os.remove(p)
    except (OSError, zipfile.BadZipFile, zlib.error) as fout:
        raise Half(nu) from fout
