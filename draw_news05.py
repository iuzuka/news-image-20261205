#!/usr/bin/env python3
"""Compose the Saturday 5 December 2026 newspaper front page (entry.png).

Fresh implementation for the news-image-20261205 entry. PIL lays out two
freshly generated press illustrations (assets/kyiv.png, assets/beijing.png)
with every word on the page typeset here in Liberation fonts. No text is
rendered by the image generator.

Run:  python3 draw_news05.py   -> writes entry.png (1024x1024, < 1 MiB)
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
CANVAS = 1024
MARGIN = 26
WIDTH = CANVAS - 2 * MARGIN          # 972

PAPER = (247, 242, 230)
INK = (24, 24, 24)
NAVY = (28, 36, 64)
RUST = (170, 54, 40)
MUTED = (98, 94, 86)
HAIRLINE = (70, 66, 58)
TICKER_BG = (28, 28, 28)
TICKER_FG = (240, 236, 224)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_ITALIC = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

_fonts = {}


def load(path, size):
    """Load a truetype font once; fall back to the default bitmap font."""
    key = (path, size)
    if key not in _fonts:
        try:
            _fonts[key] = ImageFont.truetype(path, size)
        except OSError:
            _fonts[key] = ImageFont.load_default()
    return _fonts[key]


def wrap(draw, text, font, width):
    """Greedy word wrap: lines of `text` that fit inside `width` pixels."""
    lines = []
    current = ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_lines(draw, lines, x, y, font, fill, leading):
    """Draw wrapped lines stacked with `leading` pixels between baselines."""
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def rule(draw, y, x0=None, x1=None, width=2, fill=HAIRLINE):
    """A horizontal rule across the content width (or a slice of it)."""
    draw.line([(x0 or MARGIN, y), (x1 or (CANVAS - MARGIN), y)],
              fill=fill, width=width)
    return y + width


def photo(path, box_w, box_h):
    """Centre-crop an illustration to exactly box_w x box_h."""
    img = Image.open(path).convert("RGB")
    scale = max(box_w / img.width, box_h / img.height)
    img = img.resize((round(img.width * scale), round(img.height * scale)),
                     Image.LANCZOS)
    left = (img.width - box_w) // 2
    top = (img.height - box_h) // 2
    return img.crop((left, top, left + box_w, top + box_h))


def kicker(draw, x, y, text):
    """Small caps section label in rust red."""
    font = load(SANS_BOLD, 15)
    draw.text((x, y), text.upper(), font=font, fill=RUST)
    return y + 22


def main():
    page = Image.new("RGB", (CANVAS, CANVAS), PAPER)
    draw = ImageDraw.Draw(page)

    # --- outer frame -------------------------------------------------
    draw.rectangle([10, 10, CANVAS - 11, CANVAS - 11], outline=INK, width=2)
    y = MARGIN + 6

    # --- masthead ----------------------------------------------------
    title_font = load(SERIF_BOLD, 54)
    title = "THE WORLD TODAY"
    tw = draw.textlength(title, font=title_font)
    draw.text(((CANVAS - tw) / 2, y), title, font=title_font, fill=INK)
    y += 70
    dateline = "SATURDAY, 5 DECEMBER 2026  ·  WORLD SOIL DAY  ·  INTERNATIONAL VOLUNTEER DAY"
    dl_font = load(SANS_BOLD, 14)
    dw = draw.textlength(dateline, font=dl_font)
    draw.text(((CANVAS - dw) / 2, y), dateline, font=dl_font, fill=NAVY)
    y += 24
    y = rule(draw, y, width=3)
    y = rule(draw, y + 3, width=1)
    y += 10

    # --- lead headline ----------------------------------------------
    head_font = load(SERIF_BOLD, 44)
    for line in ("RUSSIAN STRIKES KILL 25", "IN KYIV, EMBASSY HIT"):
        draw.text((MARGIN, y), line, font=head_font, fill=INK)
        y += 50
    y += 4
    deck_font = load(SERIF_ITALIC, 20)
    deck = "German embassy damaged in downtown blast; Berlin summons Russia's envoy."
    y = draw_lines(draw, wrap(draw, deck, deck_font, WIDTH), MARGIN, y,
                   deck_font, MUTED, 24)
    y += 8

    # --- lead photo + Sarov / Bitcoin sidebar ------------------------
    img_w, img_h = 606, 210
    page.paste(photo(HERE / "assets" / "kyiv.png", img_w, img_h),
               (MARGIN, y))
    cap_font = load(SANS, 13)
    draw.text((MARGIN, y + img_h + 6),
              "Smoke over Kyiv after the overnight strikes on the capital.",
              font=cap_font, fill=MUTED)

    side_x = MARGIN + img_w + 20
    side_w = WIDTH - img_w - 20
    sy = y
    sy = kicker(draw, side_x, sy, "Russia · Nuclear site")
    side_head = load(SERIF_BOLD, 24)
    sy = draw_lines(draw, wrap(draw, "BLAZE AT SAROV NUCLEAR CENTRE KILLS FIVE",
                                side_head, side_w), side_x, sy,
                    side_head, INK, 28)
    sy += 6
    body_font = load(SERIF, 16)
    sy = draw_lines(draw, wrap(draw, "Fire sweeps Russia's largest nuclear "
                                      "research centre. Officials say there "
                                      "is no radiation risk.", body_font,
                                side_w), side_x, sy, body_font, INK, 21)
    sy += 12
    sy = rule(draw, sy, x0=side_x, x1=CANVAS - MARGIN, width=1)
    sy += 8
    sy = kicker(draw, side_x, sy, "Markets")
    mini_head = load(SERIF_BOLD, 20)
    sy = draw_lines(draw, wrap(draw, "BITCOIN SLIDES ON CODE FEARS",
                                mini_head, side_w), side_x, sy,
                    mini_head, INK, 24)
    sy += 4
    sy = draw_lines(draw, wrap(draw, "Encryption-security worries drag "
                                      "the token lower.", body_font, side_w),
                    side_x, sy, body_font, INK, 21)
    y = max(y + img_h + 6 + 13 + 8, sy + 6)
    y = rule(draw, y, width=2)
    y += 10

    # --- second story: Kim's China visit -----------------------------
    sec_top = y
    y = kicker(draw, MARGIN, y, "Asia · Diplomacy")
    sec_head = load(SERIF_BOLD, 28)
    y = draw_lines(draw, wrap(draw, "KIM ENDS FIRST STATE VISIT TO CHINA",
                               sec_head, 560), MARGIN, y, sec_head, INK, 32)
    y += 4
    sec_body = ("North Korea's leader wraps up his Beijing trip after talks "
                "with Xi Jinping, hailing closer ties between the two "
                "neighbours.")
    y = draw_lines(draw, wrap(draw, sec_body, body_font, 560), MARGIN, y,
                   body_font, INK, 21)
    img2_w, img2_h = 360, 170
    page.paste(photo(HERE / "assets" / "beijing.png", img2_w, img2_h),
               (CANVAS - MARGIN - img2_w, sec_top))
    draw.text((CANVAS - MARGIN - img2_w, sec_top + img2_h + 5),
              "The state visit in Beijing.", font=cap_font, fill=MUTED)
    y = max(y + 4, sec_top + img2_h + 5 + 13 + 4)
    y = rule(draw, y, width=2)
    y += 10

    # --- four brief panels in one row --------------------------------
    col_w = (WIDTH - 3 * 18) // 4
    panel_head = load(SERIF_BOLD, 19)
    panel_body = load(SERIF, 15)
    panels = [
        ("Aid · Horn of Africa", "UN PLEA: $2.8BN TO FIGHT FAMINE",
         "The United Nations seeks billions to tackle hunger and famine "
         "risk across the region."),
        ("Gaza · Winter", "RAINS SWAMP GAZA CAMPS",
         "Torrential winter rain floods displacement camps, worsening "
         "conditions for families."),
        ("Sport · Chess", "SINDAROV HOLDS CHESS LEAD",
         "Gukesh and Sindarov draw Game 9 in 41 moves; the Uzbek keeps a "
         "two-point lead."),
        ("Business · India", "RBI LIFTS RATE TO 6%",
         "India's central bank raises its repo rate by 50 basis points to "
         "tame inflation."),
    ]
    row_bottom = y
    for col, (label, head, body) in enumerate(panels):
        px = MARGIN + col * (col_w + 18)
        py = kicker(draw, px, y, label)
        py = draw_lines(draw, wrap(draw, head, panel_head, col_w), px, py,
                        panel_head, INK, 23)
        py += 4
        py = draw_lines(draw, wrap(draw, body, panel_body, col_w), px, py,
                        panel_body, INK, 19)
        row_bottom = max(row_bottom, py)
    y = row_bottom + 8

    # --- ticker -------------------------------------------------------
    ticker = ("PAPUA UNREST LEAVES AT LEAST 62 DEAD  ·  BOLTON GETS SIX MONTHS  ·  "
              "VANCE IN IRAN OUTREACH TALKS  ·  QUAKE 5.5 ROCKS CENTRAL TURKEY  ·  "
              "CHINA 'FIRES SPACE WEAPON AT MISSILE'")
    tick_font = load(SANS_BOLD, 14)
    tick_lines = wrap(draw, ticker, tick_font, WIDTH - 24)
    band_h = 12 + len(tick_lines) * 19 + 10
    band_y = CANVAS - MARGIN - band_h - 4
    draw.rectangle([MARGIN, band_y, CANVAS - MARGIN, band_y + band_h],
                   fill=TICKER_BG)
    ty = band_y + 10
    for line in tick_lines:
        lw = draw.textlength(line, font=tick_font)
        draw.text(((CANVAS - lw) / 2, ty), line, font=tick_font,
                  fill=TICKER_FG)
        ty += 19

    out = HERE / "entry.png"
    page.save(out, optimize=True)
    print(f"{out} {out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
