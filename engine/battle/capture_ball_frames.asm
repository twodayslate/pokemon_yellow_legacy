; Carry identifies capture subanimations only. Trade balls, eggs and move
; scripts that reuse the original frame blocks must keep their own graphics.
IsCaptureBallAnimation:
	ld a, [wAnimationID]
	cp TOSS_ANIM
	jr c, .no
	cp ULTRATOSS_ANIM + 1
	ret
.no
	and a
	ret

; BC is the original frame block pointer. Preserve the decoder's other inputs.
SelectCaptureBallFrame:
	call IsCaptureBallAnimation
	ret nc
	push hl
	ld h, b
	ld l, c
	ld bc, CaptureBallFrame03
	ld a, h
	cp HIGH(FrameBlock03)
	jr nz, .check04
	ld a, l
	cp LOW(FrameBlock03)
	jr z, .done
.check04
	ld bc, CaptureBallFrame04
	ld a, h
	cp HIGH(FrameBlock04)
	jr nz, .check05
	ld a, l
	cp LOW(FrameBlock04)
	jr z, .done
.check05
	ld bc, CaptureBallFrame05
	ld a, h
	cp HIGH(FrameBlock05)
	jr nz, .original
	ld a, l
	cp LOW(FrameBlock05)
	jr z, .done
.original
	ld b, h
	ld c, l
.done
	pop hl
	ret

; Accent sprites precede the shell so their nontransparent pixels win on both
; CGB and DMG. Four shell sprites remain underneath them. At most four sprites
; share a scanline, comfortably below the hardware limit of ten.
CaptureBallFrame03:
	db 8
	dbsprite 0, 0, 0, 0, $3f, 0
	dbsprite 1, 0, 0, 0, $3f, OAM_HFLIP
	dbsprite 0, 1, 0, 0, $40, 0
	dbsprite 1, 1, 0, 0, $40, OAM_HFLIP
	dbsprite 0, 0, 0, 0, $02, 0
	dbsprite 1, 0, 0, 0, $02, OAM_HFLIP
	dbsprite 0, 1, 0, 0, $12, 0
	dbsprite 1, 1, 0, 0, $12, OAM_HFLIP

CaptureBallFrame04:
	db 8
	dbsprite 0, 0, 0, 0, $41, 0
	dbsprite 1, 0, 0, 0, $42, 0
	dbsprite 0, 1, 0, 0, $43, 0
	dbsprite 1, 1, 0, 0, $44, 0
	dbsprite 0, 0, 0, 0, $06, 0
	dbsprite 1, 0, 0, 0, $07, 0
	dbsprite 0, 1, 0, 0, $16, 0
	dbsprite 1, 1, 0, 0, $17, 0

CaptureBallFrame05:
	db 8
	dbsprite 0, 0, 0, 0, $42, OAM_HFLIP
	dbsprite 1, 0, 0, 0, $41, OAM_HFLIP
	dbsprite 0, 1, 0, 0, $44, OAM_HFLIP
	dbsprite 1, 1, 0, 0, $43, OAM_HFLIP
	dbsprite 0, 0, 0, 0, $07, OAM_HFLIP
	dbsprite 1, 0, 0, 0, $06, OAM_HFLIP
	dbsprite 0, 1, 0, 0, $17, OAM_HFLIP
	dbsprite 1, 1, 0, 0, $16, OAM_HFLIP
