#!/bin/sh
# usage: lst.sh <tag> [tree]   - assemble all four kernels with listings into scratch/<tag>/
S=/home/user/ksp25/scratch/diskw
T=${2:-/home/user/wt/diskw}
tag=$1
mkdir -p $S/$tag
cd $T || exit 1
for k in big small emu mega; do
  case $k in
    big) D="-DKERN_BIG"; B=build ;;
    small) D="-DKERN_SMALL"; B=build/smallk ;;
    emu) D="-DKERN_BIG -DKERN_EMU"; B=build/emuk ;;
    mega) D="-DKERN_BIG -DKERN_MEGA"; B=build/megak ;;
  esac
  nasm -f bin -w+error -Le -Lf -I kernel/ -I apps/ -I $B/ $D -l $S/$tag/$k.lst --before "[map all $S/$tag/$k.map]" -o $S/$tag/$k.bin kernel/kernel.asm || echo "FAIL $k"
done
