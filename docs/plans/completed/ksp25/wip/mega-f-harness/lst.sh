#!/bin/sh
# assemble kern_mega with a listing and map into scratch: lst.sh <tree> <tag> [extra -D...]
T=$1; TAG=$2; shift 2
S=/home/user/ksp25/scratch/mega-f
cd $T && nasm -f bin -w+error -w-error=user -I kernel/ -I apps/ -I build/megak/ -DKERN_BIG -DKERN_MEGA "$@" \
  --before "[map all $S/$TAG.map]" -l $S/$TAG.lst -o $S/$TAG.bin kernel/kernel.asm 2>&1 | grep -v '^ks:\|warning: ks' | head -20
ls -la $S/$TAG.bin
