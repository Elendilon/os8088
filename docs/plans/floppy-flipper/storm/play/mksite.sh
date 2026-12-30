#!/bin/bash
# mksite.sh DIR: the page and what it loads
cd "$(dirname "$0")" || exit 1; mkdir -p "$1"; cp ../../retro/play/engine.js sengine.js stables.js "$1"/; cp page.src.html "$1"/index.html
for t in round road wind above; do { printf 'TABLES.%s=' $t; cat tables/$t.json; printf ';\n'; } > "$1"/$t.js; done
