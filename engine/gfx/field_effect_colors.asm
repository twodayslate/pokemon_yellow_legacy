; Field animations freeze normal OAM updates and own four consecutive sprites.
; Prefer a palette unused on the entire map. On maps such as Fuchsia, the
; offscreen objects can account for all six NPC slots, so check visible OAM.
; E = low address of the first effect attribute. Return its slot, or zero
; on DMG or if all six slots are visible. Never recolor another object.
AssignFieldEffectSlot:
	ldh a, [hFieldOBJColorsActive]
	and a
	ret z
	ld c, 1
	ld hl, wSprite02StateData2FieldPaletteID
	ld b, SPRITESTATEDATA2_LENGTH
.map
	ld a, [hl]
	cp $ff
	jr z, .assign
	ld a, b
	add l
	ld l, a
	inc c
	ld a, c
	cp FIELD_FOLLOWER_SLOT
	jr c, .map
	ld c, 1
.candidate
	ld hl, wShadowOAM
.sprite
	ld a, [hli] ; Y
	and a
	jr z, .next
	cp SCREEN_HEIGHT_PX + 16
	jr nc, .next
	ld a, [hl] ; X
	and a
	jr z, .next
	cp SCREEN_WIDTH_PX + 8
	jr nc, .next
	inc l
	inc l
	ld a, [hl]
	and OAM_PALETTE
	cp c
	jr z, .inUse
	dec l
	dec l
.next
	inc l
	inc l
	inc l
	ld a, l
	cp LOW(wShadowOAMEnd)
	jr nz, .sprite
	jr .assign
.inUse
	inc c
	ld a, c
	cp FIELD_FOLLOWER_SLOT
	jr c, .candidate
	xor a
	ret
.assign
	ld h, HIGH(wShadowOAM)
	ld l, e
	ld b, 4
.attributes
	ld a, [hl]
	and $ff ^ OAM_PALETTE
	or c
	ld [hl], a
	ld a, 4
	add l
	ld l, a
	dec b
	jr nz, .attributes
	ld a, c
	and a
	ret

ColorEmotionBubble::
	ld e, LOW(wShadowOAMSprite00Attributes)
	call AssignFieldEffectSlot
	ret z
	ld hl, FieldAlertColors
	jr WriteStaticFieldEffectColors

ColorDockSmoke::
	ld e, LOW(wShadowOAMSprite04Attributes)
	call AssignFieldEffectSlot
	ret z
	ld hl, FieldSpriteColors + FIELD_CLOTHES_BROWN * PALETTE_SIZE
WriteStaticFieldEffectColors:
	call SelectFieldEffectPalette
	jp WriteSpeciesOBJPalette

ColorCutOrDustOAM::
	ld e, LOW(wShadowOAMSprite36Attributes)
	call AssignFieldEffectSlot
	ret z
	; fall through
WriteCutOrDustColors::
	ldh a, [hFieldOBJColorsActive]
	and a
	ret z
	ld a, [wShadowOAMSprite36Attributes]
	and OAM_PALETTE
	ret z
	call SelectFieldEffectPalette
	ld hl, MapPalettes + OUTDOOR_GREEN * PALETTE_SIZE
	ld a, [wWhichAnimationOffsets]
	and a
	jr z, .write
	ld hl, MapPalettes + OUTDOOR_BROWN * PALETTE_SIZE
	ldh a, [hFieldTileset]
	cp CAVERN
	jr nz, .write
	ld hl, MapPalettes + CAVE_BROWN * PALETTE_SIZE
.write
	ldh a, [rOBP1]
	jp WriteFieldPalette

SelectFieldEffectPalette:
	add a
	add a
	add a
	or $80
	ldh [rOBPI], a
	ld c, LOW(rOBPD)
	ret

; E = low address of the first effect sprite. Retire the four sprites in
; hardware OAM before returning their palette to the ordinary field renderer.
EndFieldEffectColors::
	ldh a, [hFieldOBJColorsActive]
	and a
	ret z
	ld h, HIGH(wShadowOAM)
	ld l, e
	ld de, 4
	ld b, 4
.hide
	ld [hl], 0
	add hl, de
	dec b
	jr nz, .hide
	call DelayFrame
	ld c, CONVERT_OBP0
	jp UpdateFieldOBJColors

; The dock script covers the scrolling background with the window during
; this update. Keep each tile and attribute together and bank 0 active for IRQs.
DrawDockWater::
	hlbgcoord 0, 10
	ld c, 6 * BG_MAP_WIDTH
.tile
	di
.wait
	ldh a, [rSTAT]
	and 2
	jr nz, .wait
	ld a, 1
	ldh [rVBK], a
	ld [hl], FIELD_WATER
	xor a
	ldh [rVBK], a
	ld [hl], $14
	ei
	inc hl
	dec c
	jr nz, .tile
	ret
