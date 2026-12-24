#!/usr/bin/env bash
# Rendert alle Bilder der Demo neu. Braucht Python 3.13; auf 4 CPU-Kernen dauert es rund eine Stunde.
# Vorher einmalig: python3 -m venv .venv && .venv/bin/pip install bpy numpy pillow
set -e
cd "$(dirname "$0")"; P=.venv/bin/python; mkdir -p out turn/mask
$P build_car.py                                     # baut car.blend
for m in "wide 2400" "tall 1200" "rear 2000" "wheel 960" "lamp 960" "tail 960"; do $P gallery.py $m 80; done
for c in rosso grigio bianco; do $P studio.py turn $c 1200 28 0 360 10; done
$P mask.py                                          # Auto-Masken für den Drehteller
$P studio.py list 960 80
rm -f ../assets/turn/*.webp; $P post.py ../assets   # Nachbearbeitung und WebP
