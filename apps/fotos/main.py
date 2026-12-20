"""Foto's: bekijk foto's en tekeningen op je case, en stuur foto's vanaf je telefoon via wifi.
Foto's staan in ZAKBOY > fotos (zelf erop zetten mag ook), tekeningen uit Tekenen in ZAKBOY > tekeningen.
"""
import hashlib
import http.server
import os
import random
import re
import shutil
import socket
import threading
import urllib.parse

import pygame
from app import App, WIT, GRIJS, ZWART

DATA = os.environ.get("ZAKBOY_DATA", "/zakboy")
MAPPEN = [os.path.join(DATA, "fotos"), os.path.join(DATA, "tekeningen")]
CACHE = os.path.expanduser("~/.cache/zakboy/fotos")
SOORTEN = (".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp")
ROZE, DONKER = (220, 70, 130), (40, 16, 30)
POORT, MAX = 8080, 40 * 1024 * 1024
KOLOM, RIJ, DB, DH = 4, 3, 74, 56          # raster met kleine plaatjes

PAGINA = """<!doctype html><html lang="nl"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>ZAKBOY foto's</title>
<style>body{background:#101012;color:#f4f4f0;font:17px/1.5 sans-serif;max-width:560px;margin:0 auto;padding:20px}h1{background:#dc4682;padding:10px 14px}
#vak{border:3px dashed #dc4682;padding:40px 16px;text-align:center;cursor:pointer}#vak.boven{background:#2a1620}li{margin:4px 0}.ok{color:#5abe5a}.fout{color:#e65046}small{color:#9a9aa0}</style>
<h1>ZAKBOY foto's</h1><div id="vak">Sleep je foto's hierheen<br>of tik om ze te kiezen<br><small>ze worden eerst kleiner gemaakt, dan gaat het snel</small></div>
<input id="kies" type="file" multiple accept="image/*" hidden><ul id="lijst"></ul>
<p><small>Klaar? Druk op de case op B: je foto's staan in het album.</small></p>
<script>
const vak=document.getElementById('vak'),kies=document.getElementById('kies'),lijst=document.getElementById('lijst');let rij=Promise.resolve();
vak.onclick=()=>kies.click();kies.onchange=()=>stuur(kies.files);
vak.ondragover=e=>{e.preventDefault();vak.classList.add('boven')};vak.ondragleave=()=>vak.classList.remove('boven');
vak.ondrop=e=>{e.preventDefault();vak.classList.remove('boven');stuur(e.dataTransfer.files)};
async function klein(f){const b=await createImageBitmap(f,{imageOrientation:'from-image'});const s=Math.min(1,1280/Math.max(b.width,b.height));
 const c=document.createElement('canvas');c.width=Math.round(b.width*s);c.height=Math.round(b.height*s);c.getContext('2d').drawImage(b,0,0,c.width,c.height);
 return await new Promise(r=>c.toBlob(r,'image/jpeg',0.85))}
function stuur(fs){for(const f of fs){const li=document.createElement('li');lijst.appendChild(li);
 if(!f.type.startsWith('image/')){li.textContent=f.name+': dit is geen foto';li.className='fout';continue}
 li.textContent=f.name+' ...';const naam=f.name.replace(/\\.[^.]*$/,'')+'.jpg';
 rij=rij.then(()=>klein(f)).then(b=>fetch(location.pathname.replace(/\\/$/,'')+'/stuur?naam='+encodeURIComponent(naam),{method:'POST',body:b}))
 .then(r=>r.text().then(t=>{li.textContent=f.name+': '+t;li.className=r.ok?'ok':'fout'}))
 .catch(()=>{li.textContent=f.name+': lukt niet (is de app nog open?)';li.className='fout'})}}
</script></html>"""


def mijn_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.0.2.1", 9))
        return s.getsockname()[0]
    except OSError:
        return ""
    finally:
        s.close()


def nette_naam(n):
    n = os.path.basename(n.replace("\\", "/"))
    stam, eind = os.path.splitext(n)
    stam = re.sub(r"[^\w\- ()'&,.]", "_", stam).strip(" .")[:80] or "foto"
    return stam + eind.lower()


def zoek():
    uit = []
    for m in MAPPEN:
        for map_, _, namen in os.walk(m):
            uit += [os.path.join(map_, n) for n in namen if n.lower().endswith(SOORTEN) and not n.startswith(".")]
    return sorted(uit, key=lambda p: (-os.path.getmtime(p), p))


def laad(pad, b, h):
    """Plaatje laden en passend maken in b x h (beeldverhouding blijft)."""
    p = pygame.image.load(pad)
    pb, ph = p.get_size()
    s = min(b / pb, h / ph)
    nb, nh = max(1, round(pb * s)), max(1, round(ph * s))
    if s < 0.5:                                    # eerst grof kleiner: veel sneller op de Pi
        p = pygame.transform.scale(p, (max(nb * 2, 1), max(nh * 2, 1)))
    return pygame.transform.smoothscale(p.convert() if pygame.display.get_surface() else p, (nb, nh))


class Server:
    def __init__(self):
        self.code = f"{random.randint(0, 9999):04d}"
        self.binnen, self.melding, self.http = [], "", None

    def start(self):
        if self.http:
            return
        app = self
        os.makedirs(MAPPEN[0], exist_ok=True)

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def antwoord(self, code, tekst, soort="text/plain"):
                if self.command == "POST" and code != 200:
                    lang = int(self.headers.get("Content-Length") or 0)
                    if 0 < lang <= 1 << 20:
                        self.rfile.read(lang)
                    else:
                        self.close_connection = True
                d = tekst.encode()
                self.send_response(code)
                self.send_header("Content-Type", soort + "; charset=utf-8")
                self.send_header("Content-Length", str(len(d)))
                self.end_headers()
                self.wfile.write(d)

            def do_GET(self):
                if urllib.parse.urlsplit(self.path).path.strip("/") == app.code:
                    self.antwoord(200, PAGINA, "text/html")
                else:
                    self.antwoord(404, "Typ het adres precies zoals het op de case staat, met de code erachter.")

            def do_POST(self):
                u = urllib.parse.urlsplit(self.path)
                if u.path.strip("/") != app.code + "/stuur":
                    return self.antwoord(403, "verkeerde code")
                naam = nette_naam(urllib.parse.parse_qs(u.query).get("naam", [""])[0])
                lang = int(self.headers.get("Content-Length") or 0)
                if not naam.lower().endswith((".jpg", ".jpeg", ".png")):
                    return self.antwoord(415, "alleen jpg of png")
                if not 0 < lang <= MAX:
                    return self.antwoord(413, "te groot")
                if shutil.disk_usage(MAPPEN[0]).free < lang + 50 * 1024 * 1024:
                    return self.antwoord(507, "de kaart is vol")
                doel = os.path.join(MAPPEN[0], naam)
                stam, eind = os.path.splitext(doel)
                n = 2
                while os.path.exists(doel):
                    doel, n = f"{stam} ({n}){eind}", n + 1
                tijdelijk = os.path.join(MAPPEN[0], ".binnenkomend-" + app.code)
                try:
                    with open(tijdelijk, "wb") as f:
                        rest = lang
                        while rest:
                            blok = self.rfile.read(min(rest, 1 << 16))
                            if not blok:
                                raise OSError("verbinding weg")
                            f.write(blok)
                            rest -= len(blok)
                        f.flush()
                        os.fsync(f.fileno())
                    os.replace(tijdelijk, doel)
                except OSError as fout:
                    try:
                        os.remove(tijdelijk)
                    except OSError:
                        pass
                    return self.antwoord(500, f"mislukt: {fout}")
                app.binnen.append(os.path.basename(doel))
                self.antwoord(200, "staat erop")
        try:
            http.server.ThreadingHTTPServer.allow_reuse_address = os.name != "nt"
            self.http = http.server.ThreadingHTTPServer(("0.0.0.0", POORT), H)
            threading.Thread(target=self.http.serve_forever, daemon=True).start()
        except OSError as fout:
            self.melding = f"Kan niet luisteren: {fout}"
        print("fotos: code", self.code, flush=True)

    def stop(self):
        if self.http:
            self.http.shutdown()
            self.http.server_close()
            self.http = None


class Fotos:
    def __init__(self):
        self.a = App(20)
        self.lijst, self.kies, self.boven = zoek(), 0, 0
        self.duim, self.beeld, self.beeld_pad = {}, None, None
        self.stand, self.zoom, self.zx, self.zy, self.dia, self.dia_klok, self.weg_vraag = "raster", 1, 0.5, 0.5, False, 0.0, False
        self.server, self.ip, self.melding = Server(), "", ""
        os.makedirs(CACHE, exist_ok=True)

    # --- kleine plaatjes, een per beeld, met een cache op de kaart -----------
    def duimpje(self, pad):
        if pad in self.duim:
            return self.duim[pad]
        sleutel = hashlib.sha1(f"{pad}{os.path.getmtime(pad)}".encode()).hexdigest()[:16]
        c = os.path.join(CACHE, sleutel + ".png")
        try:
            p = pygame.image.load(c).convert() if os.path.exists(c) else None
            if p is None:
                p = laad(pad, DB - 4, DH - 4)
                pygame.image.save(p, c)
        except (pygame.error, OSError, ValueError) as fout:
            print("fotos:", pad, fout, flush=True)
            p = False
        self.duim[pad] = p
        return p

    def toon_groot(self):
        pad = self.lijst[self.kies]
        if pad != self.beeld_pad:
            d = self.a.doek
            d.blok(0, 0, 320, 240, ZWART)
            d.tekst("Laden...", 160, 112, 11, GRIJS, lijn="midden")
            self.a.toon()
            try:
                self.beeld = laad(pad, 320 * d.f * 2, 240 * d.f * 2)   # ruim, voor inzoomen
            except (pygame.error, OSError, ValueError, MemoryError) as fout:
                print("fotos:", pad, fout, flush=True)
                self.beeld = None
            self.beeld_pad = pad

    def ververs(self):
        self.lijst = zoek()
        self.kies = min(self.kies, max(0, len(self.lijst) - 1))

    # --- knoppen -------------------------------------------------------------
    def knop(self, k):
        n = len(self.lijst)
        if self.stand == "sturen":
            if k == "b":
                self.server.stop()
                self.stand = "raster"
                self.ververs()
            return
        if self.stand == "raster":
            if k == "b":
                self.a.stop()
            elif k == "start":
                self.server.start()
                self.stand = "sturen"
            elif n and k in ("links", "rechts", "op", "neer"):
                self.kies = max(0, min(n - 1, self.kies + {"links": -1, "rechts": 1, "op": -KOLOM, "neer": KOLOM}[k]))
            elif n and k == "a":
                self.stand, self.zoom, self.zx, self.zy, self.weg_vraag = "groot", 1, 0.5, 0.5, False
            return
        # groot
        if self.weg_vraag:
            if k == "x":
                try:
                    os.remove(self.lijst[self.kies])
                    self.melding = "Weggegooid."
                except OSError as fout:
                    self.melding = f"Lukt niet: {fout}"
                self.ververs()
                self.beeld_pad = None
                if not self.lijst:
                    self.stand = "raster"
            self.weg_vraag = False
            return
        if k == "b":
            if self.zoom > 1:
                self.zoom = 1
            else:
                self.stand, self.dia = "raster", False
        elif k == "a":
            self.zoom = 1 if self.zoom >= 4 else self.zoom * 2
        elif k == "y":
            self.dia, self.dia_klok = not self.dia, 0.0
        elif k == "x":
            self.weg_vraag = True
        elif self.zoom > 1 and k in ("links", "rechts", "op", "neer"):
            st = 0.25 / self.zoom
            self.zx = min(1, max(0, self.zx + {"links": -st, "rechts": st}.get(k, 0)))
            self.zy = min(1, max(0, self.zy + {"op": -st, "neer": st}.get(k, 0)))
        elif k in ("links", "rechts") and n:
            self.kies = (self.kies + (1 if k == "rechts" else -1)) % n
            self.melding = ""

    # --- tekenen -------------------------------------------------------------
    def teken(self):
        a, d = self.a, self.a.doek
        if self.stand == "sturen":
            a.balk("Foto's sturen", ROZE, "B = klaar")
            if self.server.melding:
                d.tekst(self.server.melding, 10, 40, 11, (230, 80, 70))
            elif not self.ip:
                d.tekst("Geen wifi.", 10, 40, 14, (230, 80, 70))
                d.tekst("Zet eerst wifi aan in Instellingen.", 10, 62, 11, GRIJS)
            else:
                d.tekst("Typ op je telefoon of pc (zelfde wifi):", 10, 34, 10, GRIJS)
                d.tekst(f"{self.ip}:{POORT}/{self.server.code}", 10, 50, 15, WIT, True)
                d.tekst("Kies je foto's in de pagina.", 10, 76, 10, GRIJS)
            if self.server.binnen:
                d.tekst(f"Erbij gekomen: {len(self.server.binnen)}", 10, 100, 11, (90, 190, 90), True)
                for i, n in enumerate(self.server.binnen[-5:][::-1]):
                    d.tekst(n[:40], 18, 118 + i * 16, 10, WIT)
            return
        if self.stand == "raster":
            a.balk("Foto's", ROZE, "A = bekijken   Start = foto's sturen   B = terug")
            if not self.lijst:
                d.tekst("Nog geen foto's.", 10, 44, 13, WIT, True)
                d.tekst("Druk op Start om foto's te sturen", 10, 70, 11, GRIJS)
                d.tekst("vanaf je telefoon (via wifi), of zet", 10, 86, 11, GRIJS)
                d.tekst("ze op de kaart in ZAKBOY > fotos.", 10, 102, 11, GRIJS)
                return
            r = self.kies // KOLOM
            if r < self.boven:
                self.boven = r
            if r >= self.boven + RIJ:
                self.boven = r - RIJ + 1
            nieuw = 0
            for i in range(self.boven * KOLOM, min(len(self.lijst), (self.boven + RIJ) * KOLOM)):
                k, rr = i % KOLOM, i // KOLOM - self.boven
                x, y = 12 + k * (DB + 2), 32 + rr * (DH + 6)
                if i == self.kies:
                    d.blok(x - 2, y - 2, DB + 4, DH + 4, ROZE)
                d.blok(x, y, DB, DH, (28, 28, 32))
                pad = self.lijst[i]
                if pad not in self.duim and nieuw >= 1:
                    continue                      # een nieuw plaatje per beeld: de knoppen blijven vlot
                if pad not in self.duim:
                    nieuw += 1
                p = self.duimpje(pad)
                if p:
                    f = d.f
                    pw, ph = p.get_size()
                    if f != 1:
                        p = pygame.transform.scale(p, (pw * f, ph * f))
                    a.beeld.blit(p, (d.ox + (x + (DB - pw) // 2) * f, d.oy + (y + (DH - ph) // 2) * f))
                elif p is False:
                    d.tekst("?", x + DB // 2, y + DH // 2 - 8, 14, GRIJS, lijn="midden")
            d.tekst(f"{self.kies + 1} / {len(self.lijst)}", 312, 6, 10, WIT, lijn="rechts")
            return
        # groot
        self.toon_groot()
        d.vul(ZWART)
        if self.beeld:
            sb, sh = 320 * d.f, 240 * d.f
            sleutel = (self.beeld_pad, self.zoom, self.zx, self.zy, sb, sh)
            if getattr(self, "_klaar", (None,))[0] != sleutel:
                self._klaar = (sleutel, self.maak_scherm(sb, sh))
            q = self._klaar[1]
            a.beeld.blit(q, (d.ox + (sb - q.get_width()) // 2, d.oy + (sh - q.get_height()) // 2))
        else:
            d.tekst("Dit plaatje lukt niet.", 160, 110, 11, GRIJS, lijn="midden")
        self.onderbalk()

    def maak_scherm(self, sb, sh):
        p = self.beeld
        pw, ph = p.get_size()
        s = min(sb / pw, sh / ph)
        if self.zoom == 1:
            return pygame.transform.smoothscale(p, (round(pw * s), round(ph * s))) if abs(s - 1) > 0.01 else p
        s *= self.zoom
        kb, kh = min(pw, round(sb / s)), min(ph, round(sh / s))
        x0, y0 = round((pw - kb) * self.zx), round((ph - kh) * self.zy)
        return pygame.transform.scale(p.subsurface((x0, y0, kb, kh)), (round(kb * s), round(kh * s)))

    def onderbalk(self):
        d = self.a.doek
        naam = os.path.splitext(os.path.basename(self.lijst[self.kies]))[0]
        d.blok(0, 222, 320, 18, (0, 0, 0))
        d.tekst(d.knip(naam, 9, 150), 6, 225, 9, WIT)
        hulp = "X nog een keer = weggooien" if self.weg_vraag else self.melding or ("diavoorstelling" if self.dia else f"{self.kies + 1}/{len(self.lijst)}  A zoom  Y dia  X weg")
        d.tekst(hulp, 314, 225, 9, (255, 200, 90) if self.weg_vraag else GRIJS, lijn="rechts")

    def loop(self):
        tel = 0
        while self.a.open:
            for k in self.a.knoppen():
                self.knop(k)
            if self.stand == "groot" and self.dia and len(self.lijst) > 1:
                self.dia_klok += self.a.dt
                if self.dia_klok > 4:
                    self.dia_klok, self.kies = 0.0, (self.kies + 1) % len(self.lijst)
            if self.stand == "sturen" and tel % 20 == 0:
                self.ip = mijn_ip()
            tel += 1
            self.teken()
            self.a.toon()
        self.server.stop()


if __name__ == "__main__":
    Fotos().loop()
