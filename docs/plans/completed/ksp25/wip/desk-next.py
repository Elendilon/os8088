#!/usr/bin/env python3
"""ksp25 agent desk: IDEAS 1-4 of docs/plans/completed/ksp25/desk.md, as exact
edits. NOT applied, NOT assembled. Run from the worktree root; each old text
must match exactly once. Then assemble all four kernels and gate."""
def edit(p, pairs):
    s = open(p).read()
    for old, new in pairs:
        assert s.count(old) == 1, (p, s.count(old), old[:60])
        s = s.replace(old, new)
    open(p, 'w').write(s)

edit('kernel/desksc.inc', [
 ("    mul ah\n    mov bx, ax\n    mov es, [sc_seg]\n",
  "    mul ah\n    xchg ax, bx                 ; (AX is popped below)\n    mov es, [sc_seg]\n"),
 ("    jmp short .stat             ; component is the entry, its NUL stored -\n",
  "    SKIPF2                      ; component is the entry, its NUL stored -\n"),
 ("    mov byte [si], 0            ; is assoc_dclus and not assoc_doc\n",
  "    mov [si], ch                ; is assoc_dclus and not assoc_doc. CH = 0\n"),
 ("    jne .x\n    mov cl, [sc_nrows]\n    xor ch, ch\n    jcxz .x                     ; no row, no work and no I/O: what every\n    mov al, DESK_SC0            ; machine without a widget pays\n",
  "    jne .x\n    mov al, DESK_SC0            ; every shortcut zone: sc_row refuses past [sc_nrows]\n"),
 ("    push ax\n    push cx\n    call sc_open                ; NO lock held - kmain's context\n    pop cx\n    pop ax",
  "    push ax\n    call sc_open                ; NO lock held - kmain's context\n    pop ax"),
 ("    inc ax\n    loop .l\n", "    inc ax\n    cmp al, DESK_NZ\n    jb .l\n"),
 ("sc_modcall:\n    push bx                     ; mod_live answers a row in BX\n", "sc_modcall:\n"),
 ("    pop ax\n    pop bx\n    ret\n.full:\n    pop ax\n    call far [CPFP + CPE_SC * 4]\n    pop bx\n    ret\n.no:\n    pop bx\n",
  "    pop ax\n    ret\n.full:\n    pop ax\n    call far [CPFP + CPE_SC * 4]\n    ret\n.no:\n"),
])
edit('kernel/stikmenu.inc', [
 ("    jc .nodisk\n    call far [SMNFP + SMN_TRACK] ; CF = 0 a pick is posted: keep the image\n    jnc .out\n    mov al, MOD_STIKM\n",
  "    jnc .go\n    call hbf_nodisk             ; ...and on: the slot is mod_gone's CF = 1, the drop finds no claim\n.go:\n    call far [SMNFP + SMN_TRACK] ; CF = 0 a pick is posted: keep the image\n    jnc .out\n.drop:\n    mov al, MOD_STIKM\n"),
 ("    retf\n.nodisk:\n    call hbf_nodisk\n    jmp short .out\n", "    retf\n"),
 ("    call far [SMNFP + SMN_ACT]\n    mov al, MOD_STIKM\n    call mod_drop\n    retf\n",
  "    call far [SMNFP + SMN_ACT]\n    jmp short stm_track_x.drop  ; AX comes back 0FFFFh: its clobber\n"),
])
edit('kernel/deskmod.inc', [
 ("    mov si, inst_tab\n.scan:\n    test byte [si+I_FLAGS], IF_DESK\n",
  "    mov si, inst_tab + I_FLAGS\n.scan:\n    test byte [si], IF_DESK\n"),
 ("    cmp si, inst_tab + INST_MAX * I_RECSZ\n", "    cmp si, inst_tab + I_FLAGS + INST_MAX * I_RECSZ\n"),
])
print("applied: update the headers (sc_modcall clobbers BX; stm_act_x returns AX = 0FFFFh) and gate")
