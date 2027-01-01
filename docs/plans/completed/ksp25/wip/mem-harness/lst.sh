#!/bin/sh
# lst.sh <tree> <arm> <outprefix> [nolst] - assemble the kernel with a map (and a listing)
T=$1; ARM=$2; OUT=$3
case $ARM in
 big) B=build; D="";;
 small) B=build/smallk; D="-DKERN_SMALL";;
 emu) B=build/emuk; D="-DKERN_BIG -DKERN_EMU";;
 mega) B=build/megak; D="-DKERN_BIG -DKERN_MEGA";;
esac
L="-Lf -l $OUT.lst"; [ "$4" = nolst ] && L=""
cd $T && nasm -f bin -w+error -w-error=user -DKERNSIZE -I kernel/ -I apps/ -I $B/ $D $L --before "[map all $OUT.map]" -o $OUT.bin kernel/kernel.asm 2>$OUT.err
echo "rc=$? $ARM"
