#!/bin/bash
# mksite.sh DIR: the page of COUNTY ROAD and what it loads. mksite.sh DIR four: the page of the first four
cd "$(dirname "$0")" || exit 1; mkdir -p "$1"; cp ../../retro/play/engine.js sengine.js stables.js "$1"/; if [ "$2" = four ]; then T='round road wind above'; cp page.src.html "$1"/index.html; else T=county; cp county.js "$1"/; cp county.src.html "$1"/index.html; { printf 'var HOUSE='; cat house.json; } > "$1"/house.js; fi
for t in $T; do { printf 'TABLES.%s=' $t; cat tables/$t.json; printf ';\n'; } > "$1"/$t-art.js; done
