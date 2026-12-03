AddCeladonGiftStock::
	ld a, [wCurMap]
	cp CELADON_MART_2F
	ret nz
	ld a, [wItemList + 1]
	cp TM_MEGA_PUNCH
	ret nz
	ld a, [wItemList]
	ld e, a
	ld d, 0
	ld hl, wItemList + 1
	add hl, de
	CheckEvent EVENT_GOT_TM18
	jr z, .softboiled
	ld [hl], TM_COUNTER
	inc hl
	inc e
.softboiled
	CheckEvent EVENT_GOT_TM41
	jr z, .end
	ld [hl], TM_SOFTBOILED
	inc hl
	inc e
.end
	ld [hl], $ff
	ld a, e
	ld [wItemList], a
	ret

GiftTMShopHint::
	text_start
	para "You can buy more"
	line "on the DEPT.STORE"
	cont "second floor."
	done
