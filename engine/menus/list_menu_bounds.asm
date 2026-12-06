; Keep the selected entry visible when reopening a list after removing items.
; CANCEL is entry wListCount, and the cursor can reach three rows.
ClampListMenuPosition::
	ld hl, wListScrollOffset
	ld a, [wCurrentMenuItem]
	add [hl]
	jr nc, .indexInRange
	ld a, $ff
.indexInRange
	ld b, a
	ld a, [wListCount]
	cp b
	jr nc, .haveIndex
	ld b, a ; selection past the end lands on CANCEL
.haveIndex
	sub 2
	jr nc, .haveLastPage
	xor a
.haveLastPage
	cp [hl]
	jr nc, .havePage
	ld [hl], a
.havePage
	ld a, b
	sub [hl]
	cp 3
	jr c, .haveRow
	ld a, 2
.haveRow
	ld [wCurrentMenuItem], a
	ld [wLastMenuItem], a
	ret
