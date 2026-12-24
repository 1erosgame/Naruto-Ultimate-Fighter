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
    'menu.itemname.arcade = "ARCADE"': 'menu.itemname.arcade = "MODO ARCADE"',
    'menu.itemname.versus = "VS MODE"': 'menu.itemname.versus = "MODO VERSUS"',
    'menu.itemname.training = "ENGINE TEST"': 'menu.itemname.training = ""',
    'menu.itemname.options = "OPTIONS"': 'menu.itemname.options = "OPCIONES"',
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

# ---------------------------------------------------------------------------
# Full-screen Android presentation and touch-only title menu.
#
# The upstream MUGEN coordinate space is 320x240. "fit" letterboxes that
# 4:3 canvas on a phone, leaving a small central picture; stretch fills the
# landscape display. The artwork remains pixel-art and the approved logo
# generator above is deliberately untouched.
cfg = ROOT / "tools/screenpack/data/mugen.cfg"
cfg_text = cfg.read_text(encoding="utf-8")
if "aspect = fit" not in cfg_text:
    raise RuntimeError("Expected aspect = fit setting was not found")
cfg.write_text(cfg_text.replace("aspect = fit", "aspect = stretch"), encoding="utf-8")

# Hide the on-screen fighting pad by default. Only the actual fight screen
# opts back in, so menus and character selection stay clean.
screen_header = ROOT / "app/src/main/cpp/engine/screen.h"
screen_text = screen_header.read_text(encoding="utf-8")
old_pad_default = "virtual bool wantsTouchPad() const { return true; }"
if old_pad_default not in screen_text:
    raise RuntimeError("Could not find default touch-pad visibility")
screen_header.write_text(screen_text.replace(
    old_pad_default, "virtual bool wantsTouchPad() const { return false; }"
), encoding="utf-8")

fight_header = ROOT / "app/src/main/cpp/engine/screens/fight_screen.h"
fight_text = fight_header.read_text(encoding="utf-8")
fight_anchor = "    [[nodiscard]] bool fadesTouchPad() const override { return true; }"
if fight_anchor not in fight_text:
    raise RuntimeError("Could not find FightScreen touch-pad override")
fight_text = fight_text.replace(
    fight_anchor,
    fight_anchor + "\\n    [[nodiscard]] bool wantsTouchPad() const override { return true; }"
)
fight_header.write_text(fight_text, encoding="utf-8")

# The title menu accepts raw taps but never draws the combat pad.
title_header = ROOT / "app/src/main/cpp/engine/screens/title_screen.h"
title_h = title_header.read_text(encoding="utf-8")
title_decl = "    void update(double dt, const InputState& input) override;\\n    void draw(Renderer& renderer) override;"
if title_decl not in title_h:
    raise RuntimeError("Could not find title screen declarations")
title_h = title_h.replace(
    title_decl,
    title_decl + "\\n    void touch(const std::vector<touchpad::Contact>& contacts) override;\\n"
    "    [[nodiscard]] bool acceptsTouchInput() const override { return true; }"
)
title_h = title_h.replace(
    "    int leaveTick_ = 0;",
    "    int leaveTick_ = 0;\\n    int lastTouchFinger_ = -1;"
)
title_header.write_text(title_h, encoding="utf-8")

title_cpp = ROOT / "app/src/main/cpp/engine/screens/title_screen.cpp"
title_c = title_cpp.read_text(encoding="utf-8")
touch_impl = """void TitleScreen::touch(const std::vector<touchpad::Contact>& contacts) {
    if (contacts.empty()) {
        lastTouchFinger_ = -1;
        return;
    }
    const touchpad::Contact& finger = contacts.front();
    if (finger.id == lastTouchFinger_ || leaving_ || engine() == nullptr) return;
    lastTouchFinger_ = finger.id;

    // Convert the finger from real phone pixels into the same 320x240 menu
    // coordinates used to draw the labels. A tap on a label selects and opens it.
    float virtualX = 0.0f;
    float virtualY = 0.0f;
    engine()->renderer().framebufferToVirtual(finger.x, finger.y, &virtualX, &virtualY);
    (void)virtualX;
    const TitleInfo& title = game_.system().title;
    const float spacing = title.menuItemSpacing.y > 0.0f ? title.menuItemSpacing.y : 12.0f;
    const float row = (virtualY - title.menuPos.y) / spacing;
    const int index = static_cast<int>(row + 0.5f);
    if (index < 0 || index >= visibleItemCount() ||
        row < -0.45f || row > static_cast<float>(visibleItemCount() - 1) + 0.45f) {
        return;
    }

    selected_ = firstVisible_ + index;
    if (selected_ < 0 || selected_ >= static_cast<int>(items_.size())) return;
    if (title.fadeOutTime <= 0) {
        activate();
    } else {
        leaving_ = true;
        leaveTick_ = 0;
    }
}

"""
if "void TitleScreen::touch(" not in title_c:
    marker = "void TitleScreen::update(double dt, const InputState& input) {"
    if marker not in title_c:
        raise RuntimeError("Could not find title update insertion point")
    title_c = title_c.replace(marker, touch_impl + marker, 1)
title_cpp.write_text(title_c, encoding="utf-8")

# The splash card is also tap-to-skip, without showing combat controls.
splash_header = ROOT / "app/src/main/cpp/engine/screens/splash_screen.h"
splash_h = splash_header.read_text(encoding="utf-8")
splash_anchor = "    [[nodiscard]] bool wantsTouchPad() const override { return false; }"
if splash_anchor not in splash_h:
    raise RuntimeError("Could not find splash touch-pad override")
splash_h = splash_h.replace(
    splash_anchor,
    splash_anchor + "\\n    [[nodiscard]] bool acceptsTouchInput() const override { return true; }",
    1
)
splash_header.write_text(splash_h, encoding="utf-8")

# Use the exact approved pixel-art cover as the Android launcher icon.
icon_source = ROOT / "assets/launcher_icon.jpg"
if not icon_source.exists():
    raise RuntimeError("Approved launcher icon artwork is missing")
approved_icon = Image.open(icon_source).convert("RGBA")
res = ROOT / "app/src/main/res"
for density, size in [("mdpi",48),("hdpi",72),("xhdpi",96),("xxhdpi",144),("xxxhdpi",192)]:
    folder = res / f"mipmap-{density}"
    folder.mkdir(parents=True, exist_ok=True)
    approved_icon.resize((size, size), Image.Resampling.LANCZOS).save(folder / "ic_launcher.png")

manifest = ROOT / "app/src/main/AndroidManifest.xml"
xml = manifest.read_text(encoding="utf-8")
if 'android:icon="@mipmap/ic_launcher"' not in xml:
    xml = xml.replace('<application\n', '<application\n        android:icon="@mipmap/ic_launcher"\n')
manifest.write_text(xml, encoding="utf-8")

strings = ROOT / "app/src/main/res/values/strings.xml"
strings.parent.mkdir(parents=True, exist_ok=True)
strings.write_text('''<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <string name="app_name">Naruto Ultimate Fighter</string>\n</resources>\n''', encoding="utf-8")

print("Naruto Ultimate Fighter branding applied.")
