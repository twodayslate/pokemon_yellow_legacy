GetMachinePrice::
; Input:  [wcf91] = Item Id of a TM
; Output: Stores the TM price at hItemPrice
	ld a, [wcf91] ; a contains TM item id
	cp TM_COUNTER
	jr z, .checkGiftPrice
	cp TM_SOFTBOILED
	jr nz, .normal
.checkGiftPrice
	ld a, [wCurMap]
	cp CELADON_MART_2F
	jr nz, .normal
	ld hl, wListPointer
	ld a, [hli]
	cp LOW(wItemList)
	jr nz, .normal
	ld a, [hl]
	cp HIGH(wItemList)
	jr nz, .normal
	xor a
	ldh [hItemPrice + 2], a
	ldh [hItemPrice + 1], a
	ldh [hItemPrice], a
	ld a, [wGameStage]
	and a
	ld a, $10 ; 100,000 in packed BCD
	jr z, .preLeague
	ld a, $98 ; 9,800
	ldh [hItemPrice + 1], a
	ret
.preLeague
	ldh [hItemPrice], a
	ret
.normal
	ld a, [wcf91]
	sub TM01 ; underflows below 0 for HM items (before TM items)
	ret c ; HMs are priceless
	ld d, a
	ld hl, TechnicalMachinePrices
	srl a
	ld c, a
	ld b, 0
	add hl, bc
	ld a, [hl] ; a contains byte whose high or low nybble is the TM price (in thousands)
	srl d
	jr nc, .highNybbleIsPrice ; is TM id odd?
	swap a
.highNybbleIsPrice
	and $f0
	ldh [hItemPrice + 1], a
	xor a
	ldh [hItemPrice], a
	ldh [hItemPrice + 2], a
	ret

INCLUDE "data/items/tm_prices.asm"

FinishLoadingMachines:
	call SAVGoodChecksum
	farcall MigrateBagMachines
	and a
	ret
