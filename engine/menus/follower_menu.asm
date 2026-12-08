ChoosePartyFollower:
	hlcoord 7, 8
	lb bc, 7, 11
	call TextBoxBorder
	hlcoord 9, 9
	ld de, .choices
	call PlaceString
	ld hl, wTopMenuItemY
	ld a, 9
	ld [hli], a
	ld a, 8
	ld [hli], a
	xor a
	ld [hli], a ; current menu item
	inc hl
	ld a, 3
	ld [hli], a ; max menu item
	ld a, A_BUTTON | B_BUTTON
	ld [hli], a
	xor a
	ld [hl], a
	call HandleMenuInput
	bit BIT_B_BUTTON, a
	scf
	ret nz
	ld a, [wCurrentMenuItem]
	cp 3
	ccf
	ret c ; CANCEL
	and a
	jr z, .selected
	dec a
	ld a, FOLLOWER_AUTO
	jr z, .save
	ld a, FOLLOWER_NONE
	jr .save
.selected
	ld a, [wWhichPokemon]
	inc a
.save
	ld [wPreferredFollowerSlot], a
	and a
	ret
.choices
	db "THIS MON"
	next "AUTO"
	next "NONE"
	next "CANCEL@"
