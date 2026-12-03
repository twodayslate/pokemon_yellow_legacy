; Counts occupy formerly unused bytes in the checksummed main save block.
; Their addresses and the original bag/PC layout also work with old saves.
CaseCountAddress:
	sub HM01
	ld hl, wCaseCounts1
	cp 27
	jr c, .word
	sub 27
	ld hl, wCaseCounts2
	cp 12
	jr c, .word
	sub 12
	ld hl, wCaseCounts3
	cp 9
	jr c, .word
	sub 9
	ld hl, wCaseCounts4
	cp 5
	jr c, .word
	sub 5
	ld hl, wCaseCounts5
.word
	add a
	add l
	ld l, a
	ret nc
	inc h
	ret

IsBagMachineOperation:
	ld a, h
	cp HIGH(wNumBagItems)
	ret nz
	ld a, l
	cp LOW(wNumBagItems)
	ret nz
	ld a, [wcf91]
	cp HM01
	jr c, .no
	cp TM01 + NUM_TMS
	jr nc, .no
	xor a
	ret
.no
	or 1
	ret

FindMachineCase:
	ld hl, wBagItems
	ld a, [wNumBagItems]
	ld b, a
.loop
	ld a, b
	and a
	jr z, .missing
	ld a, [hli]
	inc hl
	cp TM_CASE
	ret z
	dec b
	jr .loop
.missing
	or 1
	ret

ClearMachineCase:
	ld c, HM01
.loop
	ld a, c
	call CaseCountAddress
	xor a
	ld [hli], a
	ld [hl], a
	inc c
	ld a, c
	cp TM01 + NUM_TMS
	jr nz, .loop
	ret

AddMachineToCase:
	push bc
	push de
	push hl
	call FindMachineCase
	jr z, .add
	ld a, [wcf91]
	push af
	ld a, [wItemQuantity]
	push af
	ld a, TM_CASE
	ld [wcf91], a
	ld a, 1
	ld [wItemQuantity], a
	ld hl, wNumBagItems
	call AddItemToInventory_.ordinary
	pop bc
	ld a, b
	ld [wItemQuantity], a
	pop bc
	ld a, b
	ld [wcf91], a
	jr nc, .done
	call ClearMachineCase
.add
	ld a, [wcf91]
	call CaseCountAddress
	ld a, [hli]
	ld b, a
	ld a, [wItemQuantity]
	add [hl]
	ld c, a
	ld a, b
	adc 0
	jr c, .full
	ld [hl], c
	dec hl
	ld [hl], a
	scf
	jr .done
.full
	and a
.done
	pop hl
	pop de
	pop bc
	ret

RemoveMachineFromCase:
	ld a, [wcf91]
	call CaseCountAddress
	inc hl
	ld a, [wItemQuantity]
	ld e, a
	ld a, [hl]
	sub e
	ld e, a
	dec hl
	ld a, [hl]
	sbc 0
	ret c
	ld [hli], a
	ld [hl], e
	ret

; Input e = item. Return e = quantity capped for single-byte callers.
GetCaseQuantity::
	call FindMachineCase
	jr nz, .zero
	ld a, e
	call CaseCountAddress
	ld a, [hli]
	and a
	ld e, $ff
	ret nz
	ld e, [hl]
	ret
.zero
	ld e, 0
	ret

MigrateBagMachines::
	call FindMachineCase
	ret z
	ld a, [wNumBagItems]
	and a
	ret z
	cp BAG_ITEM_CAPACITY + 1
	ret nc
	ld b, a
	ld hl, wBagItems
.find
	ld a, [hli]
	inc hl
	cp HM01
	jr c, .next
	cp TM01 + NUM_TMS
	jr c, .migrate
.next
	dec b
	jr nz, .find
	ret
.migrate
	call ClearMachineCase
	ld hl, wBagItems
	ld de, wBagItems
	ld a, [wNumBagItems]
	ld b, a
	ld c, 0 ; whether the case has been written
	xor a
	ld [wNumBagItems], a
.read
	ld a, [hli]
	cp HM01
	jr c, .ordinary
	cp TM01 + NUM_TMS
	jr nc, .ordinary
	push de
	ld e, [hl]
	push hl
	call CaseCountAddress
	inc hl
	ld a, e
	add [hl]
	ld [hld], a
	jr nc, .summed
	inc [hl]
.summed
	pop hl
	pop de
	inc hl
	ld a, c
	and a
	jr nz, .advance
	inc c
	ld a, TM_CASE
	ld [de], a
	inc de
	ld a, 1
	jr .quantity
.ordinary
	ld [de], a
	inc de
	ld a, [hli]
.quantity
	ld [de], a
	inc de
	ld a, [wNumBagItems]
	inc a
	ld [wNumBagItems], a
.advance
	dec b
	jr nz, .read
	ld a, $ff
	ld [de], a
	ret
