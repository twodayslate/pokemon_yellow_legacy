; Search after the active box, wrapping at box 12. Never probe uninitialized
; box headers, which may contain arbitrary cartridge RAM. D = next box, carry
; = all full. The probe before the throw must leave both SRAM and battle WRAM intact.
FindNextCatchBox::
	ld a, [wCurrentBoxNum]
	and $7f
	ld c, a
.loop
	inc a
	cp NUM_BOXES
	jr c, .index
	xor a
.index
	cp c
	jr z, .allFull
	push af
	ld hl, wCurrentBoxNum
	bit 7, [hl]
	jr z, .found
	push bc
	ld hl, BoxSRAMPointerTable
	call GetBoxSRAMLocation.forIndex
	call EnableSRAMAndLatchClockData
	ld a, b
	ld [MBC1SRamBank], a
	ld d, [hl]
	call DisableSRAMAndPrepareClockData
	pop bc
	ld a, d
	cp MONS_PER_BOX
	jr c, .found
	pop af
	jr .loop
.found
	pop af
	ld d, a
	and a
	ret
.allFull
	scf
	ret

; A new adventure may be running over somebody else's existing save.
; Leave overwriting that file to the standard Save confirmation.
CanSaveCatchBox::
	ld a, [wSaveFileStatus]
	cp 2
	jp z, SAVCheckRandomID
	xor a
	ret

SwitchToNextCatchBox::
	call FindNextCatchBox
	ret c
	push de
	ld hl, wCurrentBoxNum
	bit 7, [hl]
	call z, EmptyAllSRAMBoxes
	call GetBoxSRAMLocation
	ld d, h
	ld e, l
	ld hl, wBoxDataStart
	call CopyBoxToOrFromSRAM
	pop de
	ld a, d
	or $80
	ld [wCurrentBoxNum], a
	call GetBoxSRAMLocation
	call EnableSRAMAndLatchClockData
	ld a, b
	ld [MBC1SRamBank], a
	ld de, wBoxDataStart
	ld bc, wBoxDataEnd - wBoxDataStart
	call CopyData
	; Keep the incoming SRAM box intact. Until the overworld saves, Continue
	; still refers to the old active box in sCurBoxData and this inactive box.
	call DisableSRAMAndPrepareClockData
	ld a, 1
	ld [wPendingCatchBoxSave], a
	ret
