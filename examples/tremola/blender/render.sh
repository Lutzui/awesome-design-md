#!/usr/bin/env bash
# Rendert alle Bilder der Demo neu. Braucht Python 3.13; auf 4 CPU-Kernen dauert es rund zwei Stunden.
# Vorher einmalig: python3 -m venv .venv && .venv/bin/pip install bpy numpy pillow
set -e
cd "$(dirname "$0")"; P=.venv/bin/python; mkdir -p out turn/mask
$P build_car.py                                      # baut car.blend
$P gallery.py wide 2560 72; $P gallery.py wide 2560 72 nacht
$P gallery.py tall 1200 64; $P gallery.py tall 1200 64 nacht
$P gallery.py rear 2400 64
for m in lamp wheel tail; do $P gallery.py $m 1120 64; done
$P studio.py list 1080 80
$P mask.py
for c in rosso grigio bianco; do $P studio.py turn $c 1280 24 0 360 5; done
$P post.py ../assets                                # Nachbearbeitung und WebP
