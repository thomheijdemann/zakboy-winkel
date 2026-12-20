"""Muziek sturen: zet mp3's via wifi op de case, vanaf je pc of telefoon. Ze komen in ZAKBOY > muziek, dus in de tegel Muziek.
Alleen zolang deze app open is luistert de case, en alleen met de code van het scherm erbij in het adres.
"""
import http.server
import os
import random
import re
import shutil
import socket
import threading
import urllib.parse

from app import App, WIT, GRIJS

DATA = os.environ.get("ZAKBOY_DATA", "/zakboy")
MAP = os.path.join(DATA, "muziek")
POORT = 8080
SOORTEN = (".mp3", ".ogg", ".wav", ".flac")
MAX = 300 * 1024 * 1024
ORANJE, GROEN, ROOD = (226, 138, 24), (90, 190, 90), (230, 80, 70)

PAGINA = """<!doctype html><html lang="nl"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>ZAKBOY muziek</title>
<style>body{background:#101012;color:#f4f4f0;font:17px/1.5 sans-serif;max-width:560px;margin:0 auto;padding:20px}h1{background:#e28a18;color:#101012;padding:10px 14px}
#vak{border:3px dashed #e28a18;padding:40px 16px;text-align:center;cursor:pointer}#vak.boven{background:#2a2016}li{margin:4px 0}.ok{color:#5abe5a}.fout{color:#e65046}small{color:#9a9aa0}</style>
<h1>ZAKBOY muziek</h1><div id="vak">Sleep je mp3's hierheen<br>of klik om ze te kiezen<br><small>mp3, ogg, wav of flac</small></div>
<input id="kies" type="file" multiple accept=".mp3,.ogg,.wav,.flac,audio/*" hidden><ul id="lijst"></ul>
<p><small>Klaar? Druk op de case op B en open de tegel Muziek.</small></p>
<script>
const vak=document.getElementById('vak'),kies=document.getElementById('kies'),lijst=document.getElementById('lijst');let rij=Promise.resolve();
vak.onclick=()=>kies.click();kies.onchange=()=>stuur(kies.files);
vak.ondragover=e=>{e.preventDefault();vak.classList.add('boven')};vak.ondragleave=()=>vak.classList.remove('boven');
vak.ondrop=e=>{e.preventDefault();vak.classList.remove('boven');stuur(e.dataTransfer.files)};
function stuur(fs){for(const f of fs){const li=document.createElement('li');lijst.appendChild(li);
 if(!/\\.(mp3|ogg|wav|flac)$/i.test(f.name)){li.textContent=f.name+': alleen mp3, ogg, wav of flac';li.className='fout';continue}
 li.textContent=f.name+' ...';
 rij=rij.then(()=>fetch(location.pathname.replace(/\\/$/,'')+'/stuur?naam='+encodeURIComponent(f.name),{method:'POST',body:f})
 .then(r=>r.text().then(t=>{li.textContent=f.name+': '+t;li.className=r.ok?'ok':'fout'}))
 .catch(()=>{li.textContent=f.name+': lukt niet, is de app nog open?';li.className='fout'}))}}
</script></html>"""


def mijn_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.0.2.1", 9))      # stuurt niets, kiest alleen de wifi-kant
        return s.getsockname()[0]
    except OSError:
        return ""
    finally:
        s.close()


def nette_naam(n):
    n = os.path.basename(n.replace("\\", "/"))
    stam, eind = os.path.splitext(n)
    stam = re.sub(r"[^\w\- ()'&,.]", "_", stam).strip(" .")[:80] or "nummer"
    return stam + eind.lower()


class Sturen:
    def __init__(self):
        self.a = App(10)
        self.code = f"{random.randint(0, 9999):04d}"
        self.ip, self.binnen, self.bezig, self.melding = "", [], "", ""
        os.makedirs(MAP, exist_ok=True)
        self.server = None
        try:
            http.server.ThreadingHTTPServer.allow_reuse_address = os.name != "nt"   # Windows laat anders twee servers op een poort toe
            self.server = http.server.ThreadingHTTPServer(("0.0.0.0", POORT), self.maak_handler())
            threading.Thread(target=self.server.serve_forever, daemon=True).start()
        except OSError as fout:
            self.melding = f"Kan niet luisteren: {fout}"
        print("muziek-sturen: code", self.code, flush=True)

    def maak_handler(self):
        app = self

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def antwoord(self, code, tekst, soort="text/plain"):
                if self.command == "POST" and code != 200:
                    lang = int(self.headers.get("Content-Length") or 0)
                    if 0 < lang <= 1 << 20:
                        self.rfile.read(lang)      # klein: netjes lezen, dan ziet de pagina het antwoord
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
                if not naam.lower().endswith(SOORTEN):
                    return self.antwoord(415, "alleen mp3, ogg, wav of flac")
                if not 0 < lang <= MAX:
                    return self.antwoord(413, "te groot (max 300 MB)")
                if shutil.disk_usage(MAP).free < lang + 50 * 1024 * 1024:
                    return self.antwoord(507, "de kaart is vol")
                doel = os.path.join(MAP, naam)
                stam, eind = os.path.splitext(doel)
                n = 2
                while os.path.exists(doel):
                    doel, n = f"{stam} ({n}){eind}", n + 1
                tijdelijk = os.path.join(MAP, ".binnenkomend-" + app.code)
                app.bezig = os.path.basename(doel)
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
                    app.bezig = ""
                    return self.antwoord(500, f"mislukt: {fout}")
                app.bezig = ""
                app.binnen.append(os.path.splitext(os.path.basename(doel))[0])
                self.antwoord(200, "staat erop")
        return H

    def loop(self):
        tel = 0
        while self.a.open:
            for k in self.a.knoppen():
                if k == "b":
                    self.a.stop()
            if tel % 20 == 0:
                self.ip = mijn_ip()
            tel += 1
            self.teken()
        if self.server:
            self.server.shutdown()

    def teken(self):
        a, d = self.a, self.a.doek
        a.balk("Muziek sturen", ORANJE, "B = klaar. Nummers staan daarna in Muziek.")
        if self.melding:
            d.tekst(self.melding, 10, 40, 11, ROOD)
        elif not self.ip:
            d.tekst("Geen wifi.", 10, 40, 14, ROOD)
            d.tekst("Zet eerst wifi aan in Instellingen.", 10, 62, 11, GRIJS)
        else:
            d.tekst("Typ op je pc of telefoon (zelfde wifi):", 10, 34, 10, GRIJS)
            d.tekst(f"{self.ip}:{POORT}/{self.code}", 10, 50, 15, WIT, True)
            d.tekst("Sleep je mp3's in de pagina.", 10, 76, 10, GRIJS)
        y = 100
        if self.bezig:
            d.tekst("Komt binnen: " + self.bezig[:34], 10, y, 10, ORANJE)
            y += 18
        if self.binnen:
            d.tekst(f"Erop gezet: {len(self.binnen)}", 10, y, 11, GROEN, True)
            for n in self.binnen[-5:][::-1]:
                y += 16
                d.tekst(n[:40], 18, y, 10, WIT)
        a.toon()


if __name__ == "__main__":
    Sturen().loop()
