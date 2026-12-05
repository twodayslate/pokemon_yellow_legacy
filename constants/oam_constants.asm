; OAM flags used by this game
DEF OAMFLAG_ENDOFDATA   EQU %00000001 ; pseudo OAM flag, only used by game logic
DEF OAMFLAG_CANBEMASKED EQU %00000010 ; pseudo OAM flag, only used by game logic

; OAM attribute flags
DEF OAM_PALETTE   EQU %111
DEF PARTY_BALL_OBJ_PAL EQU 7 ; CGB sprite palette while the party indicators are on screen
DEF HEAL_MACHINE_OBJ_PAL EQU 4 ; free at every healing counter, including Indigo Plateau
DEF OAM_TILE_BANK EQU 3
DEF OAM_OBP_NUM   EQU 4 ; Non CGB Mode Only
DEF OAM_X_FLIP    EQU 5
DEF OAM_Y_FLIP    EQU 6
DEF OAM_PRIORITY  EQU 7 ; 0: OBJ above BG, 1: OBJ behind BG (colors 1-3)

; FieldSpriteColors indices. Red Full Color supplies the five clothing palettes.
	const_def
	const FIELD_CLOTHES_RED
	const FIELD_CLOTHES_BLUE
	const FIELD_CLOTHES_GREEN
	const FIELD_CLOTHES_BROWN
	const FIELD_CLOTHES_PURPLE
	const FIELD_MON_RED
	const FIELD_MON_BLUE
	const FIELD_MON_GREEN
	const FIELD_MON_BROWN
	const FIELD_MON_PURPLE
	const FIELD_MON_GREY
	const FIELD_MON_YELLOW
	const FIELD_MON_PINK
DEF FIELD_VARY EQU $ff ; choose clothing by the object's one-based map index
DEF FIELD_FOLLOWER_SLOT EQU 7

; OAM attribute masks
DEF OAM_HIGH_PALS EQU 1 << 2            ; palettes %100-%111 are OBP1
DEF OAM_OBP1      EQU 1 << OAM_OBP_NUM  ; OBJ palette 1
DEF OAM_HFLIP     EQU 1 << OAM_X_FLIP   ; horizontal flip
DEF OAM_VFLIP     EQU 1 << OAM_Y_FLIP   ; vertical flip
DEF OAM_BEHIND_BG EQU 1 << OAM_PRIORITY ; behind bg (except color 0)
