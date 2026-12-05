; A reusable field tool must have its own overworld UseItem action.
IsRegisterableTool::
	ld a, [wcf91]
	ld hl, .tools
	ld de, 1
	jp IsInArray
.tools
	db BICYCLE, OLD_ROD, GOOD_ROD, SUPER_ROD, ITEMFINDER, TOWN_MAP, POKE_FLUTE, COIN_CASE
	db -1

DrawToolActions::
	hlcoord 7, 8
	lb bc, 8, 11
	call TextBoxBorder
	hlcoord 9, 9
	ld de, .actions
	call PlaceString
	call ToolIsRegistered
	hlcoord 9, 15
	ld de, .register
	jr nz, .label
	ld de, .unset
.label
	call PlaceString
	ld hl, wTopMenuItemY
	ld a, 9
	ld [hli], a
	dec a
	ld [hli], a
	xor a
	ld [hli], a
	inc hl
	ld a, 3
	ld [hli], a
	ld a, A_BUTTON | B_BUTTON
	ld [hli], a
	xor a
	ld [hl], a
	ret
.actions db "USE"
	next "INFO"
	next "TOSS@"
.register db "REGISTER@"
.unset db "UNREGISTER@"

ToolIsRegistered:
	ld a, [wRegisteredToolCheck]
	cpl
	ld hl, wRegisteredTool
	cp [hl]
	ret nz
	ld a, [wcf91]
	cp [hl]
	ret

ToggleRegisteredTool::
	call ToolIsRegistered
	ld a, [wcf91]
	ld hl, .set
	jr nz, .save
	xor a
	ld hl, .cleared
.save
	ld [wRegisteredTool], a
	cpl
	ld [wRegisteredToolCheck], a
	jp PrintText
.set
	text "Registered!"
	line "Press SELECT in"
	cont "the field to use."
	prompt
.cleared
	text "Shortcut cleared."
	prompt

UseRegisteredTool::
	ld a, [wRegisteredTool]
	ld [wcf91], a
	call ToolIsRegistered
	jr nz, .hint
	call IsRegisterableTool
	jr nc, .hint
	ld a, [wRegisteredTool]
	ld b, a
	call IsItemInBag
	jr z, .missing
	ld a, [wRegisteredTool]
	ld [wd11e], a
	ld [wcf91], a
	call GetItemName
	call CopyToStringBuffer
	xor a
	ld [wPseudoItemID], a
	ld a, [wRegisteredTool]
	cp BICYCLE
	jr nz, .use
	ld hl, wd732
	bit 5, [hl]
	jr z, .use
	ld hl, .cycling
	jp PrintText
.use
	jp UseItem
.hint
	ld hl, .hintText
	jp PrintText
.missing
	ld hl, .missingText
	jp PrintText
.cycling
	text_far _CannotGetOffHereText
	text_end
.hintText
	text "Choose REGISTER on"
	line "a tool in ITEM."
	prompt
.missingText
	text "The registered"
	line "tool isn't in"
	cont "your bag."
	prompt

FieldToolFromOverworld::
	call IsPlayerCharacterBeingControlledByGame
	ret nz
	ld a, [wLinkState]
	and a
	ret nz
	ld a, [wFlags_0xcd60]
	and %00000101 ; same field-input locks as the Start menu
	ret nz
	predef GetTileAndCoordsInFrontOfPlayer ; rods use the tile currently faced
	ldh a, [hLoadedROMBank]
	push af ; CloseTextDisplay restores this bank before returning to Bankswitch.
	ld a, $ff
	ldh [hSpriteIndexOrTextID], a
	farcall DisplayTextIDInit
	call UseRegisteredTool
	jp CloseStartMenu
