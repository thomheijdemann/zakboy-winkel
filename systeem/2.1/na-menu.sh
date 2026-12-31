#!/bin/sh
# Hoort bij NetworkManager (snel.sh): eerst het menu, dan de wifi. De wifi-dienst laat bij zijn start het hele systeem herladen en dat hield het menu secondenlang op.
# Komt het menu niet, dan begint de wifi gewoon 35 seconden na het aanzetten.
while [ ! -e /run/user/1000/zakboy-klaar ]; do
  read -r t _ < /proc/uptime
  [ "${t%.*}" -ge 35 ] && break
  sleep 0.3
done
exit 0
