"""Rebuilds the input display: key images, HUD materials, panel layout and class files. Needs Python with Pillow, and Windows for the font.
Change the look and position below, then run: python tools/build.py
It does not touch cfg/inputdisplay/settings.cfg or off.cfg, which are edited by hand."""
import io, struct
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent
TEX = "vgui/replay/thumbnails/inputdisplay"
MAT, UI, CFG = OUT / "materials" / TEX, OUT / "resource/ui", OUT / "cfg/inputdisplay"
for d in (MAT, UI, CFG):
    d.mkdir(parents=True, exist_ok=True)

# ---- look and position: change these, then run this ----
X, Y = -140, 398                       # top left corner: X from the screen centre, Y from the top (0-480)
IDLE_FILL, IDLE_EDGE, IDLE_INK = (0, 0, 0, 120), (255, 255, 255, 150), (255, 255, 255, 215)
HELD_FILL, HELD_INK = (255, 255, 255, 240), (20, 20, 20, 255)
WHEELHOLD = 80                         # how long one wheel click stays lit, in ms

CLASSES = ["scout", "soldier", "pyro", "demoman", "heavyweapons", "engineer", "medic", "sniper", "spy"]

# ---- images: one per group of keys, with a frame for every combination ----
S = 24  # drawing pixels per HUD unit
def picture(w, h, keys, size):  # keys: (label, x, y, wide, tall, held)
    im = Image.new("RGBA", (w * S, h * S), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)
    for label, x, y, kw, kh, held in keys:
        font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", round((10 if len(label) == 1 else 7.5) * S))
        m = .56
        box = [(x + m) * S, (y + m) * S, (x + kw - m) * S - 1, (y + kh - m) * S - 1]
        d.rounded_rectangle(box, 2.4 * S, fill=HELD_FILL if held else IDLE_FILL, outline=None if held else IDLE_EDGE, width=round(.8 * S))
        l, t, r, b = d.textbbox((0, 0), label, font=font)
        d.text(((2 * x + kw) * S / 2 - (l + r) / 2, (2 * y + kh) * S / 2 - (t + b) / 2), label, font=font, fill=HELD_INK if held else IDLE_INK)
    return im.resize(size, Image.LANCZOS)

def vtf(path, frames):  # VTF 7.2, BGRA8888, clamped, no mipmaps: same layout as the speedometer image
    w, h = frames[0].size
    b = io.BytesIO()
    frames[0].resize((16, 16)).convert("RGB").convert("RGBA").save(b, "DDS", pixel_format="DXT1")
    flags = 0x4 | 0x8 | 0x100 | 0x200 | 0x2000
    hdr = struct.pack("<4sIIIHHIHH4x3f4xfIBIBBH", b"VTF\0", 7, 2, 80, w, h, flags, len(frames), 0,
                      .5, .5, .5, 1.0, 12, 1, 13, 16, 16, 1).ljust(80, b"\0")
    data = hdr + b.getvalue()[128:] + b"".join(f.tobytes("raw", "BGRA") for f in frames)
    assert len(data) == 80 + 128 + len(frames) * w * h * 4
    path.write_bytes(data)

vtf(MAT / "move.vtf", [picture(58, 38, [("W", 20, 0, 18, 18, n & 1), ("A", 0, 20, 18, 18, n & 2), ("S", 20, 20, 18, 18, n & 4), ("D", 40, 20, 18, 18, n & 8)], (256, 128)) for n in range(16)])
vtf(MAT / "mods.vtf", [picture(58, 14, [("CTRL", 0, 0, 28, 14, n & 2), ("JUMP", 30, 0, 28, 14, n & 1)], (256, 64)) for n in range(4)])

# ---- materials ----
def px(name, r, a, b=None, **k):
    kv = {"srcVar1": a} | ({"srcVar2": b} if b else {}) | k | {"resultVar": r}
    return f"{name} {{ " + " ".join(f'"{x}" "{y}"' for x, y in kv.items()) + " }\n"
def material(tex, extra, body):
    return f'''"UnlitGeneric"
{{
"$basetexture" "{TEX}/{tex}"
"$translucent" 1
"$ignorez" 1

$cheapwaterstartdistance 0.0
$cheapwaterenddistance 0.0
$signalmax -0.0005
$signal 0.0
$scale -100.0
$sixteen 16.0
$switches 0.0
$upper 0.0
$part 0.0
$pick 0.0
{extra}$frame 0

Proxies
{{
// HUD signal, sent by cfg/inputdisplay: r_cheapwaterstart -0.012 is class 2 and switch 1 (W)
WaterLOD {{ "dummy" "0" }}
// Signals are always negative. Maps only set 0 or more, so ignore those and keep the last signal
''' + px("LessOrEqual", "$signal", "$cheapwaterstartdistance", "$signalmax", lessEqualVar="$cheapwaterstartdistance", greaterVar="$signal") + '''// -0.012 -> 1.2 -> 1: the class is always 1 to 9, so it ends up after the point and drops off
''' + px("Multiply", "$switches", "$signal", "$scale") + px("Int", "$switches", "$switches") + '''// Split into W A S D (1 2 4 8) and jump, crouch, wheel (16 32 64)
''' + px("Divide", "$upper", "$switches", "$sixteen") + px("Int", "$upper", "$upper") + body + "}\n}\n"

(MAT / "move.vmt").write_text(material("move", "", px("Multiply", "$part", "$upper", "$sixteen") + px("Subtract", "$pick", "$switches", "$part") + px("Equals", "$frame", "$pick")), newline="\r\n")
(MAT / "mods.vmt").write_text(material("mods", f'''$wheelhold {WHEELHOLD}.0 // how long one wheel click stays lit, in ms
$four 4.0
$two 2.0
$one 1.0
$half 0.5
$wheel 0.0
$lastwheel 0.0
$flip 0.0
$now 0.0
$wheeltime -100000.0
$since 0.0
$lit 0.0
''', px("Divide", "$wheel", "$upper", "$four") + px("Int", "$wheel", "$wheel") + px("Multiply", "$part", "$wheel", "$four") + px("Subtract", "$pick", "$upper", "$part")
+ "// The wheel presses and releases at once, so each click flips a switch instead. Light up for $wheelhold after a flip\n"
+ 'LinearRamp { "rate" "1000" "initialValue" "0" "resultVar" "$now" }\n'
+ px("Subtract", "$flip", "$wheel", "$lastwheel") + px("Abs", "$flip", "$flip") + px("Equals", "$lastwheel", "$wheel")
+ px("LessOrEqual", "$wheeltime", "$flip", "$half", lessEqualVar="$wheeltime", greaterVar="$now")
+ px("Subtract", "$since", "$now", "$wheeltime") + px("Abs", "$since", "$since").rstrip() + " // the clock restarts on a new map\n"
+ "// Same image, but with JUMP lit\n"
+ px("Divide", "$lit", "$pick", "$two") + px("Int", "$lit", "$lit") + px("Multiply", "$lit", "$lit", "$two") + px("Add", "$lit", "$lit", "$one")
+ px("LessOrEqual", "$pick", "$since", "$wheelhold", lessEqualVar="$lit", greaterVar="$pick") + px("Equals", "$frame", "$pick")), newline="\r\n")

# ---- panel ----
res = ['// Input display: WASD, crouch and jump.', '// Loaded by hudplayerclass.res, so it hides with the rest of the player status when dead or spectating.',
       '"Resource/UI/InputDisplay.res"', '{']
for name, y, h in (("move", Y, 38), ("mods", Y + 40, 14)):
    res += [f'\t"input_{name}"', '\t{'] + [f'\t\t"{k}"\t"{v}"' for k, v in [
        ("ControlName", "CTFImagePanel"), ("fieldName", f"input_{name}"), ("xpos", f"c{X}"), ("ypos", f"c{y-240}"),
        ("zpos", 10), ("wide", 58), ("tall", h), ("visible", 1), ("enabled", 1), ("visible_minmode", 1), ("enabled_minmode", 1),
        ("alpha", 255), ("image", f"replay/thumbnails/inputdisplay/{name}"), ("scaleImage", 1)]] + ['\t}']
(UI / "inputdisplay.res").write_text("\n".join(res + ["}", ""]), newline="\r\n")

# ---- key configs ----
VAL = dict(w=1, a=2, s=4, d=8, j=16, c=32)
WHEEL = 64
L = ['// Input display logic. Built by tools/build.py, loaded by the class files here. Your keys are in settings.cfg.',
     '// Each key combination is one alias (idp_0 to idp_127) that sends its number and says where each key leads next.',
     '// idp_w1 is W going down and idp_w0 is W coming up. Whichever makes no sense right now does nothing.',
     'alias idp_none ""']
L += [f"alias idp_{k}{n} idp_none" for k in VAL for n in (1, 0)]
L += ['', '// Movement comes first in each line. What it runs is set in settings.cfg.']
def bindkey(name, cmd, k):
    L.append(f'alias +idp_{name} "+{cmd};idp_{k}1;alias idp_{k}1 idp_none"')
    L.append(f'alias -idp_{name} "-{cmd};idp_{k}0;alias idp_{k}0 idp_none"')
for k, a in dict(w="fwd", a="left", s="back", d="right", space="jump", ctrl="duck").items():
    bindkey(k, f"idp_do_{a}", dict(space="j", ctrl="c").get(k, k))
L += ['alias +idp_wheeldn "+jump 113;idp_flip"', 'alias -idp_wheeldn "-jump 113"',
      'alias +idp_wheelup "+jump 112;idp_flip"', 'alias -idp_wheelup "-jump 112"', '',
      'exec inputdisplay/settings', '']
(CFG / "keys.cfg").write_text("\n".join(L), newline="\r\n")
for n, c in enumerate(CLASSES, 1):
    o = [f"// Input display numbers for {c} (class {n}). Built by tools/build.py.", "exec inputdisplay/keys", ""]
    for v in range(128):
        go = "".join(f";alias idp_{k}{0 if v & b else 1} idp_{v ^ b}" for k, b in VAL.items())
        line = f'alias idp_{v} "r_cheapwaterstart -{(v * 10 + n) / 1000:.3f}{go};alias idp_flip idp_{v ^ WHEEL}"'
        assert len(line) < 400  # TF2 allows 511
        o.append(line)
    (CFG / f"{c}.cfg").write_text("\n".join(o + ["", "idp_0", ""]), newline="\r\n")

print("built")
