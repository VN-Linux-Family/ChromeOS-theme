#!/usr/bin/python3
"""CaramOS colours for this theme, and the window frames and Cinnamon shell theme that go with it.

CaramOS Looks (https://github.com/VN-Linux-Family/caramos-looks, tools/packs.py recipe chromeos_gtk) builds the packs
caramos-light and caramos-dark from this branch by copying files only. Everything they hold is made here, ahead of
time, and committed:

  python3 src/caramos/recolour.py FLUENT_SRC      (needs python3-libsass and python3-pil)

1. src/gtk/3.0 and 4.0: the CSS compiled again from the SCSS (src/_sass/_colors.scss holds the CaramOS colours) with
   libsass, the engine of sassc, as parse-sass.sh does.
2. src/gtk-2.0 and src/gtk/assets: the blues of upstream's GTK 2 colours and PNG pictures turned CaramOS green.
3. src/caramos/{light,dark}: the Cinnamon shell theme, metacity-1 and xfwm4 window frames of vinceliuice's Fluent
   theme (https://github.com/vinceliuice/Fluent-gtk-theme, GPL-3.0, the same author; FLUENT_SRC is its src/ folder
   at the commit CREDITS names), with its blues and greys turned into CaramOS's.

CaramOS's colours (caramos-looks docs/superpowers/specs/2026-12-15-new-default-look-design.md): accent #2b6a44 light,
#327a50 dark, green-grey surfaces.
"""
import colorsys
import pathlib
import re
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE.parent

ACCENT = {"light": (0x2b, 0x6a, 0x44), "dark": (0x32, 0x7a, 0x50)}
UPSTREAM_BLUE = {"light": (26, 115, 232), "dark": (138, 180, 248)}  # ChromeOS-theme's $primary-dark, $primary-light

# ---------------------------------------------------------------- 1. GTK 3 and 4


def compile_css():
    import sass
    for v in ("3.0", "4.0"):
        for scss in sorted((SRC / "gtk" / v).glob("gtk*.scss")):
            css = sass.compile(filename=str(scss), output_style="expanded")
            scss.with_suffix(".css").write_text(css, encoding="utf-8")


# ---------------------------------------------------------------- 2. PNG pictures and GTK 2


def chroma(p):
    return max(p) - min(p)


def hue(p):
    return colorsys.rgb_to_hsv(*(c / 255 for c in p))[0] * 360


def turn_green(p, src, dst):
    """A pixel of src (a blue) laid over anything, as the same pixel of dst. How much of src it holds is read from its
    colourfulness (chroma), what lies under it stays."""
    if chroma(p) < 12 or abs(hue(p) - hue(src)) > 18:
        return p
    f = min(1.0, chroma(p) / chroma(src))
    return tuple(max(0, min(255, round(c + f * (d - s)))) for c, s, d in zip(p, src, dst))


def recolour_png(path, pairs):
    from PIL import Image
    im = Image.open(path)
    mode = im.mode
    im = im.convert("RGBA")
    px = im.load()
    changed = False
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            p = (r, g, b)
            for src, dst in pairs:
                q = turn_green(p, src, dst)
                if q != p:
                    px[x, y] = (*q, a)
                    changed = True
                    break
    if changed:
        im.convert(mode if mode in ("RGBA", "RGB", "LA") else "RGBA").save(path)


BLUES = [(UPSTREAM_BLUE["light"], ACCENT["light"]), (UPSTREAM_BLUE["dark"], ACCENT["dark"])]

GTK2_COLOURS = {
    "selected_bg_color:#1A73E8": "selected_bg_color:#2B6A44",
    "selected_bg_color:#8AB4F8": "selected_bg_color:#327A50",
    "link_color:#1A73E8": "link_color:#2B6A44",
    "link_color:#8AB4F8": "link_color:#6FBF8E",
    "bg_color:#F2F2F2": "bg_color:#F3F6F4",
    "bg_color:#212121": "bg_color:#212622",
    "base_color:#2C2C2C": "base_color:#1B1F1C",
    "titlebar_bg_color:#E0E0E0": "titlebar_bg_color:#EEF3EF",
    "titlebar_bg_color:#3266D4": "titlebar_bg_color:#262B27",
    "titlebar_bg_color:#282828": "titlebar_bg_color:#262B27",
    "menu_color:#3C3C3C": "menu_color:#1E2320",
}


def gtk2():
    for rc in sorted((SRC / "gtk-2.0").glob("gtkrc*")):
        s = rc.read_text(encoding="utf-8")
        for a, b in GTK2_COLOURS.items():
            s = s.replace(a, b)
        rc.write_text(s, encoding="utf-8")
    for png in sorted((SRC / "gtk-2.0").glob("assets*/*.png")) + sorted((SRC / "gtk" / "assets").glob("*.png")):
        recolour_png(png, BLUES)


# ---------------------------------------------------------------- 3. Fluent's shell theme and frames

# Fluent's colours as they are in its compiled cinnamon-Light.css / cinnamon-Dark.css and frames -> CaramOS's.
SHELL = {
    "light": {
        "#1A73E8": "#2B6A44", "#1a73e8": "#2b6a44", "rgba(26, 115, 232,": "rgba(43, 106, 68,",
        "#1E88E5": "#2B6A44", "#4ca0ea": "#3A855A", "#488fed": "#3A855A",
        "rgba(255, 255, 255, 0.98)": "rgba(247, 249, 247, 0.98)",
        "rgba(247, 247, 247, 0.8)": "rgba(238, 243, 239, 0.9)",
        "rgba(54, 54, 54, 0.9)": "rgba(30, 35, 32, 0.92)",
        "#363636": "#1E2320",
    },
    "dark": {
        "#3281EA": "#327A50", "#3281ea": "#327a50", "rgba(50, 129, 234,": "rgba(50, 122, 80,",
        "#1E88E5": "#6FBF8E", "#4ca0ea": "#6FBF8E", "#488fed": "#6FBF8E",
        "rgba(60, 60, 60, 0.98)": "rgba(30, 35, 32, 0.98)",
        "rgba(31, 31, 31, 0.8)": "rgba(22, 26, 23, 0.88)",
        "rgba(54, 54, 54, 0.9)": "rgba(30, 35, 32, 0.92)",
        "#2b2b2b": "#1E2320", "#2B2B2B": "#1E2320",
    },
}
# xfwm4 frame pictures: Fluent's title bar greys (active, inactive) -> CaramOS's titlebar tokens.
FRAME_GREYS = {"light": {(247, 247, 247): (238, 243, 239), (242, 242, 242): (246, 248, 246)},
               "dark": {(32, 32, 32): (38, 43, 39), (44, 44, 44): (33, 37, 34)}}
XFWM_TEXT = {"light": ("#3c443e", "#7a837d"), "dark": ("#e2e8e3", "#98a29b")}
METACITY2 = {"light": {"#e0e0e0": "#eef3ef", "#d6d6d6": "#f6f8f6"},
             "dark": {"#2d2d2d": "#262b27", "#242424": "#212522"}}


def replace_all(text, table):
    for a, b in table.items():
        text = text.replace(a, b)
    return text


def frame_png(path, greys):
    """Each grey pixel takes the title bar's change of colour: the bar, and the button glyphs drawn on it."""
    from PIL import Image
    im = Image.open(path).convert("RGBA")
    px = im.load()
    deltas = {o: tuple(b - a for a, b in zip(o, n)) for o, n in greys.items()}
    # The bar's own colour decides the shift; inactive pictures have the inactive grey.
    counts = {}
    for p in im.getdata():
        if p[:3] in deltas:
            counts[p[:3]] = counts.get(p[:3], 0) + 1
    if not counts:
        return
    d = deltas[max(counts, key=counts.get)]
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a and max(r, g, b) - min(r, g, b) <= 6:  # greys only: the red close button keeps its red
                px[x, y] = (min(255, max(0, r + d[0])), min(255, max(0, g + d[1])), min(255, max(0, b + d[2])), a)
    im.save(path)


def fluent(fluent_src):
    f = pathlib.Path(fluent_src)
    for variant, D in (("light", "Light"), ("dark", "Dark")):
        out = HERE / variant
        if out.exists():
            shutil.rmtree(out)
        c = out / "cinnamon"
        (c / "assets").mkdir(parents=True)
        for svg in sorted((f / "cinnamon" / "common-assets").glob("*.svg")) + \
                sorted((f / "cinnamon" / ("assets" if variant == "light" else "assets-Dark")).glob("*.svg")):
            (c / "assets" / svg.name).write_text(replace_all(svg.read_text(encoding="utf-8"), SHELL[variant]),
                                                  encoding="utf-8")
        css = (f / "cinnamon" / f"cinnamon-{D}.css").read_text(encoding="utf-8")
        (c / "cinnamon.css").write_text(replace_all(css, SHELL[variant]), encoding="utf-8")
        m = out / "metacity-1"
        (m / "assets").mkdir(parents=True)
        (m / "metacity-theme-2.xml").write_text(
            replace_all((f / "metacity-1" / f"metacity-theme-2-{D}.xml").read_text(encoding="utf-8"), METACITY2[variant]),
            encoding="utf-8")
        # metacity-theme-3 takes its colours from the GTK theme (wm_bg, wm_title...): this theme's own.
        shutil.copy2(f / "metacity-1" / "metacity-theme-3-round.xml", m / "metacity-theme-3.xml")
        for svg in sorted((f / "metacity-1" / "assets-round").glob("*.svg")):
            shutil.copy2(svg, m / "assets" / svg.name)
        x = out / "xfwm4"
        x.mkdir()
        for png in sorted((f / "xfwm4" / f"assets-{D}").glob("*.png")):
            shutil.copy2(png, x / png.name)
            frame_png(x / png.name, FRAME_GREYS[variant])
        rc = (f / "xfwm4" / ("themerc-Light" if variant == "light" else "themerc")).read_text(encoding="utf-8")
        active, inactive = XFWM_TEXT[variant]
        rc = re.sub(r"^active_text_color=.*$", f"active_text_color={active}", rc, flags=re.M)
        rc = re.sub(r"^inactive_text_color=.*$", f"inactive_text_color={inactive}", rc, flags=re.M)
        rc = re.sub(r"^(active|inactive)_text_shadow_color=.*$",
                    lambda mm: f"{mm.group(1)}_text_shadow_color={'#eef3ef' if variant == 'light' else '#262b27'}",
                    rc, flags=re.M)
        (x / "themerc").write_text(rc, encoding="utf-8")


def main(argv):
    if len(argv) != 1:
        sys.exit(__doc__)
    compile_css()
    gtk2()
    fluent(argv[0])


if __name__ == "__main__":
    main(sys.argv[1:])
