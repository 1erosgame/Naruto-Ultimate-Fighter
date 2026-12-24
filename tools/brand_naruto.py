#!/usr/bin/env python3
"""Apply the first Naruto Ultimate Fighter visual identity to the Anifight base."""
from pathlib import Path
import math
import re
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]

def replace_function(source: str, name: str, replacement: str) -> str:
    pattern = rf"def {name}\(\).*?(?=\n\ndef |\n# -{{10,}}|\Z)"
    updated, count = re.subn(pattern, replacement.rstrip(), source, count=1, flags=re.S)
    if count != 1:
        raise RuntimeError(f"Could not safely patch {name} in screenpack generator")
    return updated

# The title art is generated as real MUGEN sprites by the upstream screenpack tool.
gen_path = ROOT / "tools/screenpack/gen.py"
gen = gen_path.read_text(encoding="utf-8")

new_bg = r'''def make_title_bg() -> Canvas:
    """Original dark shinobi-night title art with a red chakra spiral."""
    c = Canvas(320, 240)
    for y in range(240):
        shade = 5 if y < 110 else (RAMP_START + min(12, (y - 110) // 11))
        for x in range(320):
            c.set(x, y, shade)

    # Distant night ridges and a low village silhouette.
    for x in range(320):
        ridge = 158 + int(9 * math.sin(x * 0.035) + 5 * math.sin(x * 0.081))
        for y in range(ridge, 240):
            c.set(x, y, 7 if y < 194 else 4)
    for x in range(0, 320, 19):
        h = 10 + ((x * 7) % 18)
        c.rect(x, 202 - h, 9, h, 5)
        c.rect(x + 3, 196 - h, 2, 5, 13)

    # Subtle falling streaks in the sky.
    for i in range(28):
        x = (i * 47 + 13) % 320
        y = (i * 31 + 7) % 145
        for j in range(7 + (i % 5)):
            c.set(x - j // 3, y + j, 3 if i % 3 else 7)

    # A large, stylised chakra seal on the right; entirely original pixel art.
    cx, cy = 242, 112
    for y in range(240):
        for x in range(320):
            d = math.hypot(x - cx, y - cy)
            if 42 <= d <= 45:
                c.set(x, y, 7)
            elif 37 <= d <= 39:
                c.set(x, y, 13)
    for step in range(1200):
        t = step / 1199.0 * math.pi * 5.4
        radius = 2.0 + step / 1199.0 * 34.0
        x = int(round(cx + math.cos(t) * radius))
        y = int(round(cy + math.sin(t) * radius))
        c.set(x, y, 13 if step % 5 else 6)
        c.set(x + 1, y, 7)
    # Three short red brush strokes give the seal a hand-painted feel.
    for k in range(3):
        for j in range(30):
            x = 185 + j
            y = 67 + k * 8 + int(math.sin(j * 0.13 + k) * 3)
            c.set(x, y, 7 if k != 1 else 13)
    return c'''

new_logo = r'''def make_logo() -> Canvas:
    """Two-line NARUTO / ULTIMATE FIGHTER wordmark in crisp pixel lettering."""
    c = Canvas(220, 60)
    for y in range(60):
        shade = 5 if y < 30 else 7
        c.hline(2, y, 216, shade)
    c.frame(0, 0, 220, 60, 13)
    c.frame(1, 1, 218, 58, 3)

    def draw_word(word: str, scale: int, y: int, color: int, gap: int):
        glyph_w = 5 * scale
        step = glyph_w + gap
        total = len(word) * step - gap
        ox = (220 - total) // 2
        for i, ch in enumerate(word):
            if ch == " ":
                continue
            columns = FONT_5X7.get(ord(ch))
            if columns is None:
                continue
            bx = ox + i * step
            for col, bits in enumerate(columns):
                for row in range(7):
                    if bits & (1 << row):
                        c.rect(bx + col * scale, y + row * scale, scale, scale, color)

    draw_word("NARUTO", 4, 5, 1, 2)
    draw_word("ULTIMATE FIGHTER", 1, 43, 13, 1)
    return c'''

gen = replace_function(gen, "make_title_bg", new_bg)
gen = replace_function(gen, "make_logo", new_logo)
gen_path.write_text(gen, encoding="utf-8")

# Spanish menu labels and a layout that leaves room for the new wordmark.
system_path = ROOT / "tools/screenpack/data/system.def"
system = system_path.read_text(encoding="utf-8")
replacements = {
    'name = "Anifight Default"': 'name = "Naruto Ultimate Fighter"',
    'menu.pos = 160,116': 'menu.pos = 160,126',
    'menu.boxcursor.coords = -40,-9,39,2': 'menu.boxcursor.coords = -76,-9,76,2',
    'menu.itemname.arcade = "ARCADE"': 'menu.itemname.arcade = "UN JUGADOR"',
    'menu.itemname.versus = "VS MODE"': 'menu.itemname.versus = "VERSUS"',
    'menu.itemname.training = "ENGINE TEST"': 'menu.itemname.training = ""',
    'menu.itemname.options = "OPTIONS"': 'menu.itemname.options = "CONTROLES"',
    'menu.itemname.exit = "EXIT"': 'menu.itemname.exit = "SALIR"',
    'start = 80,36': 'start = 50,26',
}
for old, new in replacements.items():
    if old not in system:
        raise RuntimeError(f"Expected screenpack setting not found: {old}")
    system = system.replace(old, new)
system_path.write_text(system, encoding="utf-8")

# Replace the English input hint with a concise Spanish instruction.
title_cpp = ROOT / "app/src/main/cpp/engine/screens/title_screen.cpp"
if title_cpp.exists():
    cpp = title_cpp.read_text(encoding="utf-8")
    cpp = cpp.replace("UP/DOWN TO CHOOSE - START TO CONFIRM", "ELEGIR - START PARA CONFIRMAR")
    title_cpp.write_text(cpp, encoding="utf-8")

# A proper Android launcher icon, generated at build time in all legacy densities.
res = ROOT / "app/src/main/res"
font_candidates = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
]
font_path = next((p for p in font_candidates if Path(p).exists()), None)
def get_font(size):
    return ImageFont.truetype(font_path, size) if font_path else ImageFont.load_default()

def make_icon(size: int) -> Image.Image:
    im = Image.new("RGBA", (size, size), (9, 10, 16, 255))
    d = ImageDraw.Draw(im)
    m = int(size * .07)
    d.rounded_rectangle((m, m, size-m, size-m), radius=int(size*.19),
                        fill=(15, 17, 25, 255), outline=(224, 74, 42, 255),
                        width=max(2, size//32))
    cx, cy = size//2, int(size*.43)
    # Three concentric chakra arcs, plus a central spiral.
    for r, col, w in [(int(size*.30), (119, 31, 35, 255), max(2,size//28)),
                      (int(size*.24), (238, 102, 43, 255), max(2,size//35))]:
        d.arc((cx-r, cy-r, cx+r, cy+r), 205, 510, fill=col, width=w)
    points = []
    for i in range(300):
        t = i / 299 * math.pi * 4.5
        r = size * (.012 + .20 * i / 299)
        points.append((cx + math.cos(t)*r, cy + math.sin(t)*r))
    d.line(points, fill=(244, 139, 62, 255), width=max(2,size//30), joint="curve")
    label = "NUF"
    f = get_font(int(size*.22))
    box = d.textbbox((0,0), label, font=f, stroke_width=0)
    tw, th = box[2]-box[0], box[3]-box[1]
    d.text(((size-tw)/2, size*.70), label, font=f, fill=(245, 240, 224, 255))
    return im

for density, size in [("mdpi",48),("hdpi",72),("xhdpi",96),("xxhdpi",144),("xxxhdpi",192)]:
    folder = res / f"mipmap-{density}"
    folder.mkdir(parents=True, exist_ok=True)
    make_icon(size).save(folder / "ic_launcher.png")

manifest = ROOT / "app/src/main/AndroidManifest.xml"
xml = manifest.read_text(encoding="utf-8")
if 'android:icon="@mipmap/ic_launcher"' not in xml:
    xml = xml.replace('<application\n', '<application\n        android:icon="@mipmap/ic_launcher"\n')
manifest.write_text(xml, encoding="utf-8")

strings = ROOT / "app/src/main/res/values/strings.xml"
strings.parent.mkdir(parents=True, exist_ok=True)
strings.write_text('''<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <string name="app_name">Naruto Ultimate Fighter</string>\n</resources>\n''', encoding="utf-8")

print("Naruto Ultimate Fighter branding applied.")
