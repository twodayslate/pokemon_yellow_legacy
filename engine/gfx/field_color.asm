; This function redraws a BG row of height 2 or a BG column of width 2.
; One of its main uses is redrawing the row or column that will be exposed upon
; scrolling the BG when the player takes a step. Redrawing only the exposed
; row or column is more efficient than redrawing the entire screen.
; However, this function is also called repeatedly to redraw the whole screen
; when necessary. It is also used in trade animation and elevator code.
RedrawRowOrColumn::
	ldh a, [hRedrawRowOrColumnMode]
	and a
	ret z
	ld b, a
	xor a
	ldh [hRedrawRowOrColumnMode], a
	dec b
	jr nz, .redrawRow
.redrawColumn
	ld hl, wRedrawRowOrColumnSrcTiles
	ldh a, [hRedrawRowOrColumnDest]
	ld e, a
	ldh a, [hRedrawRowOrColumnDest + 1]
	ld d, a
	ld c, SCREEN_HEIGHT
.loop1
	ld a, [hli]
	ld [de], a
	inc de
	ld a, [hli]
	ld [de], a
	ld a, BG_MAP_WIDTH - 1
	add e
	ld e, a
	jr nc, .noCarry
	inc d
.noCarry
; the following 4 lines wrap us from bottom to top if necessary
	ld a, d
	and $3
	or $98
	ld d, a
	dec c
	jr nz, .loop1
	xor a
	ldh [hRedrawRowOrColumnMode], a
	ret
.redrawRow
	ld hl, wRedrawRowOrColumnSrcTiles
	ldh a, [hRedrawRowOrColumnDest]
	ld e, a
	ldh a, [hRedrawRowOrColumnDest + 1]
	ld d, a
	push de
	call .DrawHalf ; draw upper half
	pop de
	ld a, BG_MAP_WIDTH ; width of VRAM background map
	add e
	ld e, a
	; fall through and draw lower half

.DrawHalf
	ld c, SCREEN_WIDTH / 2
.loop2
	ld a, [hli]
	ld [de], a
	inc de
	ld a, [hli]
	ld [de], a
	ld a, e
	inc a
; the following 6 lines wrap us from the right edge to the left edge if necessary
	and $1f
	ld b, a
	ld a, e
	and $e0
	or b
	ld e, a
	dec c
	jr nz, .loop2
	ret

; Late in VBlank, prepare attributes for the next six-row window update.
; wTileMap is fixed RAM. The temporary bank-2 buffer is never on the stack.
DEF FieldWindowStaging EQU $d000
ASSERT wTileMap + SCREEN_WIDTH * SCREEN_HEIGHT <= $d000
PrepareFieldWindowColors::
	xor a
	ldh [hColorTransferReady], a
	ldh a, [hAutoBGTransferEnabled]
	and a
	ret z
	ldh a, [hAutoBGTransferPortion]
	ld hl, wTileMap
	and a
	jr z, .source
	ld hl, wTileMap + 6 * SCREEN_WIDTH
	dec a
	jr z, .source
	ld hl, wTileMap + 12 * SCREEN_WIDTH
.source
	ld de, FieldWindowStaging
	ldh a, [hMapColorPage]
	ld b, a
	ld a, 2
	ldh [rSVBK], a
.row
	REPT SCREEN_WIDTH
		ld a, [hli]
		ld c, a
		ld a, [bc]
		ld [de], a
		inc e
	ENDR
	ld a, BG_MAP_WIDTH - SCREEN_WIDTH
	add e
	ld e, a
	cp 6 * BG_MAP_WIDTH
	jr nz, .row
	xor a
	ldh [rSVBK], a
	ldh a, [hAutoBGTransferPortion]
	inc a
	ldh [hColorTransferReady], a
	ret

; Connections retain the scrolling map and its attributes. Refresh palettes
; without rebuilding both planes when the attribute page is unchanged.
RefreshConnectedMapColors::
	ldh a, [hMapColorActive]
	and a
	jr z, LoadFieldColors
	ldh a, [hMapColorPage]
	push af
	call SelectFieldColorContext
	pop bc
	cp b
	jr nz, LoadFieldColors
	call UpdateFieldBGColors
	ld c, CONVERT_OBP0
	jp UpdateFieldOBJColors

LoadFieldColors:
	xor a
	ld [wPartyIconColorsActive], a
	ldh [hMapColorActive], a
	ldh [hColorTransferReady], a
	inc a
	ldh [hFieldOBJColorsActive], a
	call SelectFieldColorContext
	call UpdateFieldBGColors
	ld c, CONVERT_OBP0
	call UpdateFieldOBJColors
	; Palette screens overwrite attributes in both VRAM maps. Reconstruct
	; the scrolling map from the tile IDs actually present (including wrap).
	ld de, vBGMap0
	ldh a, [hMapColorPage]
	ld h, a
.map
	di
.read
	ldh a, [rSTAT]
	and 2
	jr nz, .read
	ld a, [de]
	ld l, a
	ld a, 1
	ldh [rVBK], a
.write
	ldh a, [rSTAT]
	and 2
	jr nz, .write
	ld a, [hl]
	ld [de], a
	xor a
	ldh [rVBK], a
	ei
	inc de
	ld a, d
	cp HIGH(vBGMap1 + BG_MAP_WIDTH * BG_MAP_HEIGHT)
	jr nz, .map
	ld a, 1
	ldh [hMapColorActive], a
	ret

SelectFieldColorContext:
	; Use the scene on screen for every step of a fade, through the next map load.
	ld a, [wCurMap]
	cp ROUTE_6
	jr nz, .roofMap
	ld a, [wYCoord]
	cp 2 ; the north entrance to the gate opens onto Saffron
	ld a, ROUTE_6
	jr nc, .roofMap
	ld a, SAFFRON_CITY
.roofMap
	ldh [hFieldRoofMap], a
	ld a, [wCurMapTileset]
	ldh [hFieldTileset], a
	ld e, a
	ld d, 0
	ld hl, FieldAttributePages
	add hl, de
	ld a, [wCurMap]
	cp CELADON_MART_ROOF
	ld a, HIGH(CeladonMartRoofPalMap)
	jr z, .page
	ld a, [wCurMap]
	cp CELADON_MART_1F
	ld a, HIGH(CeladonMart1FPalMap)
	jr z, .page
	ld a, [hl]
.page
	ldh [hMapColorPage], a
	ret

; Draw attributes into the same toroidal map cells as RedrawRowOrColumn.
; Work in the main loop so scrolling does not extend the OAM DMA deadline.
ColorFieldStrip::
	push de
	ldh a, [hRedrawRowOrColumnDest]
	ld e, a
	ldh a, [hRedrawRowOrColumnDest + 1]
	ld d, a
	ldh a, [hMapColorPage]
	ld b, a
	ld hl, wRedrawRowOrColumnSrcTiles
	ld a, c
	cp REDRAW_COL
	jr z, .column
	push de
	call .row
	pop de
	call .nextRow
	call .row
	pop de
	ret
.column
	ld a, SCREEN_HEIGHT
.loopCol
	push af
	push de
	call WriteFieldTileColor
	inc e
	call WriteFieldTileColor
	pop de
	call .nextRow
	pop af
	dec a
	jr nz, .loopCol
	pop de
	ret
.row
	ld a, SCREEN_WIDTH
.loopRow
	push af
	call WriteFieldTileColor
	ld a, e
	inc a
	xor e
	and $1f
	xor e
	ld e, a
	pop af
	dec a
	jr nz, .loopRow
	ret
.nextRow
	ld a, BG_MAP_WIDTH
	add e
	ld e, a
	ret nc
	inc d
	ld a, d
	and 3
	or HIGH(vBGMap0)
	ld d, a
	ret
ColorExplicitWindow::
	; The window opens on top of the scrolling map for signs, NPCs and Start.
	; Install the current view's attributes before Legacy reveals the window.
	ld d, c
	ld e, 0
	ld hl, wTileMap
	ldh a, [hMapColorPage]
	ld b, a
	ld a, SCREEN_HEIGHT
.row
	push af
	ld a, SCREEN_WIDTH
.column
	push af
	call WriteFieldTileColor
	inc de
	pop af
	dec a
	jr nz, .column
	ld a, BG_MAP_WIDTH - SCREEN_WIDTH
	add e
	ld e, a
	jr nc, .next
	inc d
.next
	pop af
	dec a
	jr nz, .row
	ret

WriteFieldTileColor:
	ld a, [hli]
	ld c, a
	di
	ld a, 1
	ldh [rVBK], a
.wait
	ldh a, [rSTAT]
	and 2
	jr nz, .wait
	ld a, [bc]
	ld [de], a
	xor a
	ldh [rVBK], a
	ei
	ret

UpdateFieldBGColors:
	ldh a, [rBGP]
	ld [wLastBGP], a
	ldh a, [hFieldTileset]
	add a
	ld e, a
	ld d, 0
	ld hl, MapPaletteSets
	add hl, de
	ld a, [hli]
	ld h, [hl]
	ld l, a
	ld a, $80
	ldh [rBGPI], a
	ld c, LOW(rBGPD)
	ld b, 8
.loop
	ld a, [hli]
	push hl
	push bc
	ld l, a
	ld h, 0
	add hl, hl
	add hl, hl
	add hl, hl
	ld de, MapPalettes
	add hl, de
	ld a, b
	cp 2 ; slot 6 holds roofs on outdoor maps
	jr nz, .palette
	ldh a, [hFieldTileset]
	and a
	jr z, .roof
	cp PLATEAU
	jr nz, .palette
.roof
	ldh a, [hFieldRoofMap]
	cp FIRST_INDOOR_MAP
	jr nc, .palette
	add a
	ld e, a
	ld d, 0
	ld hl, RoofPalettes
	add hl, de
	ld a, [hli]
	ld h, [hl]
	ld l, a
.palette
	ld a, [wLastBGP]
	call WriteFieldPalette
	pop bc
	pop hl
	dec b
	jr nz, .loop
	ret

; All eight OBJ palette numbers are used by picture ID. Map the original
; fades through OBP0. OBP1 still tracks its legacy register for other screens.
UpdateFieldOBJColors:
	ld a, c
	cp CONVERT_OBP1
	jr nz, .objects
	ldh a, [rOBP1]
	ld [wLastOBP1], a
	ret
.objects
	ldh a, [rOBP0]
	ld [wLastOBP0], a
	ld a, $80
	ldh [rOBPI], a
	ld hl, wSprite01StateData2FieldPaletteID
	ld c, LOW(rOBPD)
	ld b, 8
.loop
	ld a, [hl]
	ld de, SPRITESTATEDATA2_LENGTH
	add hl, de
	push hl
	push bc
	ld e, a
	ld a, b
	cp 1 ; the last slot belongs to the walking follower
	jr nz, .fieldPalette
	ld a, [wFollowerDex]
	and a
	jr z, .fieldPalette
	call GetCurrentFollowerColors
	jr .write
.fieldPalette
	ld a, e
	cp FIELD_MON_PINK + 1
	jr c, .valid
	ld hl, FieldAlertColors
	jr .write
.valid
	add a
	add a
	add a
	ld e, a
	ld d, 0
	ld hl, FieldSpriteColors
	add hl, de
.write
	call WriteSpeciesOBJPalette
	pop bc
	pop hl
	dec b
	jr nz, .loop
	ret

WriteHealingMachineColors::
	ld a, $80 | (HEAL_MACHINE_OBJ_PAL * 8)
	ldh [rOBPI], a
	ld c, LOW(rOBPD)
	ld hl, FieldSpriteColors ; the machine uses Red Full Color's red palette
	ldh a, [rOBP1]
	cp $e0 ; Yellow's resting phase
	ld a, %11100100
	jr z, .write
	ld a, %10010000 ; lit phase
.write
	jp WriteFieldPalette

GetCurrentFollowerColors:
	ld a, [wFollowerShiny]
	cp 1
	ld a, [wFollowerDex]
	jp GetFollowerColors

UpdatePartyIconColors::
	ld a, c
	cp CONVERT_OBP1
	jr nz, .icons
	ldh a, [rOBP1]
	ld [wLastOBP1], a
	ret
.icons
	ldh a, [rOBP0]
	ld [wLastOBP0], a
	ld a, $80
	ldh [rOBPI], a
	ld a, [wPartyCount]
	and a
	ret z
	cp PARTY_LENGTH + 1
	ret nc
	ld b, a
	ld hl, wPartyIconDex
	ld c, LOW(rOBPD)
.loop
	ld a, [hli]
	push hl
	push bc
	and a
	ld hl, FieldSpriteColors ; blank icon for an unused internal species ID
	jr z, .write
	ld e, a ; preserve dex while looking up this party member
	ld a, [wPartyCount]
	sub b ; party slot corresponding to this icon
	ld hl, wPartyMon1DVs
	ld bc, wPartyMon2 - wPartyMon1
	call AddNTimes
	call IsShinyDVs
	ld a, e
	call GetFollowerColors
	ld c, LOW(rOBPD)
.write
	call WriteSpeciesOBJPalette
	pop bc
	pop hl
	dec b
	jr nz, .loop
	ret

GetFollowerColors:
	; A = dex, Z selects the shiny walking palette.
	ld de, FollowerColors
	jr nz, .gotTable
	ld de, ShinyFollowerColors
.gotTable
	dec a
	ld l, a
	ld h, 0
	add hl, hl
	add hl, hl
	add hl, hl
	add hl, de
	ret

WriteSpeciesOBJPalette:
	ldh a, [rOBP0]
	cp %11010000 ; normal field and party OBP0
	jr nz, WriteFieldPalette
	ld a, %11100100
	; fall through
; HL = four BGR555 colors, A = DMG shade mapping, C = color data port.
WriteFieldPalette:
	; A fully faded frame must have one color across all BG and OBJ palettes.
	and a
	jr nz, .checkBlack
	ld hl, .white
	jr .mapped
.checkBlack
	cp $ff
	jr nz, .mapped
	ld hl, .black
	xor a
.mapped
	ld d, h
	ld e, l
	ld b, a
	FOR shade, 4
		ld a, b
		and 3
		add a
		add e
		ld l, a
		ld a, d
		adc 0
		ld h, a
		di
.wait{d:shade}
		ldh a, [rSTAT]
		and 2
		jr nz, .wait{d:shade}
		ld a, [hli]
		ldh [c], a
		ld a, [hl]
		ldh [c], a
		ei
		rrc b
		rrc b
	ENDR
	ret
.white
	RGB 31,31,31
.black
	RGB 0,0,0

FieldAlertColors:
	; Red Full Color's emotion bubble palette.
	RGB 31,31,31, 31,31,31, 13,13,13, 0,0,0

FieldSpriteColors:
	; Red Full Color's daytime, indoor and cave clothing palettes.
	RGB 27,31,27, 31,19,10, 31,7,1, 0,0,0
	RGB 27,31,27, 31,19,10, 10,9,31, 0,0,0
	RGB 27,31,27, 31,19,10, 7,23,3, 0,0,0
	RGB 27,31,27, 31,19,10, 15,10,3, 0,0,0
	RGB 27,31,27, 31,19,10, 18,4,18, 0,0,0
	; Map Pokémon and props retain their own colors.
	RGB 31,31,31, 31,23,16, 27,6,5, 3,3,4 ; red
	RGB 31,31,31, 31,23,16, 7,12,26, 3,3,4 ; blue
	RGB 31,31,31, 24,30,15, 6,19,7, 3,4,3 ; green
	RGB 31,31,31, 30,22,13, 17,11,6, 4,3,2 ; brown
	RGB 31,31,31, 30,22,24, 17,8,23, 4,3,5 ; purple
	RGB 31,31,31, 31,31,27, 16,17,18, 3,3,4 ; grey
	RGB 31,31,31, 31,29,6, 28,16,3, 5,4,2 ; Pikachu
	RGB 31,31,31, 31,24,25, 26,10,15, 5,3,4 ; pink

; VBlank, before Legacy's matching six-row tile transfer. Staging lives in
; CGB WRAM bank 2. The stack is in bank 1, so keep the bank switch leaf-only.
TransferFieldWindowColors::
	ldh a, [hAutoBGTransferEnabled]
	and a
	ret z
	ldh a, [hColorTransferReady]
	ld b, a
	ldh a, [hAutoBGTransferPortion]
	inc a
	cp b
	ret nz
	dec a
	ld hl, .offsets
	add l
	ld l, a
	jr nc, .offset
	inc h
.offset
	ld a, [hl]
	ld b, a
	ldh a, [hAutoBGTransferDest]
	add b
	ldh [rHDMA4], a
	ldh a, [hAutoBGTransferDest + 1]
	adc 0
	ld c, a
	ldh a, [hAutoBGTransferPortion]
	cp 2
	ld a, c
	jr nz, .destination
	inc a
.destination
	ldh [rHDMA3], a
	ld a, HIGH(FieldWindowStaging)
	ldh [rHDMA1], a
	xor a
	ldh [rHDMA2], a
	inc a
	ldh [rVBK], a
	inc a
	ldh [rSVBK], a
	ld a, 6 * BG_MAP_WIDTH / 16 - 1
	ldh [rHDMA5], a
	xor a
	ldh [rSVBK], a
	ldh [rVBK], a
	ret
.offsets
	db 0, $c0, $80
