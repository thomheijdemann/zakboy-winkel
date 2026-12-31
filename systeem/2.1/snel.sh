#!/bin/sh
# Sneller opstarten: zet onze instellingen voor systemd neer (als root, vanuit logboek.sh; in de bouw vanuit in-root2.sh). Werkt vanaf de start daarna.
# snel.sh weg = alles weer zoals het systeem het zelf had. Elk stuk mag ontbreken of misgaan: dan start de case gewoon zoals vroeger.
E=${ZAKBOY_ETC:-/etc}/systemd
L=${ZAKBOY_LINGER:-/var/lib/systemd/linger}
# zet <bestand>: neerzetten wat er binnenkomt, alleen als het anders is, en nooit half
zet() {
  mkdir -p "$(dirname "$1")"; cat > "$1.nieuw" && if cmp -s "$1.nieuw" "$1"; then rm -f "$1.nieuw"; else sync "$1.nieuw"; mv "$1.nieuw" "$1"; fi
}
WEG="gpg-agent.socket gpg-agent-browser.socket gpg-agent-extra.socket gpg-agent-ssh.socket keyboxd.socket dirmngr.socket ssh-agent.socket ssh-agent.service mpris-proxy.service"
if [ "$1" = weg ]; then
  rm -f "$E/system/zakboy-vroeg.service" "$E/system/sysinit.target.wants/zakboy-vroeg.service" "$E/system/NetworkManager.service.d/zakboy.conf" "$L/zakboy"
  for u in $WEG; do [ "$(readlink "$E/user/$u")" = /dev/null ] && rm -f "$E/user/$u"; done
  exit 0
fi
zet "$E/system/zakboy-vroeg.service" <<X
[Unit]
Description=ZAKBOY: scherm, geluid en menu vast klaarzetten
DefaultDependencies=no
Conflicts=shutdown.target
Before=shutdown.target
[Service]
ExecStart=-/bin/sh /opt/zakboy/vroeg.sh
X
mkdir -p "$E/system/sysinit.target.wants"; ln -sfn ../zakboy-vroeg.service "$E/system/sysinit.target.wants/zakboy-vroeg.service"
zet "$E/system/NetworkManager.service.d/zakboy.conf" <<X
[Service]
ExecStartPre=-/bin/sh /opt/zakboy/na-menu.sh
X
# de map van de gebruiker (user@1000) vast klaarzetten terwijl de rest start, in plaats van pas als het menu erom vraagt
mkdir -p "$L"; [ -e "$L/zakboy" ] || : > "$L/zakboy"
# diensten voor sleutels en bluetooth die de case nooit gebruikt, maar waar het menu wel op wachtte
mkdir -p "$E/user"
for u in $WEG; do [ -e "$E/user/$u" ] || ln -sfn /dev/null "$E/user/$u"; done
exit 0
