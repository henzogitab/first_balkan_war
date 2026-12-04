#!/bin/sh
set -e
cd /home/claude
python3 map_geo.py
python3 adjacency.py
python3 generate_xml.py
python3 map_render.py
python3 units.py
python3 finalize.py
python3 preview_full.py
python3 minimap.py
python3 notes.py
python3 repo_files.py
