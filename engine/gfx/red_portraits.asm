DrawRedTitlePortrait::
	hlcoord 5, 10
	jr DrawRedPortrait

DrawRedDexPortrait::
	ld a, 1
	ld [wSpriteFlipped], a
	hlcoord 1, 1
	jr DrawRedPortrait

DrawRedEnemyPortrait::
	hlcoord 12, 0
DrawRedPortrait:
	push hl
	call LoadRedFrontPic
	pop hl
	xor a
	ldh [hStartTileID], a
	predef CopyUncompressedPicToTilemap
	xor a
	ld [wSpriteFlipped], a
	ret

LoadRedFrontPic::
	ld de, vFrontPic
	ld c, 0
	call LoadRedPortrait
	ret c
	jp LoadMonFrontSprite ; special pictures still use the Legacy header

LoadRedBackPic::
	ld de, vBackPic
	ld c, 2
	; fall through

; wcf91 = internal species ID, C = offset of its front or back pointer,
; DE = VRAM destination. Carry means a species portrait was loaded.
LoadRedPortrait:
	ld a, [wcf91]
	dec a
	cp NUM_POKEMON_INDEXES
	ret nc
	push de
	ld e, a
	ld d, 0
	ld hl, PokedexOrder
	add hl, de
	ld a, BANK(PokedexOrder)
	call GetFarByte
	pop de
	dec a
	cp NUM_POKEMON
	ret nc ; empty internal species ID

	push de
	ld e, c
	ld d, 0
	ld hl, RedPortraitPointers
	ld bc, 5
	call AddNTimes
	ld a, [hli] ; bank shared by the two pictures
	add hl, de
	ld e, [hl]
	inc hl
	ld d, [hl]
	ld h, d
	ld l, e
	push af
	call GetFarByte ; the .pic header contains its native tile dimensions
	ld c, a
	pop af
	push bc
	call UncompressSpriteFromDE
	pop bc
	pop de
	ld a, c
	call LoadUncompressedSpriteData
	scf
	ret
