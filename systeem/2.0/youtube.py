"""Zoeken op YouTube zonder de zware site: alleen de zoekpagina ophalen en er de titels uit lezen.

Het afspelen doet de officiele ingebouwde speler van YouTube zelf (browser.py --speel <id>).
"""
import json
import random
import time

UA = "Mozilla/5.0 (X11; Linux aarch64) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15"


def lees(html):
    """Geeft [(titel, id, duur, kanaal)] uit een zoekpagina."""
    plek = html.find("ytInitialData = ")
    if plek < 0:
        raise ValueError("YouTube geeft een andere pagina dan verwacht")
    boom, _ = json.JSONDecoder().raw_decode(html, plek + 16)
    uit, stapel = [], [boom]
    while stapel:
        x = stapel.pop()
        if isinstance(x, dict):
            v = x.get("videoRenderer")
            if v and v.get("videoId"):
                titel = "".join(r.get("text", "") for r in v.get("title", {}).get("runs", []))
                kanaal = "".join(r.get("text", "") for r in v.get("ownerText", {}).get("runs", []))
                uit.append((titel or "?", v["videoId"], v.get("lengthText", {}).get("simpleText", "LIVE"), kanaal))
                continue
            stapel.extend(reversed(list(x.values())))
        elif isinstance(x, list):
            stapel.extend(reversed(x))
    gezien = set()
    return [r for r in uit if not (r[1] in gezien or gezien.add(r[1]))]


class Anders(Exception):
    """YouTube gaf geen zoeklijst, bijvoorbeeld een vraag om toestemming of een controle. Daar gaan we niet omheen."""


def lees_korte(html):
    """Geeft de id's van de korte filmpjes (Shorts) uit een zoekpagina."""
    plek = html.find("ytInitialData = ")
    if plek < 0:
        raise ValueError("YouTube geeft een andere pagina dan verwacht")
    boom, _ = json.JSONDecoder().raw_decode(html, plek + 16)
    uit, stapel = [], [boom]
    while stapel:
        x = stapel.pop()
        if isinstance(x, dict):
            v = x.get("reelWatchEndpoint")
            if isinstance(v, dict) and v.get("videoId"):
                uit.append(v["videoId"])
                continue
            stapel.extend(reversed(list(x.values())))
        elif isinstance(x, list):
            stapel.extend(reversed(x))
    return list(dict.fromkeys(uit))


def korte(t):
    ids = haal(t + " shorts", lees_korte)
    random.shuffle(ids)          # elke keer een andere volgorde
    return ids


def zoek(t):
    return haal(t, lees)


def haal(t, lezer):
    import urllib.parse                      # pas hier: dit laden kost bij het opstarten te veel tijd
    import urllib.request
    vraag = urllib.request.Request("https://www.youtube.com/results?" + urllib.parse.urlencode({"search_query": t, "hl": "nl", "gl": "NL"}),
                                   headers={"User-Agent": UA, "Accept-Language": "nl"})
    for beurt in (1, 2):
        with urllib.request.urlopen(vraag, timeout=25) as r:
            waar, html = r.geturl(), r.read().decode("utf-8", "replace")
        try:
            return lezer(html)
        except ValueError as fout:
            titel = html[html.find("<title>") + 7:][:60].split("<")[0] if "<title>" in html else ""
            print("youtube: geen zoeklijst", waar.split("?")[0], len(html), repr(titel), fout, flush=True)
            time.sleep(1.5)
    raise Anders()


def plaatje(wie):
    """De bytes van het kleine plaatje (320x180) dat YouTube bij een filmpje heeft."""
    import urllib.request
    vraag = urllib.request.Request(f"https://i.ytimg.com/vi/{''.join(c for c in wie if c.isalnum() or c in '-_')}/mqdefault.jpg", headers={"User-Agent": UA})
    with urllib.request.urlopen(vraag, timeout=15) as r:
        return r.read(300000)
