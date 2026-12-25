; =============================================================================
; os8088 - apps/fireside/fidefs.inc - what FIRESIDE's engine and tools/fspack.py
; both know: the scene file's records (docs/FIRESIDE-SPEC.md 7)
; =============================================================================

; --- a scene file: a header that is not packed, then the chunks' table ---------
FF_NCHUNK   equ 5               ; byte: chunks
FF_STORE    equ 6               ; word: the head's bytes, whole paragraphs: its cels go behind it
FF_RAM      equ 8               ; ...and a dword: their bytes
FF_HDR      equ 32
FE_KIND     equ 0               ; a chunk: byte, its kind...
FE_PACKED   equ 1               ; ...is it packed...
FE_ARG      equ 2               ; ...a plate's first line...
FE_OFF      equ 4               ; ...a dword: where in the file...
FE_PLEN     equ 8               ; ...its bytes there and unpacked
FE_ULEN     equ 10
FE_SIZE     equ 12
FK_HEAD     equ 1
FK_PLATE    equ 2
FK_BUILD    equ 3
FK_PIX      equ 4
FK_SHOW     equ 5
FK_GO       equ 7               ; the script begins
FK_LOAD     equ 6               ; into the loader's buffer, from the byte FE_ARG on
FK_PAL      equ 8               ; the colours
FK_PLATED   equ 9               ; the picture is all there: the camera may move

; --- the head, the scene's segment's first bytes --------------------------------
FH_LINES    equ 2
FH_SA       equ 4               ; the split: the first zone's end, the second's start
FH_SB       equ 6
FH_NMOOD    equ 9
FH_NSEG     equ 10
FH_NCLIP    equ 11
FH_OSEG     equ 12
FH_OCLIP    equ 14
FH_OSCR     equ 16
FH_OFLK     equ 18
FH_LINE0    equ 20
FH_STORE    equ 22
FH_OLIST    equ 24              ; what the loader makes: the steps' lists of cels, the cels' records,
FH_OCEL     equ 26
FH_SPLIT    equ 28              ; byte: there is one
FH_NEXT     equ 30              ; the scene that follows, its eight letters (0: the script names none)
FH_OPAL     equ 32              ; the colours' records, five bytes each: moods, frames, colours, their order, differences
FH_NPAL     equ 34
FH_OCOL     equ 36              ; ...and where they go

; --- a stretch of colours --------------------------------------------------------
SG_START    equ 0
SG_N        equ 1
SG_KIND     equ 2               ; 0 stands, 1 plays by itself, 2 the script's
SG_ZONE     equ 3               ; 0 always there, 1 the top's, 2 the low one's
SG_PER      equ 4               ; units a frame, 0 stands
SG_PHASE    equ 6
SG_OSEQ     equ 8
SG_SEQN     equ 10
SG_STRIDE   equ 12
SG_BASE     equ 14              ; a word a mood
SG_DUE      equ 22              ; THE ENGINE'S from here: when it steps, while nobody sees it ([fi_dt] else),
SG_CUR      equ 24              ; its frame, as bytes from its base,
SG_POS      equ 26              ; its place in the order,
SG_OWE      equ 27              ; the first colour the card has not,
SG_FRESH    equ 28              ; and 1: not written whole since it was asked for
SG_Q        equ 29              ; and 1: it is in the queue
SG_PER0     equ 32
SG_SIZE     equ 34

; --- a clip ----------------------------------------------------------------------
CL_Y        equ 0
CL_H        equ 2
CL_P        equ 4
CL_ONEXT    equ 6               ; poses x poses: the step to make first, 0FFh none
CL_OSTEP    equ 8
CL_OSEQS    equ 10
CL_HOLD0    equ 12
CL_HOLD     equ 13              ; THE ENGINE'S from here. 0FFh: none, home
CL_G        equ 14              ; the pose on the card...
CL_T        equ 15              ; ...and the one to be there
CL_SEQ      equ 16              ; the sequence, 0FFh none...
CL_IDX      equ 17              ; ...its place in it (when it goes on: [fi_ct])
CL_PEND     equ 18              ; byte: it is in the list of those whose card is behind
CL_Q        equ 20              ; what is to be played, four at most
CL_QN       equ 24
CL_ONE      equ 25              ; the sequence is one that was played
CL_AGE      equ 26              ; word: since which refresh a step waits, 0 none
CL_NO       equ 28              ; word: twice its number
CL_FIRST    equ 30              ; byte: 1 its hold is made, and it may move; 2 all of it, and it may play
CL_SIZE     equ 40

; --- a step, a cel ---------------------------------------------------------------
ST_TO       equ 0
ST_N        equ 1
ST_LIST     equ 2
ST_M1       equ 4               ; when it may begin and must have (fspack.py window)
ST_M2       equ 6
ST_COST     equ 8
ST_LONG     equ 10              ; 1: it takes longer than the beam gives
ST_SIZE     equ 12
CE_AT       equ 0
CE_DI       equ 2
CE_COST     equ 4
CE_MASK     equ 6
CE_VRAM     equ 7               ; 1: in video memory; 0, 2, 4, 6: twice a segment of RAM's number
; ...a cel's clocks: its own, a run's and a cell's in video memory; its own, a plane's and a run's in RAM (fspack.py)
C_CEL       equ 610
C_RUN       equ 58
C_CELL      equ 18
C_RAM       equ 250
C_PLANE     equ 198
C_RRUN      equ 72
FT_RSEGP    equ 65024 / 16      ; ...which is so many paragraphs, behind the head (fspack.py RAMSEG)
FT_RSEGS    equ 4
CE_SIZE     equ 8

; --- the script's commands -------------------------------------------------------
FO_END      equ 0
FO_CAM      equ 1
FO_PAN      equ 2
FO_WAIT     equ 3
FO_PLAY     equ 4
FO_PLAYW    equ 5
FO_LOOP     equ 6
FO_STATE    equ 7
FO_RATE     equ 8
FO_MOOD     equ 9
FO_FADE     equ 10
FO_SFX      equ 11
FO_MAYBE    equ 12
FO_SCENE    equ 13
FO_ONEOF    equ 14              ; blocks, a word each: how far from that word it begins
FO_JUMP     equ 15              ; ...a block ends with a jump over the others
FO_TIMES    equ 16              ; its depth, how often at least, how many ways more, the block's bytes; and the
FO_NEXT     equ 17              ; ...block's end: its depth, and how far back it begins
FO_SONG     equ 18

; --- the card's clock, PIT counts ------------------------------------------------
FT_DIV      equ 32768           ; IRQ0's period while the show runs: 36.4 a second
%ifndef FI_CARDS
FI_VIEW     equ 200             ; lines that are seen
FT_REF      equ 17025           ; a refresh
FT_TOP      equ 1858            ; the blank's start to the view's first line
FT_VS       equ 2000            ; ...and to when the picture runs again: the start address may be written
FT_GUARD    equ 600             ; nothing is begun this near the blank
FI_PIECE    equ 2600            ; ...and a loader's piece not this near (fi_poll),
MK_NEAR     equ 800             ; ...nor one that is reckoned (mk_pay): a tick of the kernel's fits in there
FT_XBLANK   equ 3200            ; what the blank and its work take off a step across it
FT_BUDGET   equ 48              ; colours a blank
FT_BMIX     equ 32              ; ...while two moods are mixed
; (what the loader works on is what the show shows)
%define ld_sc    fi_sc
%define ld_scp   fi_scp
%define ld_rseg  fi_rseg
%define ld_store fi_store
%define ld_oclip fi_oclip
%else
; --- POSTCARDS (apps/postcard, docs/POSTCARD-SPEC.md): 320 x 240 at 60 Hz, a picture a page, and two of them in video memory: one is
; shown and the loader makes the other (its words are ld_*)
FI_VIEW     equ 240
FT_REF      equ 19982           ; 527 lines: the mode's vertical total is 525, and a VGA adds two
FT_TOP      equ 1782
FT_VS       equ 1926
FT_GUARD    equ 800
FI_PIECE    equ 3300
MK_NEAR     equ 1300
PC_LATE     equ 380             ; counts: 64 colours still fit into what is left of the blank
FT_XBLANK   equ 3500
FT_BUDGET   equ 64
FT_BMIX     equ 40
PC_PAGE     equ 240 * 80        ; a picture's addresses
PC_CELS     equ (65536 - 2 * PC_PAGE) / 2   ; ...and behind the two pictures a half each for their cels (fspack.py CARD_CELS)
%endif
