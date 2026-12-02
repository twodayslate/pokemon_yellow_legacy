SECTION "Follower sprites 001-032", ROMX[$4000], BANK[$43]
FollowerSheets1::
	INCBIN "gfx/followers/001-032.2bpp"
	ASSERT @ - FollowerSheets1 == 32 * 24 tiles

SECTION "Follower sprites 033-064", ROMX[$4000], BANK[$44]
FollowerSheets2::
	INCBIN "gfx/followers/033-064.2bpp"
	ASSERT @ - FollowerSheets2 == 32 * 24 tiles

SECTION "Follower sprites 065-096", ROMX[$4000], BANK[$45]
FollowerSheets3::
	INCBIN "gfx/followers/065-096.2bpp"
	ASSERT @ - FollowerSheets3 == 32 * 24 tiles

SECTION "Follower sprites 097-128", ROMX[$4000], BANK[$46]
FollowerSheets4::
	INCBIN "gfx/followers/097-128.2bpp"
	ASSERT @ - FollowerSheets4 == 32 * 24 tiles

SECTION "Follower sprites 129-151", ROMX[$4000], BANK[$47]
FollowerSheets5::
	INCBIN "gfx/followers/129-151.2bpp"
	ASSERT @ - FollowerSheets5 == 23 * 24 tiles
