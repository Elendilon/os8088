; =============================================================================
; os8088 - apps/postcard/pcwords.inc - POSTCARDS' header, icon and words (%included by apps/postcard/fimain.inc where it has Fireside's)
; =============================================================================
    OS88_HEADER 'Postcards', fi_entry, OS88_F_ICON, OS88_HIGH
    OS88_ICON16                 ; a card with a fir on it, its corner stamped (mask, then lines)
    dw 0x0000, 0xffff, 0xffff, 0xffff, 0xffff, 0xffff, 0xffff, 0xffff
    dw 0xffff, 0xffff, 0xffff, 0xffff, 0xffff, 0xffff, 0x0000, 0x0000
    dw 0x0000, 0xffff, 0x8001, 0xa0b9, 0x9029, 0xb8b9, 0x9001, 0xb8dd
    dw 0xfe01, 0xb8dd, 0xfe01, 0x9001, 0x8001, 0xffff, 0x0000, 0x0000
    OS88_ICON16_END

fi_title:   db 'Postcards', 0
fi_a1:      db 'Postcards for os8088', 0
fi_a2:      db 'Seven Christmas cards', 0
fi_a3:      db '1-7 a card  N next  P back', 0
fi_a4:      db 'M music  Space pause  Esc', 0
fi_a5:      db 'Contributed by Elendilon', 0
    TOASTSTR fi_t_disp, 'Postcards needs a VGA'
    TOASTSTR fi_t_files, 'No cards beside it'
    TOASTSTR fi_t_disk, 'A card will not read'
    TOASTSTR fi_t_small, 'Postcards needs 640K'
fi_line1:   db 'Seven Christmas cards,', 0
FI_LINE1    equ $ - fi_line1 - 1
fi_line2:   db 'and sixteen songs', 0
FI_LINE2    equ $ - fi_line2 - 1
