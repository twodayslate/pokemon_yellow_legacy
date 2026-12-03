GetQuantityOfItemInBag:
; In: b = item ID
; Out: b = how many of that item are in the bag
	call GetPredefRegisters
	ld a, b
	cp HM01
	jr c, .ordinary
	cp TM01 + NUM_TMS
	jr nc, .ordinary
	ld e, a
	farcall GetCaseQuantity
	ld b, e
	ret
.ordinary
	ld hl, wNumBagItems
.loop
	inc hl
	ld a, [hli]
	cp $ff
	jr z, .notInBag
	cp b
	jr nz, .loop
	ld a, [hl]
	ld b, a
	ret
.notInBag
	ld b, 0
	ret
