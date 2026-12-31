#!/bin/bash
# Schrijft wat er bij deze start gebeurde naar ZAKBOY\logboek.txt. Geen wachtwoorden, geen wifi-namen.
# Sneller opstarten (2.0): het menu hoeft niet op de wifi te wachten. Dit bestand is gelijk aan dat van het systeem, zonder network.target.
S=/etc/systemd/system/systemd-user-sessions.service
# Staat er een oudere van ons, dan komt de nieuwe ervoor in de plaats. Weghalen: zie CLAUDE.md bij Opstarten.
B=/opt/zakboy/user-sessions.txt
if [ -f $B ] && ! cmp -s $B "$S"; then
  install -m 644 $B "$S.nieuw" && sync && mv "$S.nieuw" "$S"
fi
# en de rest van sneller opstarten (2.1): zie snel.sh en voorlees.py
sh /opt/zakboy/snel.sh; nice -n 19 python3 -I /opt/zakboy/voorlees.py onthoud
L=/zakboy/logboek.txt
mountpoint -q /zakboy || L=/boot/firmware/logboek.txt
{
  echo "ZAKBOY OS logboek"; cat /etc/zakboy-versie; tr -d '\0' < /proc/device-tree/model; echo; uname -r; uptime
  echo "--- start"; systemd-analyze; systemd-analyze blame --no-pager | head -12
  echo "--- tijden (seconden na de start van de kernel)"; journalctl -b --no-pager -o short-monotonic | grep -E "start: |menu klaar|intro:|Reached target (sysinit|basic|network)|Started (zakboy|user@1000|systemd-logind|NetworkManager)|Mounted (zakboy|boot)|Seat opened|EGL 1|Modesetting|draaien|Initialized vc4|Reloading fin" | cut -c1-120 | head -40
  systemd-analyze critical-chain zakboy.service --no-pager | tail -n +3; head -c 40 /var/lib/zakboy/leeslijst | head -1; wc -l < /var/lib/zakboy/leeslijst
  echo "--- mislukt"; systemctl --failed --no-legend --plain
  echo "--- scherm"; for c in /sys/class/drm/card*-*; do echo "$c $(cat "$c/status") $(head -1 "$c/modes")"; done
  dmesg | grep -iE "vc4|dpi|drm|panel|fb0" | tail -30
  echo "--- geluid"; aplay -l 2>&1
  echo "--- knoppen"; grep -E "^N:|^H:" /proc/bus/input/devices
  echo "--- usb"; for u in /sys/bus/usb/devices/*; do [ -f "$u/idVendor" ] && echo "$(cat "$u/idVendor"):$(cat "$u/idProduct") $(cat "$u/product" 2>/dev/null)"; done; dmesg | grep -iE "usb|dwc|xpad|voltage" | tail -25
  echo "--- pinnen"; pinctrl get 0-27 2>&1
  echo "--- geheugen"; free -m; cat /proc/swaps; df -h / /zakboy
  echo "--- warmte"; vcgencmd measure_temp 2>&1; vcgencmd get_throttled 2>&1; vcgencmd get_mem gpu 2>&1
  echo "--- schil"; journalctl -b -u zakboy-groei --no-pager -o cat | tail -30; journalctl -b _UID=1000 --no-pager -o cat | tail -60
  echo "--- laatste programma"; tail -30 /home/zakboy/.config/zakboy/app.log 2>/dev/null
  echo "--- snelheid"; cat /sys/devices/system/cpu/cpufreq/policy0/scaling_{governor,cur_freq,max_freq}; tail -40 /zakboy/meting.txt
  echo "--- fouten"; journalctl -b -p err --no-pager -o short-monotonic | grep -viE "ssid|psk" | tail -30
} > "$L" 2>&1
sync
