# ZAKBOY winkel
De bestanden van de app store van ZAKBOY OS, een eigen systeem voor een zak-spelcomputer (Raspberry Pi Zero 2 W).
- `winkel.json`: de lijst, met van elk bestand de vingerafdruk (sha256). `systeem.json`: het systeem zelf, voor bijwerken via internet.
- `apps/`: eigen apps (MIT) en vrije programma's van anderen, elk met hun eigen licentie: Mijn pc (moonlight-embedded, GPL-3.0), Doom (PrBoom, GPL-2.0), LibreQuake (QuakeSpasm GPL-2.0 en de vrije LibreQuake-bestanden), OpenArena (GPL-2.0), Neverball (GPL-2.0), PlayStation (PCSX-ReARMed) en Mega Drive (PicoDrive).
- Bij die programma's zitten de licentie, waar de broncode staat (`BRON.txt`), wat wij veranderd hebben (`bron-aanpassing.txt` of de map `bron`) en hoe ze gebouwd zijn (`bron-bouwen.txt`).
- Er zitten geen spellen van PlayStation of Mega Drive bij en geen BIOS. Losse Game Boy- en NES-spellen komen rechtstreeks van hun makers.
