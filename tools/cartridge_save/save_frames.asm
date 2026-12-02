; Part of the WRAM-resident CGB journal worker for the Followers edition.
; During programming the cartridge can only be read at the poll address.

; Copy one chunk out of SRAM before the unlock sequence changes mapper state.
; Keep the independent source CRC across chunks, then verify the whole flash
; image with FlashCRC before publishing the completion byte.
DEF CHUNK_BYTES EQU 32
; FindNewest already checked this record's checksum and completion marker.
; A byte-identical save is durable. Check all four banks before skipping it.
MatchesCommittedSRAM:
    ld [Slot], a
    ld b, 0
.bank
    call Window
.byte
    ld a, [de]
    cp [hl]
    ret nz
    inc de
    inc hl
    ld a, l
    and $7f
    call z, IdleFrame
    bit 6, h
    jr z, .byte
    inc b
    bit 2, b
    jr z, .bank
    xor a
    ret

WritePayload:
    ld a, e
    ld [SourceCRC], a
    ld a, d
    ld [SourceCRC+1], a
    ld b, 0
.bank
    call Window
.chunk
    push bc ; SRAM bank
    call EnableBank
    push de ; next flash address
    ld de, Chunk
    ld c, CHUNK_BYTES
.copy
    ld a, [hli]
    ld [de], a
    inc de
    dec c
    jr nz, .copy
    push hl ; next SRAM address
    ld a, [SourceCRC]
    ld e, a
    ld a, [SourceCRC+1]
    ld d, a
    ld hl, Chunk
.crc
    ld a, [hli]
    call CRCByte
    ld a, l
    cp LOW(Chunk + CHUNK_BYTES)
    jr nz, .crc
    ld a, e
    ld [SourceCRC], a
    ld a, d
    ld [SourceCRC+1], a
    pop bc
    pop de
    push bc
    ld hl, Chunk
.program
    ld a, [hli]
    cp $ff ; Erase has already verified every byte. FlashCRC checks again.
    call nz, Program
    inc de
    ld a, l
    cp LOW(Chunk + CHUNK_BYTES)
    jr nz, .program
    call IdleFrame
    pop hl
    pop bc
    bit 6, h
    jr z, .chunk
    inc b
    bit 2, b
    jr z, .bank
    ld a, [SourceCRC]
    ld e, a
    ld a, [SourceCRC+1]
    ld d, a
    ret

InitSaveFrames:
    ld a, 1
    ld [FramesEnabled], a
    ; The dialog starts at x1, y14. Other save paths use the same worker
    ; without drawing over the PC, trade or Hall of Fame screens.
    ld hl, $c3a0 + 14 * 20 + 1 ; wTileMap
    ld de, SavingTiles
    ld b, 9
.match
    ld a, [de]
    cp [hl]
    ret nz
    inc hl
    inc de
    dec b
    jr nz, .match
    ldh a, [$ffbc] ; hAutoBGTransferDest
    ld l, a
    ldh a, [$ffbd]
    ld h, a
    ld de, 14 * 32 + 7
    add hl, de
    ld a, l
    ld [DotsAddress], a
    ld a, h
    ld [DotsAddress+1], a
    ret

; Only this idle path calls the native audio engine. Preserve all loop
; registers, ROM bank, stack and WRAM mapping. Interrupts stay masked.
IdleFrame:
    ld a, [FramesEnabled]
    and a
    ret z
    ldh a, [$ff0f]
    bit 0, a
    ret z
    push bc
    push de
    push hl
    call DrawSaveFrame
    call RestoreMixer
    ld [WorkerSP], sp
    ld a, [GameBank]
    ld b, a
    ld a, [GameSP]
    ld l, a
    ld a, [GameSP+1]
    ld h, a
    ld a, 127
    ld [ROMSEL], a
    jp TickMusicROM
AfterMusicTick:
    ld a, [ReadBank]
    ld [ROMSEL], a
    pop hl
    pop de
    pop bc
    ret

; A physical erase can span many frames. Silence the held note once and
; animate from WRAM until status polling says the array is readable again.
BusyFrame:
    ld a, [FramesEnabled]
    and a
    ret z
    ldh a, [$ff0f]
    bit 0, a
    ret z
    push bc
    push de
    push hl
    ld a, [MixerMuted]
    and a
    jr nz, .draw
    ldh a, [$ff25] ; NR51, channel routing
    ld [MixerRoutes], a
    xor a
    ldh [$ff25], a
    inc a
    ld [MixerMuted], a
.draw
    call DrawSaveFrame
    pop hl
    pop de
    pop bc
    ret

RestoreMixer:
    ld a, [MixerMuted]
    and a
    ret z
    xor a
    ld [MixerMuted], a
    ld a, [MixerRoutes]
    ldh [$ff25], a
    ret

DrawSaveFrame:
    ld hl, $ff0f
    res 0, [hl] ; retain pending timer, serial, joypad and LCD flags
    ld a, [DotsAddress+1]
    and a
    ret z
    ld h, a
    ld a, [DotsAddress]
    ld l, a
    ld a, [DotTick]
    inc a
    ld [DotTick], a
    and 7
    ret nz
    ld a, [DotCount]
    inc a
    cp 4
    jr c, .count
    ld a, 1
.count
    ld [DotCount], a
    ld b, a
    ld c, 3
    ldh a, [$ff4f]
    push af
    xor a
    ldh [$ff4f], a
.dot
    ld d, $7f ; space
    ld a, b
    and a
    jr z, .wait
    dec b
    ld d, $e8 ; period
.wait
    ldh a, [$ff41] ; STAT, VRAM accessible in HBlank and VBlank
    bit 1, a
    jr nz, .wait
    ld a, d
    ld [hli], a
    dec c
    jr nz, .dot
    pop af
    ldh [$ff4f], a
    ret

SavingTiles: db $92,$a0,$b5,$a8,$ad,$a6,$e8,$e8,$e8
GameBank: db 0
GameSP: dw 0
WorkerSP: dw 0
ReadBank: db 0
FramesEnabled: db 0
MixerMuted: db 0
MixerRoutes: db 0
DotsAddress: dw 0
DotTick: db 0
DotCount: db 0
SourceCRC: dw 0
ValidSlots: db 0 ; reset when the resident worker is copied at transaction entry
Chunk: ds CHUNK_BYTES, 0
    ds (-@) & $ff, 0
CRCTable: INCBIN "crc-table.bin"
    ASSERT LOW(CRCTable) == 0
