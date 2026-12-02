; Early read-only diagnostic until the player presses A. Runs while bank 127
; is mapped. Only the unused last sixteen bytes of SRAM bank 1 may be changed.
DEF PROBE_ADDR EQU $bff0
DEF PROBE_LEN EQU 16

BatteryTest:
    call .buttons
    cp %1001 ; exactly B + SELECT, active low
    ret nz
    ld a, $20
    call .readPad
    cp $f ; leave the original Up+B+Select erase shortcut alone
    ret nz
    ld a, $0a
    ld [RAMG], a
    ld a, 1
    ld [RAMSEL], a
    call .detect
    push af
    call .font
    pop af
    call .screen
.release
    call .buttons
    cp $f
    jr nz, .release
.waitA
    call .buttons
    cp $e ; A alone
    jr nz, .waitA
    call .detect
    cp 1
    ld de, .markA
    ld c, 1
    jr nz, .write
    ld de, .markB
    inc c
.write
    ld hl, PROBE_ADDR
    ld b, PROBE_LEN
.copy
    ld a, [de]
    ld [hli], a
    inc de
    dec b
    jr nz, .copy
    push bc
    call .detect
    pop bc
    cp c
    jr nz, .failedWrite
    add 3 ; states 4/5 show the verified A/B result and power-off prompt
    jr .verified
.failedWrite
    ld a, 3
.verified
    push af
    call .lcdOff
    pop af
    call .screen
    ; Lock after a single write. Cold inspection always precedes this point.
    xor a
    ld [RAMG], a
.idle
    jr .idle
.buttons
    ld a, $10
.readPad
    ldh [$ff00], a
    REPT 4
        ldh a, [$ff00]
    ENDR
    and $f
    push af
    ld a, $30
    ldh [$ff00], a
    pop af
    ret
.detect
    ld de, .markA
    call .match
    ld a, 1
    ret z
    ld de, .markB
    call .match
    ld a, 2
    ret z
    xor a
    ret
.match
    ld hl, PROBE_ADDR
    ld b, PROBE_LEN
.byte
    ld a, [de]
    cp [hl]
    ret nz
    inc hl
    inc de
    dec b
    jr nz, .byte
    ret
.lcdOff
    ldh a, [$ff44]
    cp 144
    jr c, .lcdOff
    xor a
    ldh [$ff40], a
    ret
.font
    ; At this boot hook Init has cleared VRAM and disabled LCD/interrupts.
    xor a
    ldh [$ff4f], a
    ld hl, .letters
    ld de, $8010 ; tile 0 is blank
    ld b, 26*8
.glyph
    ld a, [hli]
    ld [de], a
    inc de
    ld [de], a
    inc de
    dec b
    jr nz, .glyph
    ld a, $80
    ldh [$ff68], a
    ld a, $ff
    ldh [$ff69], a
    ld a, $7f
    ldh [$ff69], a
    xor a
    REPT 6
        ldh [$ff69], a
    ENDR
    ld a, $e4
    ldh [$ff47], a
    ret
.screen
    push af
    ld de, .labels
.line
    ld a, [de]
    inc de
    ld h, a
    and a
    jr z, .status
    ld a, [de]
    inc de
    ld l, a
    call .text
    jr .line
.status
    pop af
    cp 4
    jr c, .current
    push af
    ld hl, $98e1
    ld de, .verifiedText
    call .text
    ld hl, $9921
    ld de, .cycleText
    call .text
    pop af
    sub 3
.current
    ld de, .none
    and a
    jr z, .show
    ld de, .a
    dec a
    jr z, .show
    ld de, .b
    dec a
    jr z, .show
    ld de, .failed
.show
    ld hl, $9800 + 32*4 + 1
    call .text
    ld a, $91
    ldh [$ff40], a
    ret
.text
    ld a, [de]
    inc de
    and a
    ret z
    sub $40 ; tile 1 = A, tile 26 = Z
    jr nc, .put
    xor a
.put
    ld [hli], a
    jr .text
.markA: db "YL-SRAM-A-7gH92!"
.markB: db "YL-SRAM-B-9vQ65?"
ASSERT @ - .markB == PROBE_LEN && .markB - .markA == PROBE_LEN
.labels
    db $98,$21,"SRAM POWER TEST",0
    db $98,$61,"CURRENT MARK",0
    db $98,$e1,"BACK UP SAVE FIRST",0
    db $99,$21,"A WRITES TEST MARK",0
    db $99,$61,"NOTE MARK THEN",0
    db $99,$81,"UNPLUG USB AND",0
    db $99,$a1,"POWER OFF",0
    db $99,$e1,"BOOT WITH SELECT B",0
    db $9a,$01,"COMPARE THE MARK",0
    db 0
.none: db "NONE        ",0
.a: db "A           ",0
.b: db "B           ",0
.failed: db "WRITE FAILED",0
.verifiedText: db "MARK VERIFIED     ",0
.cycleText: db "POWER OFF TO TEST ",0
.letters: INCBIN "letters.1bpp"
