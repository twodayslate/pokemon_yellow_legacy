EmotionBubble:
	ld a, [wWhichEmotionBubble]
	and $f
	swap a
	ld c, a
	ld b, 0
	ld hl, EmotionBubbles
	add hl, bc ; each emotion bubble is 16 bytes, so calculate the offset directly instead of with a pointer table
	add hl, bc
	add hl, bc
	add hl, bc
	ld e, l
	ld d, h
	ld hl, vChars1 tile $78
	lb bc, BANK(EmotionBubbles), 4
	call CopyVideoData
	ld a, [wUpdateSpritesEnabled]
	push af
	ld a, $ff
	ld [wUpdateSpritesEnabled], a
	ld a, [wd736]
	bit 6, a ; are the last 4 OAM entries reserved for a shadow or fishing rod?
	ld hl, wShadowOAMSprite35Attributes
	ld de, wShadowOAMSprite39Attributes
	jr z, .next
	ld hl, wShadowOAMSprite31Attributes
	ld de, wShadowOAMSprite35Attributes

; Copy OAM data 16 bytes forward to make room for emotion bubble OAM data at the
; start of the OAM buffer.
.next
	ld bc, $90
.loop
	ld a, [hl]
	ld [de], a
	dec hl
	dec de
	dec bc
	ld a, c
	or b
	jr nz, .loop

	call GetEmotionBubbleOAM
; get the screen coordinates of the sprite the bubble is to be displayed above
	ld hl, wSpritePlayerStateData1YPixels
	ld a, [wEmotionBubbleSpriteIndex]
	swap a
	ld c, a
	ld b, 0
	add hl, bc
	ld a, [hli]
	ld b, a
	inc hl
	ld a, [hl]
	add $8
	ld c, a

	xor a
	call WriteOAMBlock
	ld c, 60
	call DelayFrames
	pop af
	ld [wUpdateSpritesEnabled], a
	call DelayFrame
	call UpdateSprites
	ret


GetEmotionBubbleOAM:
	ld de, EmotionBubblesOAM
	ldh a, [hFieldOBJColorsActive]
	and a
	ret z
	ld a, [wWhichEmotionBubble]
	and $f
	cp EXCLAMATION_BUBBLE
	ret nz

	; Unassigned field slots already contain the alert palette. Skip the
	; player (slot 0) and follower (slot 7). All trainer maps have room.
	ld hl, wSprite02StateData2FieldPaletteID
	ld bc, SPRITESTATEDATA2_LENGTH
	ld e, 1
.find
	ld a, [hl]
	cp $ff
	jr z, .found
	add hl, bc
	inc e
	ld a, e
	cp FIELD_FOLLOWER_SLOT
	jr nz, .find
	ld de, EmotionBubblesOAM
	ret
.found
	ld a, e
	add a
	add a
	add a
	ld e, a
	ld d, 0
	ld hl, EmotionBubblesOAM
	add hl, de
	ld d, h
	ld e, l
	ret

EmotionBubblesOAM:
	FOR slot, FIELD_FOLLOWER_SLOT
		db $f8, slot, $f9, slot, $fa, slot, $fb, slot
	ENDR

EmotionBubbles:
ShockEmote:    INCBIN "gfx/emotes/shock.2bpp"
QuestionEmote: INCBIN "gfx/emotes/question.2bpp"
HappyEmote:    INCBIN "gfx/emotes/happy.2bpp"
SkullEmote:    INCBIN "gfx/emotes/skull.2bpp"
HeartEmote:    INCBIN "gfx/emotes/heart.2bpp"
BoltEmote:     INCBIN "gfx/emotes/bolt.2bpp"
ZzzEmote:      INCBIN "gfx/emotes/zzz.2bpp"
FishEmote:     INCBIN "gfx/emotes/fish.2bpp"
