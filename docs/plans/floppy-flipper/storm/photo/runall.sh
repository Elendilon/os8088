#!/bin/bash
# STORM_WORK=dir PY=python-with-bpy runall.sh round road wind above : everything of a table but the storm and the field, some six minutes each on four cores
cd "$(dirname "$0")" || exit 1; : "${STORM_WORK:?}" "${PY:=python3}"
for t in "$@"; do export TABLE=$t; $PY mkprints.py; SCALE=2 SAMPLES=24 $PY proof.py; $PY flip.py; $PY states.py; $PY photo.py; done
