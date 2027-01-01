#!/bin/bash
# mksite.sh DIR: COUNTY ROAD and the designs of designs/ (tables.src.html). mksite.sh DIR four: the first four (page.src.html). DIR county: COUNTY ROAD alone
cd "$(dirname "$0")" || exit 1; mkdir -p "$1"; cp ../../retro/play/engine.js sengine.js stables.js kit.js "$1"/; { printf 'var HOUSE='; cat house.json; } > "$1"/house.js
case "$2" in four) T='round road wind above'; cp page.src.html "$1"/index.html;; county) T=county; cp county.js "$1"/; cp county.src.html "$1"/index.html;;
*) T=county; L=; cp county.js info.js "$1"/; for f in designs/*.js; do n=$(basename "$f" .js); case $n in *.test) continue;; esac; cp "$f" "$1"/; T="$T $n"; L="$L<script src=\"$n.js\"></script>"; done; sed "s#<!--DESIGNS-->#$L#" tables.src.html > "$1"/index.html;; esac
for t in $T; do { printf 'TABLES.%s=' $t; cat tables/$t.json; printf ';\n'; } > "$1"/$t-art.js; done
