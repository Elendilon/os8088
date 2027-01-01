#!/bin/sh
# ll.sh <lst> <label> [lines]  - the listing from `label:` on, code lines only
L=$1; LAB=$2; N=${3:-80}
awk -v lab="$LAB" -v n="$N" '
  f==0 && $0 ~ ("<[0-9]> " lab ":") {f=1}
  f { if ($0 ~ /^ *[0-9]+ +[0-9A-F]{8} /) { print; c++ } else if ($0 ~ /<[0-9]> *[A-Za-z_.][A-Za-z0-9_.]*:/ ) print; if (c>=n) exit }
' $L | cut -c1-150
