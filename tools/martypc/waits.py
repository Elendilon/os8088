#!/usr/bin/env python3
"""The twins of the VGA machines that CHARGE WAIT STATES.

    python3 tools/martypc/waits.py < os8088_machines.toml   # them, as TOML
    python3 tools/martypc/waits.py --list                   # their names

MartyPC's VGA and EGA hold the bus for nothing unless a machine asks
(patches/20-vga-wait-states.patch), and every machine of os8088_machines.toml
stays that way, to the clock. Beside each one with a VGA stands a twin per
card below, by ONE RULE:

    <machine>_<card>        os8088_xt_vga_720b  ->  os8088_xt_vga_720b_oti037c

A twin differs from its machine in `waits = "<card>"` on the VGA and in
nothing else. They are written by build.sh into the run tree rather than kept
in the file, so that a machine added there has its twins and no twin can drift.
The figures of a card are in the patch (devices/vga_waits.rs), their sources in
docs/MARTYPC-DEBUG.md. No machine here has an EGA; one takes `read_wait` and
`write_wait`, and no card of its kind has a name.
"""
import re
import sys

# card type -> the cards of `waits` (VgaWaitProfile) a machine of it has twins of
TWINS = {
    "VGA": ("pvga1a", "oti037c", "et4000", "ibmvga"),
}


def blocks(text):
    """The [[machine]] tables of a config, each without its trailing comments."""
    out = []
    for b in re.split(r"(?m)^\[\[machine\]\][^\n]*\n", text)[1:]:
        lines = [ln for ln in b.splitlines() if not ln.lstrip().startswith("#")]
        out.append("[[machine]]\n" + "\n".join(lines).rstrip() + "\n")
    return out


def twins(text):
    """{twin's name: its TOML} for every VGA machine in `text`."""
    out = {}
    for b in blocks(text):
        name = re.search(r'(?m)^name\s*=\s*"([^"]+)"', b)
        for kind, cards in TWINS.items():
            line = re.compile(r'(?m)^(\s*)type\s*=\s*"%s"[^\n]*$' % kind)
            if not (name and line.search(b)):
                continue
            for card in cards:
                t = line.sub(lambda m: '%s\n%swaits = "%s"'
                             % (m.group(0), m.group(1), card), b)
                new = "%s_%s" % (name.group(1), card)
                out[new] = t.replace(name.group(0), 'name = "%s"' % new, 1)
    return out


def main():
    if sys.argv[1:] == ["--list"]:
        import os
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "configs", "os8088_machines.toml")) as f:
            print("\n".join(twins(f.read())))
        return
    print("\n# --- written by tools/martypc/waits.py, not kept in the tree ---")
    print("\n".join(twins(sys.stdin.read()).values()))


if __name__ == "__main__":
    main()
