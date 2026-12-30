#!/usr/bin/env python3
"""De browser van ZAKBOY OS: WebKit met een eigen bediening voor de knoppen van de case.

Een nagemaakte muis en een nagemaakt toetsenbord (uinput) doen het werk, dus elke site denkt dat je een gewone pc hebt.
"""
import json
import os
import shutil
import sys
import threading
import time
import urllib.parse

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("WebKit2", "4.1")
from gi.repository import Gdk, GLib, Gtk, WebKit2
import cairo
import evdev
from evdev import UInput, ecodes as e
from knoppen import Knoppen
from bord import Bord
from themas import gekozen
import youtube

HIER = os.path.dirname(os.path.abspath(__file__))
OPSLAG = os.path.expanduser("~/.local/share/zakboy-browser")
CACHE = os.path.expanduser("~/.cache/zakboy-browser")
BEGIN = "file://" + os.path.join(HIER, "begin.html")
# dezelfde kleuren en letters als het menu (Instellingen > Beeld > Kleuren)
MENU, FEL = (tuple(c / 255 for c in k) for k in gekozen())
DONKER, WIT, ZWART = tuple(c * .66 for c in MENU), (.98, .98, .98), (.055, .055, .063)
HULP = [("A", "Typ"), ("B", "Wis"), ("Start", "Klaar"), ("Select", "Weg")]
ONDER = {"hoofd": "X ", "tekens": "L ", "letters": "L ", "spatie": "Y "}


def zet_letters():
    """Lexend is niet op het systeem geinstalleerd. Een kopie in de eigen lettermap, dan kennen cairo en WebKit hem allebei."""
    doel = os.path.expanduser("~/.local/share/fonts")
    for n in ("Lexend-Regular.ttf", "Lexend-Bold.ttf"):
        van, naar = os.path.join(HIER, n), os.path.join(doel, n)
        try:
            if not os.path.exists(naar) or os.path.getsize(naar) != os.path.getsize(van):
                os.makedirs(doel, exist_ok=True)
                shutil.copyfile(van, naar + ".nieuw")
                os.replace(naar + ".nieuw", naar)
        except OSError as fout:              # dan maar het gewone lettertype
            print("letters:", fout, flush=True)

SHIFT = dict(zip('!@#$%^&*()_+{}|:"<>?~', "1234567890-=[]\\;',./`"))
CODES = {"-": e.KEY_MINUS, "=": e.KEY_EQUAL, "[": e.KEY_LEFTBRACE, "]": e.KEY_RIGHTBRACE, "\\": e.KEY_BACKSLASH,
         ";": e.KEY_SEMICOLON, "'": e.KEY_APOSTROPHE, "`": e.KEY_GRAVE, ",": e.KEY_COMMA, ".": e.KEY_DOT,
         "/": e.KEY_SLASH, " ": e.KEY_SPACE}
CODES.update({c: getattr(e, "KEY_" + c.upper()) for c in "abcdefghijklmnopqrstuvwxyz0123456789"})

# Vertelt ons wanneer je in een invulveld klikt, dan komt het toetsenbord vanzelf.
VELD_JS = """
addEventListener('focusin', ev => {
  const t = ev.target, soort = (t.type || 'text').toLowerCase();
  const typ = t.isContentEditable || t.tagName === 'TEXTAREA' ||
    (t.tagName === 'INPUT' && !['button','submit','checkbox','radio','range','color','file','reset','image'].includes(soort));
  if (typ) window.webkit.messageHandlers.veld.postMessage('in');
}, true);
"""


# Een Zero 2 W kan VP9 en AV1 niet bijhouden. Zeg dat eerlijk, dan stuurt YouTube het lichtere H.264.
LICHT_JS = """
(() => {
  const zwaar = t => /vp0?9|vp8|av01|hev1|hvc1|webm/i.test(String(t)) && !/audio/i.test(String(t));
  if (window.MediaSource) { const o = MediaSource.isTypeSupported.bind(MediaSource); MediaSource.isTypeSupported = t => !zwaar(t) && o(t); }
  const c = HTMLMediaElement.prototype.canPlayType;
  HTMLMediaElement.prototype.canPlayType = function (t) { return zwaar(t) ? '' : c.call(this, t); };
  const m = navigator.mediaCapabilities;
  if (m && m.decodingInfo) { const d = m.decodingInfo.bind(m);
    m.decodingInfo = q => q.video && zwaar(q.video.contentType) ? Promise.resolve({supported: false, smooth: false, powerEfficient: false}) : d(q); }
})();
"""


# Sommige sites (WhatsApp Web) werken alleen met een gewone computer-browser. WebKit is dezelfde motor als Safari.
MOBIEL = "Mozilla/5.0 (Linux; Android 14; Mobile) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile Safari/605.1.15"
PC = "Mozilla/5.0 (X11; Linux aarch64) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15"


def adres(t):
    """Wat je typt is een adres of een zoekopdracht."""
    t = t.strip()
    if t.startswith(("http://", "https://", "file:///opt/zakboy/")):
        return t
    if " " not in t and "." in t.strip("."):
        return "https://" + t
    return "https://lite.duckduckgo.com/lite/?q=" + urllib.parse.quote_plus(t)


class Browser:
    MENU = ["Verder", "Startpagina", "Vooruit", "Opnieuw laden", "Letters groter", "Letters kleiner", "Scripts", "Terug naar het menu"]

    def __init__(self):
        os.makedirs(OPSLAG, exist_ok=True)
        self.knoppen, self.bord = Knoppen(), Bord()
        self.stand, self.typt, self.menu_n, self.melding = "muis", None, 0, ""
        self.snel, self.rest, self.laatst = 0.0, [0.0, 0.0], time.monotonic()
        muis = {e.EV_KEY: [e.BTN_LEFT, e.BTN_RIGHT], e.EV_REL: [e.REL_X, e.REL_Y, e.REL_WHEEL, e.REL_WHEEL_HI_RES]}
        bord = {e.EV_KEY: sorted(set(CODES.values()) | {e.KEY_LEFTSHIFT, e.KEY_BACKSPACE, e.KEY_ENTER})}
        self.muis = UInput(muis, name="zakboy-muis")
        self.toets_uit = UInput(bord, name="zakboy-toetsen")

        data = WebKit2.WebsiteDataManager(base_data_directory=OPSLAG, base_cache_directory=CACHE)
        ctx = WebKit2.WebContext.new_with_website_data_manager(data)
        ctx.set_cache_model(WebKit2.CacheModel.DOCUMENT_VIEWER)      # weinig geheugen gebruiken
        ctx.connect("download-started", lambda c, d: (d.cancel(), self.zeg("Downloaden kan hier niet")))
        ctx.get_cookie_manager().set_persistent_storage(OPSLAG + "/cookies.sqlite", WebKit2.CookiePersistentStorage.SQLITE)
        ctx.get_cookie_manager().set_accept_policy(WebKit2.CookieAcceptPolicy.NO_THIRD_PARTY)

        self.inhoud = WebKit2.UserContentManager()
        self.inhoud.add_script(WebKit2.UserScript(VELD_JS, WebKit2.UserContentInjectedFrames.ALL_FRAMES,
                                                  WebKit2.UserScriptInjectionTime.START, None, None))
        self.inhoud.add_script(WebKit2.UserScript(LICHT_JS, WebKit2.UserContentInjectedFrames.ALL_FRAMES,
                                                  WebKit2.UserScriptInjectionTime.START, None, None))
        rgb = lambda k: "#%02x%02x%02x" % tuple(round(c * 255) for c in k)
        self.inhoud.add_style_sheet(WebKit2.UserStyleSheet(f":root{{--menu:{rgb(MENU)};--donker:{rgb(DONKER)};--fel:{rgb(FEL)}}}", WebKit2.UserContentInjectedFrames.TOP_FRAME,
                                                           WebKit2.UserStyleLevel.USER, ["file:///*"], None))      # alleen onze eigen beginpagina
        self.inhoud.register_script_message_handler("veld")
        self.inhoud.register_script_message_handler("speler")
        self.inhoud.connect("script-message-received::speler", self.van_speler)
        self.inhoud.connect("script-message-received::veld", lambda *a: self.open_bord())
        # --speel <id>: een filmpje. --scrol <onderwerp>: korte filmpjes onder elkaar. --app <json>: een site als app (naam, url, pc, zoom)
        soort, rest = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else ("", "")
        self.scrol = rest if soort == "--scrol" else None
        self.film = rest if soort == "--speel" else "" if self.scrol else None
        self.app = json.loads(rest) if soort == "--app" else {}
        self.begin = self.app.get("url", BEGIN)
        if self.film is None:                # de speler van YouTube laten we heel
            self.reclame_weg()

        # alleen in de YouTube-speler mag iets vanzelf beginnen: daar heb je het filmpje net zelf gekozen
        beleid = WebKit2.WebsitePolicies(autoplay=WebKit2.AutoplayPolicy.ALLOW if self.film is not None else WebKit2.AutoplayPolicy.ALLOW_WITHOUT_SOUND)
        self.web = WebKit2.WebView(web_context=ctx, user_content_manager=self.inhoud, website_policies=beleid)
        self.web.set_background_color(Gdk.RGBA(*(ZWART if self.film is not None else MENU), 1))      # geen witte flits bij het laden
        st = self.web.get_settings()
        st.set_hardware_acceleration_policy(WebKit2.HardwareAccelerationPolicy.NEVER)   # de videochip is te klein voor webpagina's
        st.set_enable_webgl(False)
        st.set_enable_page_cache(False)
        st.set_enable_smooth_scrolling(False)
        st.set_enable_webaudio(False)
        st.set_media_playback_requires_user_gesture(self.film is None)      # in de speler heb je al op A gedrukt
        st.set_javascript_can_open_windows_automatically(False)
        # mobiele sites passen beter en zijn lichter
        st.set_user_agent(PC if self.app.get("pc") else MOBIEL)
        self.web.connect("notify::estimated-load-progress", lambda *a: self.teken())
        self.web.connect("notify::uri", lambda *a: self.teken())
        self.web.connect("create", self.nieuw_venster)
        self.web.connect("load-failed", self.mislukt)
        self.web.connect("load-changed", self.geladen)
        self.web.connect("web-process-terminated", self.gestopt)
        self.web.connect("permission-request", lambda w, r: (r.deny(), True)[1])
        self.web.connect("context-menu", lambda *a: True)

        self.venster = Gtk.Window(title="ZAKBOY browser")
        self.venster.connect("destroy", Gtk.main_quit)
        self.balk = Gtk.DrawingArea()
        self.balk.connect("draw", self.teken_balk)
        self.onder = Gtk.DrawingArea()
        self.onder.connect("draw", self.teken_onder)
        self.onder.set_no_show_all(True)
        self.menu = Gtk.DrawingArea(halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER)
        self.menu.connect("draw", self.teken_menu)
        self.menu.set_no_show_all(True)
        laag = Gtk.Overlay()
        laag.add(self.web)
        laag.add_overlay(self.menu)
        doos = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        doos.pack_start(self.balk, False, False, 0)
        doos.pack_start(laag, True, True, 0)
        doos.pack_start(self.onder, False, False, 0)
        self.venster.add(doos)
        geo = Gdk.Display.get_default().get_monitor(0).get_geometry()
        self.f = max(1, min(geo.width // 320, geo.height // 240))
        self.b = geo.width
        self.balk.set_size_request(-1, 20 * self.f)
        self.onder.set_size_request(-1, 126 * self.f)
        self.menu.set_size_request(200 * self.f, (len(self.MENU) * 22 + 8) * self.f)
        # kleine letters op de 320-breedte: anders past er niets op
        self.zoom = (1.0 if self.f > 1 else 0.7) * self.app.get("zoom", 1)
        self.web.set_zoom_level(self.zoom)
        self.venster.fullscreen()
        self.venster.show_all()
        self.web.grab_focus()
        if self.film is not None:
            self.stand, self.muis_tot = "film", 0
            self.zeg("Filmpje laden", 60)
            self.pijl(False)
            if self.scrol:
                threading.Thread(target=self.haal_korte, daemon=True).start()
            else:
                self.start_speler([self.film])
        else:
            self.web.load_uri(self.begin if self.app else adres(sys.argv[1]) if len(sys.argv) > 1 else BEGIN)
        GLib.timeout_add(16, self.tik)

    # --- pagina ------------------------------------------------------------
    def reclame_weg(self):
        """Reclame en volgers niet laden: scheelt veel geheugen op 512 MB."""
        with open(os.path.join(HIER, "reclame.json"), encoding="utf-8") as f:
            namen = json.load(f)
        regels = json.dumps([{"trigger": {"url-filter": r"^https?://([^/]*\.)?" + n.replace(".", r"\."),
                                          "load-type": ["third-party"]}, "action": {"type": "block"}} for n in namen])
        self.filters = WebKit2.UserContentFilterStore.new(CACHE + "/filters")

        def klaar(winkel, uitslag):
            try:
                self.inhoud.add_filter(winkel.save_finish(uitslag))
                print("reclamefilter aan:", len(namen), flush=True)
            except GLib.Error as fout:
                print("reclamefilter:", fout.message, flush=True)
        self.filters.save("reclame", GLib.Bytes.new(regels.encode()), None, klaar)

    # --- YouTube -------------------------------------------------------------
    def van_speler(self, _, uitslag):
        t = uitslag.get_js_value().to_string()
        print("speler:", t, flush=True)
        if t == "stand 1":
            self.balk.hide()             # heel het scherm voor het filmpje
            self.pijl(False)
        elif t in ("fout 101", "fout 150", "fout 153", "fout 152"):
            self.balk.show()
            self.zeg("Deze mag alleen op YouTube zelf. B = terug", 60)
        elif t.startswith("fout"):
            self.balk.show()
            self.zeg("Het filmpje stopte. A = opnieuw, B = terug" if t == "fout 5" else "Filmpje lukt niet. B = terug", 60)
        elif t == "opnieuw":
            self.balk.show()
            self.zeg("Filmpje laden", 60)

    def start_speler(self, ids):
        """De speler meldt zich alleen als er meteen een filmpje in zit: daarom eerst de lijst, dan pas de pagina."""
        ids = ["".join(c for c in i if c.isalnum() or c in "-_") for i in ids]
        with open(os.path.join(HIER, "speler.html"), encoding="utf-8") as f:
            self.web.load_html(f.read().replace("@LIJST@", json.dumps(ids)).replace("@SCROL@", "true" if self.scrol else "false"), "https://zakboy.local/")

    def haal_korte(self):
        """Zoekt korte filmpjes bij het onderwerp; de speler zet ze onder elkaar."""
        try:
            ids = youtube.korte(self.scrol)
        except youtube.Anders:
            ids = None
        except Exception as fout:
            print("korte:", fout, flush=True)
            ids = []
        if ids:
            GLib.idle_add(self.start_speler, ids)
        else:
            GLib.idle_add(self.zeg, "YouTube wil nu geen lijst geven. B = terug" if ids is None else "Niets gevonden. Heb je wifi? B = terug", 60)

    def pijl(self, aan):
        for v in (self.venster.get_window(), self.web.get_window()):
            if v:
                v.set_cursor(None if aan else Gdk.Cursor.new_for_display(Gdk.Display.get_default(), Gdk.CursorType.BLANK_CURSOR))

    def js(self, t):
        self.web.evaluate_javascript(t, -1, None, None, None, None, None)

    def bij_film(self, k):
        """A pauze, links/rechts 10 tellen, Y muis (voor 'advertentie overslaan'), B terug."""
        if k == "b":
            Gtk.main_quit()
        elif k in ("a", "links", "rechts") or self.scrol and k in ("op", "neer"):
            self.js(f"doe('{k}')")
        elif k == "y":
            self.stand = "filmmuis"
            self.pijl(True)

    def bij_filmmuis(self, k):
        if k == "a":
            self.bij_muis("a")
        elif k == "y":
            self.stand = "film"
            self.pijl(False)
        elif k == "b":
            Gtk.main_quit()

    def nieuw_venster(self, web, actie):
        web.load_request(actie.get_request())       # alles in hetzelfde venster
        return None

    def geladen(self, web, wat):
        if wat == WebKit2.LoadEvent.STARTED:
            if self.film is None:            # bij een filmpje blijft "Filmpje laden" staan tot het speelt
                self.melding = ""
            if self.stand == "bord" and self.typt is None:
                self.sluit_bord()
        if wat == WebKit2.LoadEvent.FINISHED:
            print("geladen:", web.get_uri(), flush=True)

    def mislukt(self, web, wat, uri, fout):
        if fout.matches(WebKit2.NetworkError.quark(), WebKit2.NetworkError.CANCELLED) or fout.matches(WebKit2.PolicyError.quark(), 102):
            return False
        print("mislukt:", uri, fout.message, flush=True)
        self.zeg("Lukt niet. Heb je wifi?")
        return True

    def gestopt(self, web, reden):
        print("webproces gestopt:", reden, flush=True)
        self.balk.show()
        self.zeg("Deze site is te zwaar voor je case", 60 if self.film is not None else 6)
        if self.film is None:
            self.web.load_uri("about:blank" if self.app else BEGIN)

    def zeg(self, t, lang=6):
        self.melding = t
        self.teken()
        GLib.timeout_add_seconds(lang, lambda: (setattr(self, "melding", ""), self.teken(), False)[2])

    # --- nagemaakte muis en toetsen ------------------------------------------
    def toets(self, code, shift=False):
        u = self.toets_uit
        if shift:
            u.write(e.EV_KEY, e.KEY_LEFTSHIFT, 1)
            u.syn()
        u.write(e.EV_KEY, code, 1)
        u.syn()
        u.write(e.EV_KEY, code, 0)
        u.syn()
        if shift:
            u.write(e.EV_KEY, e.KEY_LEFTSHIFT, 0)
            u.syn()

    def typ(self, c):
        if c.isupper():
            self.toets(CODES[c.lower()], True)
        elif c in SHIFT:
            self.toets(CODES[SHIFT[c]], True)
        else:
            self.toets(CODES[c])

    def beweeg(self, dt):
        vast = self.knoppen.vast
        x = ("rechts" in vast) - ("links" in vast)
        y = ("neer" in vast) - ("op" in vast)
        if not (x or y):
            self.snel = 0
            return
        self.snel = min(1.0, self.snel + dt * 1.8)
        if "x" in vast:
            self.rest[1] += y * dt * (700 + 1500 * self.snel)
            n = int(self.rest[1])
            self.rest[1] -= n
            if n:
                self.muis.write(e.EV_REL, e.REL_WHEEL_HI_RES, -n)
                self.muis.syn()
            return
        v = self.f * (45 + 190 * self.snel) * dt
        stap = []
        for i, r in enumerate((x, y)):
            self.rest[i] += r * v
            n = int(self.rest[i])
            self.rest[i] -= n
            stap.append(n)
        if stap[0]:
            self.muis.write(e.EV_REL, e.REL_X, stap[0])
        if stap[1]:
            self.muis.write(e.EV_REL, e.REL_Y, stap[1])
        if any(stap):
            self.muis.syn()

    # --- bediening -----------------------------------------------------------
    def open_bord(self, adres_=None):
        self.typt = adres_
        self.stand, self.bord = "bord", Bord()
        self.onder.show()
        self.teken()

    def sluit_bord(self):
        self.stand, self.typt = "muis", None
        self.onder.hide()
        self.teken()

    def tik(self):
        nu = time.monotonic()
        dt, self.laatst = min(0.05, nu - self.laatst), nu
        for k in self.knoppen.lees():
            if k == "home":
                Gtk.main_quit()
                return False
            getattr(self, "bij_" + self.stand)(k)
        if self.stand in ("muis", "filmmuis"):
            self.beweeg(dt)
        return True

    def bij_muis(self, k):
        if k == "a":
            self.muis.write(e.EV_KEY, e.BTN_LEFT, 1)
            self.muis.syn()
            GLib.timeout_add(40, self.klik_los)
        elif k == "b":
            if self.web.can_go_back():
                self.web.go_back()
            elif self.app:
                self.zeg("Select + Start = terug naar ZAKBOY")
            elif self.web.get_uri() != BEGIN:
                self.web.load_uri(BEGIN)
        elif k == "y":
            self.open_bord()
        elif k == "start" and "select" not in self.knoppen.vast:
            self.open_bord("")
        elif k == "select":
            self.stand, self.menu_n = "menu", 0
            self.menu.show()
            self.teken()
        elif k in ("l", "r"):
            self.zet_zoom(0.1 if k == "r" else -0.1)

    def klik_los(self):
        self.muis.write(e.EV_KEY, e.BTN_LEFT, 0)
        self.muis.syn()
        return False

    def zet_zoom(self, erbij):
        self.zoom = max(0.4, min(3, self.zoom + erbij))
        self.web.set_zoom_level(self.zoom)

    def bij_bord(self, k):
        if k in ("op", "neer", "links", "rechts"):
            self.bord.beweeg(k)
        elif k == "x":
            self.bord.hoofd()
        elif k == "l":
            self.bord.tekens()
        elif k in ("a", "y"):
            c = " " if k == "y" else self.bord.druk()
            if c in ("wis", "klaar"):
                return self.bij_bord("b" if c == "wis" else "start")
            if not c:
                pass
            elif self.typt is None:
                self.typ(c)
            else:
                self.typt += c
        elif k == "b":
            if self.typt is None:
                self.toets(e.KEY_BACKSPACE)
            else:
                self.typt = self.typt[:-1]
        elif k == "select":
            self.sluit_bord()
        elif k == "start" and "select" not in self.knoppen.vast:
            t = self.typt
            self.sluit_bord()
            if t is None:
                self.toets(e.KEY_ENTER)
            elif t.strip():
                self.web.load_uri(adres(t))
        self.teken()

    def bij_menu(self, k):
        if k in ("op", "neer"):
            self.menu_n = (self.menu_n + (1 if k == "neer" else -1)) % len(self.MENU)
        elif k in ("b", "select"):
            self.menu_weg()
        elif k == "a":
            wat = self.MENU[self.menu_n]
            st = self.web.get_settings()
            if wat.startswith("Letters"):
                self.zet_zoom(0.1 if "groter" in wat else -0.1)
                return
            if wat == "Scripts":
                st.set_enable_javascript(not st.get_enable_javascript())
                self.web.reload()
            self.menu_weg()
            if wat == "Startpagina":
                self.web.load_uri(self.begin)
            elif wat == "Vooruit":
                self.web.go_forward()
            elif wat == "Opnieuw laden":
                self.web.reload()
            elif wat == "Terug naar het menu":
                Gtk.main_quit()
        self.teken()

    def menu_weg(self):
        self.stand = "muis"
        self.menu.hide()

    # --- tekenen -------------------------------------------------------------
    def teken(self):
        self.balk.queue_draw()
        self.onder.queue_draw()
        self.menu.queue_draw()

    def letters(self, c, t, x, y, maat, kleur, midden=False, breed=0, vet=True):
        """y = de onderkant van de letters. breed = te lange tekst krijgt een …"""
        c.select_font_face("Lexend", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if vet else cairo.FONT_WEIGHT_NORMAL)
        c.set_font_size(maat)
        if breed and c.text_extents(t).x_advance > breed:
            while t and c.text_extents(t + "…").x_advance > breed:
                t = t[:-1]
            t = t.rstrip() + "…"
        c.set_source_rgb(*kleur)
        b = c.text_extents(t).x_advance
        c.move_to(x - (b / 2 if midden else 0), y)
        c.show_text(t)
        return b

    def vlak(self, c, x, y, b, h, kleur):
        c.set_source_rgb(*kleur)
        c.rectangle(x, y, b, h)
        c.fill()

    def knopje(self, c, t, x, y, op, onder):
        """Een knop van de case: een vierkantje met zijn letter, zoals in de hulpregel van het menu. Geeft de breedte."""
        f = self.f
        c.select_font_face("Lexend", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(9 * f)
        b = max(12 * f, c.text_extents(t).x_advance + 6 * f)
        self.vlak(c, round(x), round(y), round(b), 12 * f, op)
        self.letters(c, t, x + b / 2, y + 9.2 * f, 9 * f, onder, True)
        return b

    def hulpregel(self, c, wat, y):
        f, x = self.f, 12 * self.f
        for knop, woord in wat:
            x += self.knopje(c, knop, x, y, WIT, DONKER) + 4 * f
            x += self.letters(c, woord, x, y + 9.2 * f, 9 * f, WIT, vet=False) + 10 * f

    def teken_balk(self, _, c):
        f, hoog = self.f, 20 * self.f
        self.vlak(c, 0, 0, self.b, hoog, MENU)
        u = self.web.get_uri() or ""
        if self.typt is not None:
            self.vlak(c, 0, 0, self.b, hoog, WIT)
            c.select_font_face("Lexend", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
            c.set_font_size(12 * f)
            t = self.typt.replace(" ", "\u00a0")
            while t and c.text_extents(t).x_advance > self.b - 24 * f:
                t = t[1:]
            b = self.letters(c, t or "", 8 * f, 14.4 * f, 12 * f, MENU, vet=False) if t else 0
            if not t:
                self.letters(c, "Typ een adres of een zoekwoord", 14 * f, 14.2 * f, 10 * f, (.4, .4, .44), vet=False)
            self.vlak(c, 9 * f + b, 4 * f, 1.5 * f, 12 * f, MENU)
        else:
            # een site zonder slotje eerlijk laten zien
            los = u.startswith("http://")
            t = self.melding or ("Niet beveiligd: " if los else "") + ("YouTube" if self.film is not None else self.app["naam"] if self.app and u.startswith(self.app["url"]) else "Browser" if u == BEGIN or not u else u.split("://")[-1].removeprefix("www."))
            self.letters(c, t, 12 * f, 13.6 * f, 10 * f, WIT, breed=self.b - 24 * f)
        if self.web.is_loading():            # laden: een dunne felle streep onder de balk
            self.vlak(c, 0, hoog - 2 * f, self.b * max(self.web.get_estimated_load_progress(), .05), 2 * f, FEL)

    def teken_onder(self, _, c):
        f, rijen = self.f, self.bord.rijen
        self.vlak(c, 0, 0, self.b, 126 * f, MENU)
        links, cel, hoog = 6 * f, (self.b - 11 * f) / 10, 104 * f / len(rijen)
        for r, rij in enumerate(rijen):
            for toets in rij:
                soort, t, plek, breed = toets
                aan = r == self.bord.r and toets == self.bord.toets
                x, y = round(links + plek * cel), round(3 * f + r * hoog)
                b, h = round(breed * cel - f), round(hoog - f)
                vlak = FEL if aan else DONKER
                kl = ZWART if aan else WIT
                self.vlak(c, x, y, b, h, vlak)
                midden = y + h / 2
                if soort == "teken":
                    self.letters(c, t, x + b / 2, midden + 4.6 * f, 13 * f, kl, True)
                elif soort == "wis":         # een pijl naar links
                    m, g = x + b / 2, 5 * f
                    c.set_source_rgb(*kl)
                    c.move_to(m - g, midden)
                    for px, py in ((0, -g), (0, -g * .35), (g, -g * .35), (g, g * .35), (0, g * .35), (0, g)):
                        c.line_to(m + px, midden + py)
                    c.fill()
                else:
                    if soort == "hoofd" and self.bord.blad == "groot":
                        t = "abc"
                    knop = ONDER.get(soort, "").strip()
                    c.select_font_face("Lexend", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
                    c.set_font_size(10 * f)
                    tb = c.text_extents(t).x_advance + (15 * f if knop else 0)
                    px = x + (b - tb) / 2
                    if knop:
                        px += self.knopje(c, knop, px, midden - 6 * f, kl, vlak) + 3 * f
                    self.letters(c, t, px, midden + 3.6 * f, 10 * f, kl)
        self.vlak(c, 0, 108 * f, self.b, 18 * f, DONKER)
        self.hulpregel(c, HULP, 111 * f)

    def teken_menu(self, _, c):
        f, b = self.f, 200 * self.f
        self.vlak(c, 0, 0, b, 400 * f, WIT)
        self.vlak(c, f, f, b - 2 * f, (len(self.MENU) * 22 + 6) * f, MENU)
        for i, t in enumerate(self.MENU):
            aan = i == self.menu_n
            if aan:
                self.vlak(c, 4 * f, (4 + i * 22) * f, b - 8 * f, 22 * f, FEL)
            if t == "Scripts":
                t = "Scripts: " + ("aan" if self.web.get_settings().get_enable_javascript() else "uit (sneller)")
            self.letters(c, t, 12 * f, (19.4 + i * 22) * f, 12 * f, ZWART if aan else WIT, vet=aan)


if __name__ == "__main__":
    GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, 15, Gtk.main_quit)
    zet_letters()
    Browser()
    Gtk.main()
