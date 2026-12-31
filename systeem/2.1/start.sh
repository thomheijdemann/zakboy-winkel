#!/bin/sh
# Draait binnen cage. Stopt de schil door een fout, dan begint hij opnieuw.
# Start een versie drie keer achter elkaar niet, of blijft hij hangen, dan proberen we de andere (/opt/zakboy = nieuwste, /opt/zakboy-vorige = die ervoor), en zo om en om.
# Instellingen > Systeem > Vorige versie zet het nummer van de vorige versie in $keuze: dan starten we die, tot je bij kies.py "naar de nieuwe" kiest.
# Is er intussen bijgewerkt, dan klopt dat nummer niet meer en telt de keuze niet: dan gewoon de nieuwste.
nieuw=/opt/zakboy
oud=/opt/zakboy-vorige
keuze="${HOME:-/home/zakboy}/.config/zakboy/versie-vorige"
fout=0
klaar=${XDG_RUNTIME_DIR:-/tmp}/zakboy-klaar      # de schil maakt dit bestandje als zijn eerste beeld er staat
geduld=${ZAKBOY_GEDULD:-60}                      # zo lang mag dat duren (seconden)

wil_oud() {
  [ -s "$keuze" ] && [ -f "$oud/zakboy.py" ] && [ "$(cat "$keuze")" = "$(cat "$oud/VERSIE" 2>/dev/null || echo onbekend)" ]
}

if wil_oud; then
  # de vorige versie weet niets van deze keuze: daarom vragen we het hier, elke keer dat hij aangaat
  if [ -f "$nieuw/kies.py" ]; then
    timeout -k 2 30 python3 -u "$nieuw/kies.py" "$(cat "$keuze")"
    [ $? -eq 10 ] && rm -f "$keuze"
  fi
else
  rm -f "$keuze"
fi

# de intro speelt een keer per keer aanzetten, terwijl de schil ernaast al laadt (zie intro.py); de vorige versie kent hem niet
W=${XDG_RUNTIME_DIR:-/tmp}/zakboy-intro
if [ ! -e "$W.gehad" ] && [ -f $nieuw/intro.py ] && ! wil_oud; then
  : > "$W.gehad"
  rm -f "$W"
  python3 -u $nieuw/intro.py "$W" &
  echo $! > "$W.nummer"
  export ZAKBOY_INTRO="$W"
fi

while :; do
  begin=$(date +%s)
  if [ $fout -ge 3 ] && wil_oud; then
    echo "de vorige versie start niet: terug naar de nieuwe"
    rm -f "$keuze"
    fout=0
  fi
  if wil_oud; then
    map=$oud
  elif [ $(( fout / 3 % 2 )) -eq 1 ] && [ -f $oud/zakboy.py ]; then
    echo "de nieuwe versie start niet: de vorige versie wordt gebruikt"
    map=$oud
  else
    map=$nieuw
  fi
  rm -f "$klaar"
  hing=0
  cd $map
  ZAKBOY_KLAAR="$klaar" python3 -u $map/zakboy.py &
  p=$!
  if grep -q ZAKBOY_KLAAR $map/zakboy.py; then      # versie 1.5 en ouder kennen het bestandje niet: daar kunnen we alleen op wachten
    while [ ! -e "$klaar" ] && kill -0 $p 2>/dev/null; do
      if [ $(( $(date +%s) - begin )) -ge $geduld ]; then
        echo "de schil hangt: na $geduld seconden nog geen beeld"
        hing=1
        kill -9 $p
        break
      fi
      sleep 0.5
    done
  fi
  wait $p
  code=$?
  echo "schil gestopt met code $code"
  # gaat de case uit, dan niet opnieuw beginnen: het systeem wachtte anders 90 seconden op ons
  [ "$(systemctl is-active zakboy 2>/dev/null)" = deactivating ] && exit 0
  # een fout telt mee als hij korter dan 2 minuten goed draaide; hangen telt voor drie: niet nog twee keer een minuut wachten
  if [ $hing -eq 1 ]; then
    fout=$(( (fout / 3 + 1) * 3 ))
  elif [ $code -ne 0 ] && [ $(( $(date +%s) - begin )) -lt 120 ]; then
    fout=$((fout + 1))
  else
    fout=0
  fi
  sleep 1
done
