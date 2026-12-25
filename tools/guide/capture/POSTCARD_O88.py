"""Postcards' screenshots, for tools/guide/manuals/POSTCARD_O88.md.

    python3 tools/guide/capture/run.py POSTCARD_O88 --apps build/card360.img"""
import os88marty as M


def capture(ui, shot):
    m = ui.m
    glass = (0, 0, 640, 480)

    ui.open_drive("B")
    ui.open("POSTCARD.O88")
    M.guest_sleep(m, 24)
    M.vga_relatch(m)                        # (MartyPC shows 400 of the 480 lines until it is told: os88marty.py)
    M.guest_sleep(m, 2)
    shot("postcard-hearth", rect=glass, settle=False)
    m.key("Digit4")
    M.guest_sleep(m, 21)
    shot("postcard-harbour", rect=glass, settle=False)
    m.key("Escape")
    M.guest_sleep(m, 5)
    M.vga_relatch(m)
    ui.settle()
    shot("postcard-window", window="Postcards", pad=8)
