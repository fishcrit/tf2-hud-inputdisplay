# TF2 HUD input display

An input display for Team Fortress 2 that is part of your HUD. It shows WASD, crouch and jump, including mouse wheel jumps, with no overlay or extra program.

**This is not a full HUD**. You add it to the HUD you already use by copying in some folders and adding a line to two files. It works alongside the [HUD speedometer](https://github.com/fishcrit/tf2-hud-speedometer).

![Keys lighting up as they are pressed](screenshots/keys.gif)

Keys are outlines until you press them. The bottom row is ctrl and the spacebar.

Where it sits by default, below and to the left of the crosshair (preview image, using ahud):

![W, A, ctrl and the spacebar lit under the health number](screenshots/preview.jpg)

## Install

You need a custom HUD that is a normal folder in `Team Fortress 2\tf\custom\`. If yours is a single `.vpk` file, extract it to a folder first and move the `.vpk` out of `custom`.

1. **Back up your HUD folder and your `tf\cfg` folder.**

2. **Copy the files.** Copy `materials` and `resource` into your HUD folder, and the `inputdisplay` folder from `cfg` into `tf\cfg`. Choose to merge folders if asked. You should end up with:

   ```
   tf/custom/<your HUD>/
     info.vdf
     materials/vgui/replay/thumbnails/inputdisplay/   (4 files)
     resource/ui/inputdisplay.res
   tf/cfg/inputdisplay/                               (3 files)
   ```

3. **Load the images.** Edit `<path to your hud>\resource\ui\hudplayerclass.res` and add this as the very first line:

   ```
   #base "inputdisplay.res"
   ```

   Leave the rest of the file alone. If it already has other `#base` lines, such as the speedometer's, keep them.

4. **Load the keys.** Add this line to the **end** of `Team Fortress 2\tf\cfg\autoexec.cfg`. If the file doesn't exist, create it.

   ```
   exec inputdisplay/keys
   ```

   If any of your other configs bind the movement keys, such as class configs, add `exec inputdisplay/settings` to the end of those too.

5. **Check your keys** in the next section, then start TF2.

## Your keys

The display replaces the binds for W, A, S, D, space and ctrl with ones that do the same thing and also light up the key. If you use TF2's default movement keys, there is nothing to change. Otherwise, edit `tf\cfg\inputdisplay\settings.cfg`:

- **Mouse wheel jumping:** remove the `//` in front of the `mwheeldown` and `mwheelup` lines. This replaces weapon switching on the wheel. Each click lights the spacebar for a moment.
- **Movement scripts (null-cancelling):** put your script's aliases in the "What each key does" section. The file has an example.
- **Different keys:** change the key names in the `bind` lines. The keys on screen have no labels, so the images still fit.

Also update the "Normal keys" section to match your usual binds, because that is what `off.cfg` puts back.

## Turning it off

Run `exec inputdisplay/off` in the console to remove the binds, then delete the lines you added and the copied files.

## Troubleshooting

| Problem | Try this |
|---|---|
| Nothing shows | Check that the `#base` line is in the right file, and that `inputdisplay.res` is in the same folder as it |
| Purple and black squares | The `materials` folder is in the wrong place. Compare it with step 2 |
| Keys show but never light up | Run `exec inputdisplay/keys` in the console. If that fixes it, check that the line is at the end of the right `autoexec.cfg` |
| Keys stop lighting up after you change class | A class config binds the same keys. Add `exec inputdisplay/settings` to the end of it |
| "Unknown command: +idp_w", or you can't move | The key config isn't loaded. Check `tf\cfg\inputdisplay` and the line in `autoexec.cfg`. To get your keys back, run `bind w +forward` and so on |
| In the wrong place or cut off | In `hudplayerclass.res`, the `HudPlayerClass` block should be full screen: `xpos` 0, `ypos` 0, `wide` f0, `tall` 480. If your HUD uses other values, adjust the positions in `inputdisplay.res` instead |

**Known limits:**

- The display shows your own live keys only. It doesn't work for players you spectate, or when playing back a demo.
- This may affect the appearance of water in game. 

## Customize

- **Position and size:** `xpos`, `ypos`, `wide` and `tall` in `resource\ui\inputdisplay.res`. There are two images: `input_move` (WASD) and `input_mods` (ctrl and the spacebar). Move both together.
- **Wheel click length:** `$wheelhold` in `mods.vmt`, in ms.

Run `hud_reloadscheme` in the console to see layout changes. Restart TF2 after changing images.

## How it works

HUD files can't see your keys, but they can read the number set by `r_cheapwaterend`. It is the distance where water has fully switched to a simpler version, so many maps set it too, but only to whole numbers. The signal goes after the decimal point. If there's nothing after the whole number, the map set it, so the display keeps the last signal it got.

The decimals are in thousandths: the held keys added together, plus 1 so that there is always a signal.

| W | A | S | D | Jump | Crouch | Wheel |
|---|---|---|---|---|---|---|
| 1 | 2 | 4 | 8 | 16 | 32 | 64 |

So 2000.002 is W, and 2000.018 is W and jump. The wheel presses and releases too fast to ever be drawn, so each click flips its switch instead, and the display lights the spacebar when it sees a flip.

The water also needs `r_cheapwaterstart` to be lower than the end, or all of it turns simple. So when you let go of all your keys, the display sets that to 1000. The speedometer reads the decimals of that number for your class. If you use both, put this line in each class config, with [the number for the class](https://github.com/fishcrit/tf2-hud-speedometer#class-configs), and the display sends your class again too:

```
alias idp_class "r_cheapwaterstart 1000.002"; idp_class; r_cheapwaterend 2000
```
