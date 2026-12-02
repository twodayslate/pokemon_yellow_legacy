; Carry is set only when the player chooses SAVE. The caller owns the save
; context (title screen, active adventure or link session).
DisplayOptionMenu_:
	ld a, [wOptions]
	ld [wPendingOptions], a
	ld a, [wPrinterSettings]
	ld [wPendingPrinterSettings], a
	ldh a, [hIntroStyle]
	ld [wPendingIntroStyle], a
	call InitOptionsMenu
.optionMenuLoop
	call JoypadLowSensitivity
	ldh a, [hJoy5]
	and START | B_BUTTON
	jr nz, .cancel
	call OptionsControl
	jr c, .dpadDelay
	ld a, [wOptionsCursorLocation]
	cp OPTIONS_SAVE
	jr c, .edit
	ldh a, [hJoy5]
	and A_BUTTON
	jr z, .dpadDelay
	ld a, [wOptionsCursorLocation]
	cp OPTIONS_CANCEL ; carry only on SAVE
	ret
.edit
	call GetOptionPointer
.dpadDelay
	call OptionsMenu_UpdateCursorPosition
	call DelayFrame
	call DelayFrame
	call DelayFrame
	jr .optionMenuLoop
.cancel
	and a
	ret

GetOptionPointer:
	ld a, [wOptionsCursorLocation]
	ld e, a
	ld d, $0
	ld hl, OptionMenuJumpTable
	add hl, de
	add hl, de
	ld a, [hli]
	ld h, [hl]
	ld l, a
	jp hl ; jump to the function for the current highlighted option

OptionMenuJumpTable:
	dw OptionsMenu_TextSpeed
	dw OptionsMenu_BattleAnimations
	dw OptionsMenu_BattleStyle
	dw OptionsMenu_SpeakerSettings
	dw OptionsMenu_GBPrinterBrightness
	dw OptionsMenu_IntroStyle
DEF OPTIONS_SAVE EQU (@ - OptionMenuJumpTable) / 2
DEF OPTIONS_CANCEL EQU OPTIONS_SAVE + 1

OptionsMenu_TextSpeed:
	call GetTextSpeed
	ldh a, [hJoy5]
	bit 4, a ; right
	jr nz, .pressedRight
	bit 5, a
	jr nz, .pressedLeft
	jr .nonePressed
.pressedRight
	ld a, c
	cp $2
	jr c, .increase
	ld c, $ff
.increase
	inc c
	ld a, e
	jr .save
.pressedLeft
	ld a, c
	and a
	jr nz, .decrease
	ld c, $3
.decrease
	dec c
	ld a, d
.save
	ld b, a
	ld a, [wPendingOptions]
	and $f0
	or b
	ld [wPendingOptions], a
.nonePressed
	ld b, $0
	ld hl, TextSpeedStringsPointerTable
	add hl, bc
	add hl, bc
	ld e, [hl]
	inc hl
	ld d, [hl]
	hlcoord 14, 2
	call PlaceString
	and a
	ret

TextSpeedStringsPointerTable:
	dw FastText
	dw MidText
	dw SlowText

FastText:
	db "FAST@"
MidText:
	db "MID @"
SlowText:
	db "SLOW@"

GetTextSpeed:
	ld a, [wPendingOptions]
	and $f
	cp $5
	jr z, .slowTextOption
	cp $1
	jr z, .fastTextOption
; mid text option
	ld c, $1
	lb de, 1, 5
	ret
.slowTextOption
	ld c, $2
	lb de, 3, 1
	ret
.fastTextOption
	ld c, $0
	lb de, 5, 3
	ret

OptionsMenu_BattleAnimations:
	ldh a, [hJoy5]
	and D_RIGHT | D_LEFT
	jr nz, .asm_41d33
	ld a, [wPendingOptions]
	and $80 ; mask other bits
	jr .asm_41d3b
.asm_41d33
	ld a, [wPendingOptions]
	xor $80
	ld [wPendingOptions], a
.asm_41d3b
	ld bc, $0
	sla a
	rl c
	ld hl, AnimationOptionStringsPointerTable
	add hl, bc
	add hl, bc
	ld e, [hl]
	inc hl
	ld d, [hl]
	hlcoord 14, 4
	call PlaceString
	and a
	ret

AnimationOptionStringsPointerTable:
	dw AnimationOnText
	dw AnimationOffText

AnimationOnText:
	db "ON @"
AnimationOffText:
	db "OFF@"

OptionsMenu_BattleStyle:
	ldh a, [hJoy5]
	and D_LEFT | D_RIGHT
	jr nz, .asm_41d6b
	ld a, [wPendingOptions]
	and $40 ; mask other bits
	jr .asm_41d73
.asm_41d6b
	ld a, [wPendingOptions]
	xor $40
	ld [wPendingOptions], a
.asm_41d73
	ld bc, $0
	sla a
	sla a
	rl c
	ld hl, BattleStyleOptionStringsPointerTable
	add hl, bc
	add hl, bc
	ld e, [hl]
	inc hl
	ld d, [hl]
	hlcoord 14, 6
	call PlaceString
	and a
	ret

BattleStyleOptionStringsPointerTable:
	dw BattleStyleShiftText
	dw BattleStyleSetText

BattleStyleShiftText:
	db "SHIFT@"
BattleStyleSetText:
	db "SET  @"

OptionsMenu_SpeakerSettings:
	ld a, [wPendingOptions]
	and $30
	swap a
	ld c, a
	ldh a, [hJoy5]
	bit 4, a
	jr nz, .pressedRight
	bit 5, a
	jr nz, .pressedLeft
	jr .asm_41dca
.pressedRight
	ld a, c
	inc a
	and $3
	jr .asm_41dba
.pressedLeft
	ld a, c
	dec a
	and $3
.asm_41dba
	ld c, a
	swap a
	ld b, a
	ld a, [wPendingOptions]
	and $cf
	or b
	ld [wPendingOptions], a
.asm_41dca
	ld b, $0
	ld hl, SpeakerOptionStringsPointerTable
	add hl, bc
	add hl, bc
	ld e, [hl]
	inc hl
	ld d, [hl]
	hlcoord 8, 8
	call PlaceString
	and a
	ret

SpeakerOptionStringsPointerTable:
	dw MonoSoundText
	dw Earphone1SoundText
	dw Earphone2SoundText
	dw Earphone3SoundText

MonoSoundText:
	db "MONO     @"
Earphone1SoundText:
	db "EARPHONE1@"
Earphone2SoundText:
	db "EARPHONE2@"
Earphone3SoundText:
	db "EARPHONE3@"

OptionsMenu_GBPrinterBrightness:
	call Func_41e7b
	ldh a, [hJoy5]
	bit 4, a
	jr nz, .pressedRight
	bit 5, a
	jr nz, .pressedLeft
	jr .asm_41e32
.pressedRight
	ld a, c
	cp $4
	jr c, .asm_41e22
	ld c, $ff
.asm_41e22
	inc c
	ld a, e
	jr .asm_41e2e
.pressedLeft
	ld a, c
	and a
	jr nz, .asm_41e2c
	ld c, $5
.asm_41e2c
	dec c
	ld a, d
.asm_41e2e
	ld b, a
	ld [wPendingPrinterSettings], a
.asm_41e32
	ld b, $0
	ld hl, GBPrinterOptionStringsPointerTable
	add hl, bc
	add hl, bc
	ld e, [hl]
	inc hl
	ld d, [hl]
	hlcoord 8, 10
	call PlaceString
	and a
	ret

GBPrinterOptionStringsPointerTable:
	dw LightestPrintText
	dw LighterPrintText
	dw NormalPrintText
	dw DarkerPrintText
	dw DarkestPrintText

LightestPrintText:
	db "LIGHTEST@"
LighterPrintText:
	db "LIGHTER @"
NormalPrintText:
	db "NORMAL  @"
DarkerPrintText:
	db "DARKER  @"
DarkestPrintText:
	db "DARKEST @"

Func_41e7b:
	ld a, [wPendingPrinterSettings]
	and a
	jr z, .asm_41e93
	cp $20
	jr z, .asm_41e99
	cp $60
	jr z, .asm_41e9f
	cp $7f
	jr z, .asm_41ea5
	ld c, $2
	lb de, $20, $60
	ret
.asm_41e93
	ld c, $0
	lb de, $7f, $20
	ret
.asm_41e99
	ld c, $1
	lb de, $0, $40
	ret
.asm_41e9f
	ld c, $3
	lb de, $40, $7f
	ret
.asm_41ea5
	ld c, $4
	lb de, $60, $0
	ret

OptionsMenu_IntroStyle:
	ldh a, [hJoy5]
	and D_RIGHT | D_LEFT
	jr z, .display
	bit 4, a
	ld a, [wPendingIntroStyle]
	jr nz, .forward
	add 2
	jr .wrap
.forward
	inc a
.wrap
	cp 3
	jr c, .save
	sub 3
.save
	ld [wPendingIntroStyle], a
.display
	ld a, [wPendingIntroStyle]
	ld c, a
	ld b, 0
	ld hl, .names
	add hl, bc
	add hl, bc
	ld a, [hli]
	ld d, [hl]
	ld e, a
	hlcoord 9, 12
	call PlaceString
	and a
	ret
.names
	dw .yellow, .red, .blue
.yellow db "YELLOW@"
.red    db "RED   @"
.blue   db "BLUE  @"

OptionsControl:
	ld hl, wOptionsCursorLocation
	ldh a, [hJoy5]
	bit BIT_D_DOWN, a
	jr nz, .down
	bit BIT_D_UP, a
	jr nz, .up
	and D_LEFT | D_RIGHT
	ret z
	ld a, [hl]
	cp OPTIONS_SAVE
	ccf
	ret nc ; a setting handles its own left/right input
	ldh a, [hJoy5]
	bit BIT_D_LEFT, a
	ld [hl], OPTIONS_SAVE
	jr nz, .moved
	ld [hl], OPTIONS_CANCEL
	jr .moved
.down
	ld a, [hl]
	cp OPTIONS_SAVE
	jr nc, .first
	inc [hl]
	jr .moved
.first
	ld [hl], 0
	jr .moved
.up
	ld a, [hl]
	and a
	jr z, .wrap
	cp OPTIONS_SAVE
	jr c, .previous
	ld [hl], OPTIONS_SAVE - 1
	jr .moved
.previous
	dec [hl]
	jr .moved
.wrap
	ld [hl], OPTIONS_SAVE
.moved
	scf
	ret

OptionsMenu_UpdateCursorPosition:
	hlcoord 1, 2
	ld de, SCREEN_WIDTH * 2
	ld c, OPTIONS_SAVE
.clear
	ld [hl], " "
	add hl, de
	dec c
	jr nz, .clear
	ld a, " "
	ldcoord_a 1, 16
	ldcoord_a 10, 16
	ld a, [wOptionsCursorLocation]
	cp OPTIONS_SAVE
	hlcoord 1, 16
	jr z, .draw
	hlcoord 10, 16
	jr nc, .draw
	hlcoord 1, 2
	ld bc, SCREEN_WIDTH * 2
	call AddNTimes
.draw
	ld [hl], "▶"
	ret

InitOptionsMenu:
	hlcoord 0, 0
	lb bc, SCREEN_HEIGHT - 2, SCREEN_WIDTH - 2
	call TextBoxBorder
	hlcoord 2, 2
	ld de, AllOptionsText
	call PlaceString
	hlcoord 2, 16
	ld de, OptionMenuActionsText
	call PlaceString
	xor a
	ld [wOptionsCursorLocation], a
	ldh [hJoy5], a
	ld c, OPTIONS_SAVE ; number of editable rows
.loop
	push bc
	call GetOptionPointer ; updates the next option
	pop bc
	ld hl, wOptionsCursorLocation
	inc [hl] ; moves the cursor for the highlighted option
	dec c
	jr nz, .loop
	xor a
	ld [wOptionsCursorLocation], a
	inc a
	ldh [hAutoBGTransferEnabled], a
	call Delay3
	ret

AllOptionsText:
	db "TEXT SPEED :"
	next "ANIMATION  :"
	next "BATTLESTYLE:"
	next "SOUND:"
	next "PRINT:"
	next "INTRO:@"

OptionMenuActionsText:
	db "SAVE     CANCEL@"
