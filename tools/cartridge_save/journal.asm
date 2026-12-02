MACRO blank_tile
    ds 16, 0
ENDM
MACRO glyph
    db 0,0
    REPT 7
        db \1,\1
        SHIFT
    ENDR
ENDM
MACRO error_font
    ; One tile per message position, two equal bitplanes give color 3.
    blank_tile
    glyph $7c,$40,$40,$78,$40,$40,$40 ; F
    glyph $40,$40,$40,$40,$40,$40,$7c ; L
    glyph $38,$44,$44,$7c,$44,$44,$44 ; A
    glyph $3c,$40,$40,$38,$04,$04,$78 ; S
    glyph $44,$44,$44,$7c,$44,$44,$44 ; H
    blank_tile
    glyph $7c,$40,$40,$78,$40,$40,$7c ; E
    glyph $78,$44,$44,$78,$50,$48,$44 ; R
    glyph $78,$44,$44,$78,$50,$48,$44 ; R
    glyph $38,$44,$44,$44,$44,$44,$38 ; O
ENDM
MACRO error_display
    di
    ldh a, [$ff40]
    bit 7, a
    jr z, .off
.wait
    ldh a, [$ff44]
    cp 144
    jr c, .wait
.off
    xor a
    ldh [$ff40], a
    ldh [$ff4f], a
    ldh [$ff42], a
    ldh [$ff43], a
    ld de, $8000
    ld b, 16*11
.tiles
    ld a, [hli]
    ld [de], a
    inc de
    dec b
    jr nz, .tiles
    ld hl, $9800
    ld bc, 1024
.clear
    xor a
    ld [hli], a
    dec bc
    ld a, b
    or c
    jr nz, .clear
    xor a
    inc a
    ldh [$ff4f], a
    ld hl, $9800
    ld bc, 1024
.attr
    xor a
    ld [hli], a
    dec bc
    ld a, b
    or c
    jr nz, .attr
    xor a
    ldh [$ff4f], a
    ; Tile IDs spell FLASH ERROR on either LCD.
    ld hl, $98e4
    FOR ch, 1, 11
      IF ch == 6
        xor a
      ELSE
        ld a, ch
      ENDC
      ld [hli], a
    ENDR
    ld [hl], 8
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
    ld a, $91
    ldh [$ff40], a
.halt
    jr .halt
ENDM

; RGBDS overlay. Bank 127 is linker-unallocated in every whitelisted 2 MiB input.
DEF ROMSEL EQU $2100
DEF RAMSEL EQU $4000
DEF RAMG EQU $0000
DEF SLOT_A EQU $f8  ; 0x3e0000
DEF SLOT_B EQU $fc  ; 0x3f0000
DEF COMPLETE EQU $a5
DEF WRK_BANK EQU 7

SECTION "Entry wrappers", ROMX[$7f80], BANK[1]
BootWrapper::
    call ORIGINAL_DMA
IF PORTABLE
    ld b, 127
    ld hl, BatteryTest
    rst 0
ENDC
    ld b, 127
    ld hl, Boot
    rst 0
    ret
BootWrapperEnd::

SECTION "Save wrappers", ROMX[$7f80], BANK[$1c]
SaveWrapper::
    call ORIGINAL_CLOSE
    ld b, 127
    ld hl, Commit
    rst 0
    ret
DeleteWrapper::
    call ORIGINAL_CLOSE
    ld b, 127
    ld hl, Delete
    rst 0
    ret
HallWrapper::
    call ORIGINAL_HALL
    ld b, 127
    ld hl, Commit
    rst 0
    ret
SaveWrappersEnd::

IF HAS_STYLE
SECTION "Title setting wrapper", ROMX[$7f80], BANK[$10]
StyleWrapper::
    call ORIGINAL_STYLE_CLOSE
    ld b, 127
    ld hl, Commit
    rst 0
    ret
StyleWrapperEnd::
ENDC

SECTION "Journal loader", ROMX[$4000], BANK[127]
Payload::
Boot::
    xor a
    jr Enter
Commit::
    ld a, 1
    jr Enter
Delete::
    ld a, 2
Enter:
    ld e, a
    ; Mask interrupts without changing IME (boot and gameplay enter differently).
    ldh a, [$ffff]
    push af
IF LIVE_SAVE
    bit 0, a
    jr z, .mask
    set 7, e ; music can run when the caller normally uses VBlank
.mask
ENDC
    xor a
    ldh [$ffff], a
    ldh a, [$ff70]
    ld d, a
    ld hl, sp+0
    ld b, h
    ld c, l
    ld a, 6
    ldh [$ff70], a
    ldh a, [$ff70]
    and 7
    cp 6
IF PORTABLE
    jr z, .color
    ; DMG/SGB lack banked work RAM. Leave the native game's SRAM path intact.
    pop af
    ldh [$ffff], a
    ret
.color
ELSE
    jp nz, ColorRequired
ENDC
    ld a, WRK_BANK
    ldh [$ff70], a
    ld sp, $dffe
    push bc ; old SP in the caller's original WRAM bank
    push de ; preserve that bank number across Worker
    push de
    ld hl, WorkerImage
    ld de, Worker
    ld bc, WorkerEnd - Worker
.copy
    ld a, [hli]
    ld [de], a
    inc de
    dec bc
    ld a, b
    or c
    jr nz, .copy
    pop de
IF LIVE_SAVE
    ld a, d
    ld [GameBank], a
    ld hl, sp+2 ; saved BC is the original stack below the saved IE
    ld a, [hli]
    ld [GameSP], a
    ld a, [hl]
    ld [GameSP+1], a
ENDC
    call Worker
    pop de
    pop hl
    ld a, d
    ldh [$ff70], a
    ld sp, hl
    pop af
    ldh [$ffff], a
    ret

; A DMG has no switchable WRAM. Show the same fail-stop screen from ROM.
ColorRequired:
    ld hl, ErrorImage ; on DMG the monochrome default palette is used
    jp ShowErrorROM

WorkerImage:
LOAD "Resident flash code", WRAMX[$d000], BANK[7]
Worker::
    ld a, e
IF LIVE_SAVE
    and $7f
ENDC
    ld [Mode], a
IF LIVE_SAVE
    and a
    jr z, .ready
    bit 7, e
    call nz, InitSaveFrames
.ready
ENDC
IF PORTABLE
IF AUTO_INSTALL
    ; Only the hardware-verified installer places this marker in bank 128,
    ; outside the portable ROM. A normal 2 MiB cart can alias bank 0 here.
    ld a, $80
    ld [ROMSEL], a
    ld hl, $4000
    ld de, InstallMark
    ld b, InstallMarkEnd - InstallMark
    call MatchTag
    ld a, 0
    jr nz, .profileRead
    inc a
.profileRead
    ld [InstalledBoard], a
ENDC
    ; Install-time opt-in is on the physical cart, outside the 2 MiB game.
    ; Ordinary carts receive only mapper bank-select writes, never NOR commands.
    ld a, SLOT_A + 2
    call IsEnrolled
    jr z, .enrolled
    ld a, SLOT_B + 2
    call IsEnrolled
    jr nz, .done
.enrolled
    call CheckBoard
    jp c, Failed ; an explicitly enrolled cart must never acknowledge a failed save
ENDC
    call FindNewest
    ld a, [Mode]
    and a
    jr nz, .save
    ld a, [Active]
    and a
    call nz, Restore
    jr .done
.save
IF !PORTABLE
    call CheckBoard
ENDC
IF LIVE_SAVE
    ld a, [Mode]
    cp 1
    jr nz, .commit ; deletion must still replace both records
    ld a, [ValidSlots]
    cp 2
    jr nz, .commit ; replenish a missing or damaged second copy
    ld a, [Active]
    call MatchesCommittedSRAM
    jr z, .done
.commit
ENDC
    call WriteNext
    ld a, [Mode]
    cp 2
    call z, WriteNext ; after confirmed deletion BOTH records contain cleared SRAM
.done
IF LIVE_SAVE
    call RestoreMixer
ENDC
    xor a
    ld [RAMSEL], a
    ld [RAMG], a
    ld a, 127
    ld [ROMSEL], a
    ret

IF PORTABLE
IsEnrolled:
    ld [ROMSEL], a
IF AUTO_INSTALL
    ; A verified installation also owns untagged saves from the dedicated ROM.
    ld a, [InstalledBoard]
    dec a
    ret z
ENDC
    ld hl, $4020
    ld de, Enrollment
    ld b, EnrollmentEnd - Enrollment
MatchTag:
.byte
    ld a, [de]
    cp [hl]
    ret nz
    inc de
    inc hl
    dec b
    jr nz, .byte
    ret
ENDC

; No live ROM code, interrupt handler, or stack is in flash while it is busy.
CheckBoard:
    ld a, $ff
    ld [ROMSEL], a
    ld hl, AliasSignature
    ld de, SignatureCopy
    ld b, 8
.alias
    ld a, [de]
    cp [hl]
    jr nz, .identify
    inc de
    inc hl
    dec b
    jr nz, .alias
IF PORTABLE
    scf
    ret
ELSE
    jp Failed ; high ROM address bit aliases our engine in bank $7f
ENDC
.identify
    call Unlock
    ld a, $90
    ld [$0aaa], a
    ld hl, $0000
    ld a, [hl]
    cp $01
    jr nz, .bad
    ld a, [$0002]
    cp $7e
    jr nz, .bad
    ld a, [$001c]
    cp $1a
    jr nz, .bad
    ld a, [$001e]
    and a
    jr nz, .bad
    ld a, $f0
    ld [$0000], a
    ; The successful comparison with zero cleared carry.
    ret
.bad
    ld a, $f0
    ld [$0000], a
IF PORTABLE
    scf
    ret
ELSE
    jp Failed
ENDC

; Four magic bytes, LE generation, LE CRC-16/CCITT-FALSE, completion byte.
; CRC covers the generation bytes followed by all 32768 SRAM bytes.
FindNewest:
    xor a
    ld [Active], a
    ld [Generation], a
    ld [Generation+1], a
    ld a, SLOT_A
    call Inspect
    ld a, SLOT_B
Inspect:
    ld [Slot], a
    add 2
IF PORTABLE
    ; Keep the last enrolled, valid slot intact if the other tag is damaged.
    call IsEnrolled
    ret nz
ELSE
    ld [ROMSEL], a
ENDC
    ld hl, $4000
    ld de, Magic
    ld b, 4
.magic
    ld a, [de]
    cp [hl]
    ret nz
    inc hl
    inc de
    dec b
    jr nz, .magic
    ld de, HeaderGen
    ld b, 4
.header
    ld a, [hli]
    ld [de], a
    inc de
    dec b
    jr nz, .header
    ld a, [hl]
    cp COMPLETE
    ret nz
    call FlashCRC
    ld a, [HeaderCRC]
    cp e
    ret nz
    ld a, [HeaderCRC+1]
    cp d
    ret nz
IF LIVE_SAVE
    ld hl, ValidSlots
    inc [hl]
ENDC
    ld a, [Active]
    and a
    jr z, .use
    ; With two alternating records the age difference is one, including wrap.
    ld a, [Generation]
    ld c, a
    ld a, [HeaderGen]
    sub c
    ld a, [Generation+1]
    ld c, a
    ld a, [HeaderGen+1]
    sbc c
    bit 7, a
    ret nz
.use
    ld a, [Slot]
    ld [Active], a
    ld a, [HeaderGen]
    ld [Generation], a
    ld a, [HeaderGen+1]
    ld [Generation+1], a
    ret

SeedCRC:
    ld de, $ffff
    ld a, [HeaderGen]
    call CRCByte
    ld a, [HeaderGen+1]
CRCByte:
IF LIVE_SAVE
    ; Two aligned pages implement the same CCITT-FALSE update in one lookup.
    xor d
    ld c, a
    ld b, HIGH(CRCTable)
    ld a, [bc]
    ld d, a
    inc b
    ld a, [bc]
    xor e
    ld e, d
    ld d, a
    ret
ELSE
    xor d
    ld d, a
    ld c, 8
.bit
    sla e
    rl d
    jr nc, .next
    ld a, d
    xor $10
    ld d, a
    ld a, e
    xor $21
    ld e, a
.next
    dec c
    jr nz, .bit
    ret
ENDC

FlashCRC:
    call SeedCRC
    ld a, [Slot]
    call .bank
    ld a, [Slot]
    inc a
.bank
    ld [ROMSEL], a
IF LIVE_SAVE
    ld [ReadBank], a
ENDC
    ld hl, $4000
.byte
    ld a, [hli]
    call CRCByte
IF LIVE_SAVE
    ld a, l
    and $7f
    call z, IdleFrame
ENDC
    bit 7, h
    jr z, .byte
    ret

; Select one of the four SRAM banks and its matching 8 KiB flash window.
; Input B = SRAM bank. DE = flash address. HL = SRAM address.
Window:
    ld a, b
    srl a
    ld hl, Slot
    add [hl]
    ld [ROMSEL], a
IF LIVE_SAVE
    ld [ReadBank], a
ENDC
    ld de, $4000
    bit 0, b
    jr z, .even
    ld d, $60
.even
    ld hl, $a000
EnableBank:
    ld a, $0a
    ld [RAMG], a
    ld a, b
    ld [RAMSEL], a
    ret

Restore:
    ld [Slot], a
    ld b, 0
.bank
    call Window
.byte
    ld a, [de]
IF AUTO_INSTALL
    cp [hl]
    jr z, .advance
    ld [hl], a
.advance
    inc hl
ELSE
    ld [hli], a
ENDC
    inc de
    bit 6, h ; $a000..$bfff ends at $c000
    jr z, .byte
    inc b
    bit 2, b
    jr z, .bank
    ret

WriteNext:
    ld a, [Active]
IF PORTABLE
    and a
    jr nz, .choose
    ; Neither record validated. Prefer writing opposite an existing opt-in.
    ld a, SLOT_B + 2
    call IsEnrolled
    ld a, SLOT_A
    jr z, .slot
    ld a, SLOT_B
    jr .slot
.choose
ENDC
    cp SLOT_A
    ld a, SLOT_A
    jr nz, .slot
    ld a, SLOT_B
.slot
    ld [Slot], a
    ld hl, Generation
    inc [hl]
    jr nz, .gen
    inc hl
    inc [hl]
.gen
    ld a, [Generation]
    ld [HeaderGen], a
    ld a, [Generation+1]
    ld [HeaderGen+1], a
    call Erase
    call SeedCRC
IF LIVE_SAVE
    call WritePayload
ELSE
    ld b, 0
.bank
    push de ; running CRC
    call Window
    pop de
    ld hl, $a000
    bit 0, b
    ld a, $40
    jr z, .even
    ld a, $60
.even
    ld [FlashHigh], a
.byte
    call EnableBank ; flash command writes may also affect mapper registers
    ld a, [hl]
    ld [Value], a
    call CRCByte
    push hl
    push de
    ld a, h
    sub $a0
    ld d, a
    ld a, [FlashHigh]
    add d
    ld d, a
    ld e, l
    ld a, [Value]
    call Program
    pop de
    pop hl
    inc hl
    bit 6, h
    jr z, .byte
    inc b
    bit 2, b
    jr z, .bank
ENDC
    ld a, e
    ld [HeaderCRC], a
    ld a, d
    ld [HeaderCRC+1], a
    call FlashCRC ; independent array read following programming
    ld a, [HeaderCRC]
    cp e
    jp nz, Failed
    ld a, [HeaderCRC+1]
    cp d
    jp nz, Failed
    ld a, [Slot]
    add 2
    ld [ROMSEL], a
IF PORTABLE
    ; Propagate the opt-in while the other sector is still intact.
    ld hl, Enrollment
    ld de, $4020
    ld b, EnrollmentEnd - Enrollment
.enroll
    ld a, [hli]
    call Program
    inc de
    dec b
    jr nz, .enroll
ENDC
    ld hl, Magic
    ld de, $4000
    ld b, 8
.header
    ld a, [hli]
    call Program
    inc de
    dec b
    jr nz, .header
    ld a, COMPLETE ; the sole publication write
    call Program
    ld a, [Slot]
    ld [Active], a
    ret

Unlock:
    ld a, $aa
    ld [$0aaa], a
    ld a, $55
    ld [$0555], a
    ret

Erase:
    ld a, [Slot]
    ld [ROMSEL], a
    xor a
    ld [RAMG], a
    call Unlock
    ld a, $80
    ld [$0aaa], a
    call Unlock
    ld de, $4000
    ld a, $30
    ld [de], a
    ld a, $ff
    call Poll
    ; Power could have interrupted a previous erase. Check every byte, including
    ; the old completion marker, before programming anything into this sector.
    ld b, 4
    ld a, [Slot]
.bank
    ld [ROMSEL], a
IF LIVE_SAVE
    ld [ReadBank], a
ENDC
    push af
    ld hl, $4000
.byte
    ld a, [hli]
    inc a
    jp nz, Failed
IF LIVE_SAVE
    ld a, l
    and a
    call z, IdleFrame
ENDC
    bit 7, h
    jr z, .byte
    pop af
    inc a
    dec b
    jr nz, .bank
    ret

; Program and verify one byte. The caller has selected the destination ROM bank.
Program:
    cp $ff
    jr nz, .write
    ld a, [de]
    inc a
    ret z
    jp Failed
.write
    push af
    xor a
    ld [RAMG], a
    call Unlock
    ld a, $a0
    ld [$0aaa], a
    pop af
    ld [de], a
Poll:
    push bc
    push hl
    ld b, a ; expected byte
    ld c, 64
    ld hl, 0 ; 64 x 65536 bounded attempts, including erase on fast CGB
.wait
    ld a, [de]
    cp b
    jr nz, .busy
    ld a, [de]
    cp b
    jr z, .ok
.busy
    dec hl
IF LIVE_SAVE
    ; Ordinary byte writes finish between ticks. A long erase has no safe
    ; ROM access window, so its feedback runs entirely in internal memory.
    ld a, l
    and a
    call z, BusyFrame
ENDC
    ld a, h
    or l
    jr nz, .wait
    dec c
    jr nz, .wait
    jp Failed
.ok
    pop hl
    pop bc
    ret

Failed::
    ; Do not return into a potentially busy flash chip or print "Game saved".
    ; Error display lives in internal memory and needs no banked game font.
IF LIVE_SAVE
    xor a
    ldh [$ff25], a
ENDC
    ld hl, ErrorTiles
    jp ShowErrorRAM

SignatureCopy: db "YLR127v1"
IF PORTABLE
Enrollment: db "YL/S29GL032/RAM1"
EnrollmentEnd:
IF AUTO_INSTALL
InstallMark: db "YL/S29GL/MBC5/v1"
InstallMarkEnd:
InstalledBoard: db 0
ENDC
ENDC
Magic: db "YLS1"
HeaderGen: dw 0
HeaderCRC: dw 0
Generation: dw 0
Active: db 0
Slot: db 0
Mode: db 0
Value: db 0
FlashHigh: db 0
IF LIVE_SAVE
    INCLUDE "save_frames.asm"
ENDC

; These routines and font bytes also execute from WRAM (or ROM on DMG).


ShowErrorRAM: error_display
ErrorTiles: error_font
WorkerEnd:
    ASSERT WorkerEnd < $df00 ; reserve the top of bank 7 for the worker stack
ENDL
IF LIVE_SAVE
; The array is idle and ROM bank 127 is selected whenever this executes.
; Restore the game's WRAM bank and stack for its existing music engine.
TickMusicROM:
    ld a, b
    ldh [$ff70], a
    ld sp, hl
    ld c, 1
    call $2180 ; UpdateMusicCTimes (verified by the builder)
    ld a, WRK_BANK
    ldh [$ff70], a
    ld a, [WorkerSP]
    ld l, a
    ld a, [WorkerSP+1]
    ld h, a
    ld sp, hl
    jp AfterMusicTick
ENDC
ShowErrorROM: error_display
ErrorImage: error_font
AliasSignature: db "YLR127v1"
IF PORTABLE
    INCLUDE "battery_test.asm"
ENDC
PayloadEnd::
