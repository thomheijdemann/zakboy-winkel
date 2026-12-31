"""PS1 en Mega Drive in de gewone lijst Spellen: dezelfde instellingen als de apps uit de winkel (bouw/zwaar/ps1 en md, test/store.py vergelijkt ze).
Wat je in zo'n app bij Keuzes zet (L2 en R2, scherper 3D, zes knoppen) geldt hier ook."""
import json
import os

OPTIES = {
    "ps1": {"pcsx_rearmed_bios": "HLE", "pcsx_rearmed_drc": "enabled", "pcsx_rearmed_frameskip_type": "auto", "pcsx_rearmed_dithering": "disabled",
            "pcsx_rearmed_spu_interpolation": "off", "pcsx_rearmed_spu_reverb": "enabled", "pcsx_rearmed_gpu_thread_rendering": "auto",
            "pcsx_rearmed_neon_enhancement_no_main": "disabled", "pcsx_rearmed_memcard1": "libretro"},
    "md": {"picodrive_drc": "enabled", "picodrive_renderer": "accurate", "picodrive_sound_rate": "44100", "picodrive_frameskip": "disabled",
           "picodrive_input1": "3 button pad"},
}
KEUZES = {      # naam: (kern-opties uit, kern-opties aan, retroarch uit, retroarch aan)
    "ps1": {
        "l2": ({}, {}, {"input_player1_l_btn": 4, "input_player1_r_btn": 5, "input_player1_l2_btn": "nul", "input_player1_r2_btn": "nul"},
               {"input_player1_l_btn": "nul", "input_player1_r_btn": "nul", "input_player1_l2_btn": 4, "input_player1_r2_btn": 5}),
        "scherp": ({"pcsx_rearmed_neon_enhancement_enable": "disabled"}, {"pcsx_rearmed_neon_enhancement_enable": "enabled"}, {}, {}),
    },
    "md": {"zes": ({"picodrive_input1": "3 button pad"}, {"picodrive_input1": "6 button pad"}, {}, {})},
}


def extra(s, thuis, data, core, schrijf):
    """De regels voor RetroArch bij systeem s; schrijft ook de opties van de kern."""
    try:
        with open(os.path.join(thuis, s + "-app.json"), encoding="utf-8") as f:
            stand = json.load(f)
        assert isinstance(stand, dict)
    except (OSError, ValueError, AssertionError):
        stand = {}
    opties, ra = dict(OPTIES[s]), {}
    for k, (uit, aan, ra_uit, ra_aan) in KEUZES[s].items():
        zet = stand.get(k) is True
        opties.update(aan if zet else uit)
        ra.update(ra_aan if zet else ra_uit)
    pad = os.path.join(thuis, s + "-opties.cfg")
    schrijf(pad, "".join(f'{a} = "{b}"\n' for a, b in opties.items()))
    ra = {"core_options_path": pad, "global_core_options": "true", "system_directory": os.path.join(data, "spellen", s),
          "libretro_directory": os.path.dirname(core), **ra}
    return "".join(f'{a} = "{b}"\n' for a, b in ra.items())
