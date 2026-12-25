// Input display: WASD, crouch and jump. Held keys are solid, the rest are outlines.
// Loaded by hudplayerclass.res, so it hides with the rest of the player status when dead or spectating.
"Resource/UI/InputDisplay.res"
{
	"input_move"
	{
		"ControlName"	"CTFImagePanel"
		"fieldName"	"input_move"
		"xpos"	"c-178"
		"ypos"	"c147"
		"zpos"	"10"
		"wide"	"54"
		"tall"	"35"
		"visible"	"1"
		"enabled"	"1"
		"visible_minmode"	"1"
		"enabled_minmode"	"1"
		"alpha"	"255"
		"image"	"replay/thumbnails/inputdisplay/move"
		"scaleImage"	"1"
	}
	"input_mods"
	{
		"ControlName"	"CTFImagePanel"
		"fieldName"	"input_mods"
		"xpos"	"c-178"
		"ypos"	"c182"
		"zpos"	"10"
		"wide"	"54"
		"tall"	"13"
		"visible"	"1"
		"enabled"	"1"
		"visible_minmode"	"1"
		"enabled_minmode"	"1"
		"alpha"	"255"
		"image"	"replay/thumbnails/inputdisplay/mods"
		"scaleImage"	"1"
	}
}
