#!/usr/bin/env python3
"""THE DAILY SUMMARY — front page for Saturday, 5 December 2026.

Draws a 1024x1024 newspaper front page with PIL, summing up the world's
news of 5 December 2026: the U.S. F-16 crash near the Strait of Hormuz,
Russian strikes on Kyiv, the Fujian tunnel fire, the Reko Diq mine attack,
China's Tianwen-2 asteroid sampling, and the MI6 chief's AI warning.

Writes entry.png to $MAKEFUN_OUTPUT_DIR (or /output) and, when writable,
a copy next to this script. No network, no randomness: two runs produce
identical bytes.
"""

import os

from PIL import Image, ImageDraw, ImageFont

WIDTH = 1024
HEIGHT = 1024
MARGIN = 44

PAPER = (248, 244, 233)
INK = (24, 24, 22)
SOFT_INK = (74, 70, 62)
RULE = (24, 24, 22)
ACCENT = (139, 26, 26)
KICKER_BLUE = (31, 68, 110)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def load_font(path, size):
    """Return a TrueType font, falling back to PIL's default bitmap font."""
    try:
        return ImageFont.truetype(path, size)
    except (OSError, IOError):
        return ImageFont.load_default()


def wrap(draw, text, font, max_width):
    """Split text into lines that fit max_width, word by word."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            trial = current + " " + word
            if draw.textlength(trial, font=font) <= max_width:
                current = trial
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def draw_lines(draw, lines, x, y, font, fill, leading):
    """Draw wrapped lines, returning the y below the last line."""
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def rule(draw, y, weight=2, x0=None, x1=None):
    x0 = MARGIN if x0 is None else x0
    x1 = WIDTH - MARGIN if x1 is None else x1
    draw.line([(x0, y), (x1, y)], fill=RULE, width=weight)
    return y + weight


def kicker(draw, text, x, y, size=15):
    font = load_font(SANS_BOLD, size)
    draw.text((x, y), text, font=font, fill=ACCENT)
    return y + size + 6


def headline(draw, text, x, y, width, size=30, max_lines=3):
    font = load_font(SERIF_BOLD, size)
    lines = wrap(draw, text, font, width)[:max_lines]
    return draw_lines(draw, lines, x, y, font, INK, size + 6)


def body(draw, text, x, y, width, size=19, max_lines=5):
    font = load_font(SERIF, size)
    lines = wrap(draw, text, font, width)[:max_lines]
    return draw_lines(draw, lines, x, y, font, INK, size + 6)


def story(draw, x, y, width, tag, head, text, head_size=21, body_lines=3):
    y = kicker(draw, tag, x, y)
    y = headline(draw, head, x, y, width, size=head_size, max_lines=2)
    y = body(draw, text, x, y + 4, width, size=17, max_lines=body_lines)
    return y + 4


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(image)

    # --- Top date line -------------------------------------------------
    small = load_font(SANS, 16)
    small_bold = load_font(SANS_BOLD, 16)
    draw.text((MARGIN, 26), "SATURDAY, 5 DECEMBER 2026", font=small_bold, fill=INK)
    right = "WORLD NEWS  •  ONE PAGE"
    draw.text((WIDTH - MARGIN - draw.textlength(right, font=small), 26),
              right, font=small, fill=SOFT_INK)
    rule(draw, 52, weight=2)

    # --- Masthead -------------------------------------------------------
    mast = load_font(SERIF_BOLD, 62)
    title = "THE DAILY SUMMARY"
    tw = draw.textlength(title, font=mast)
    draw.text(((WIDTH - tw) / 2, 62), title, font=mast, fill=INK)
    rule(draw, 140, weight=5)
    rule(draw, 148, weight=1)

    tag = load_font(SERIF, 20)
    tagline = "The world's news of Saturday, 5 December 2026, in one page."
    tw = draw.textlength(tagline, font=tag)
    draw.text(((WIDTH - tw) / 2, 158), tagline, font=tag, fill=SOFT_INK)

    # --- Lead story: Hormuz -------------------------------------------
    y = 196
    y = kicker(draw, "LEAD  •  U.S.–IRAN TENSIONS", MARGIN, y, size=18)
    y = headline(draw, "U.S. F-16 crashes near Strait of Hormuz; pilot rescued",
                 MARGIN, y, WIDTH - 2 * MARGIN, size=38, max_lines=2)
    y = body(draw,
             "A U.S. Air Force F-16 crashed in the Strait of Hormuz on Friday, "
             "and its pilot was rescued by an unmanned U.S. naval vessel. Iran "
             "claimed the jet was shot down by another American F-16; Washington "
             "has not confirmed that account.",
             MARGIN, y + 6, WIDTH - 2 * MARGIN, size=19, max_lines=3)
    rule(draw, y + 14, weight=2)

    # --- Two columns of stories ----------------------------------------
    col_w = (WIDTH - 2 * MARGIN - 28) // 2
    left_x = MARGIN
    right_x = MARGIN + col_w + 28
    top = y + 30

    ly = story(draw, left_x, top, col_w,
               "UKRAINE",
               "Russian strikes hit Kyiv and a Dnipro dam; at least 12 killed",
               "Missile and drone attacks killed at least 12 people across "
               "Ukraine on Friday and Saturday, officials said. Strikes hit Kyiv "
               "and a dam on the Dnipro river.")
    ly = story(draw, left_x, ly + 8, col_w,
               "CHINA",
               "Truck fire in Fujian tunnel kills 26",
               "A truck fire inside a highway tunnel in China's Fujian province "
               "killed at least 26 people, state media reported.")

    ry = story(draw, right_x, top, col_w,
               "PAKISTAN",
               "Gunmen attack Reko Diq mine; eight killed, hostages taken",
               "Gunmen attacked the Reko Diq copper-and-gold mine in "
               "Balochistan, killing eight people and taking hostages, "
               "including two Australians.")
    ry = story(draw, right_x, ry + 8, col_w,
               "SPACE",
               "China's Tianwen-2 samples an asteroid for the first time",
               "The Tianwen-2 probe collected samples from the near-Earth "
               "asteroid Kamo'oalewa, the smallest body ever sampled. The "
               "samples return in 2027.")
    ry = story(draw, right_x, ry + 8, col_w,
               "TECHNOLOGY",
               "MI6 chief warns of 'potentially catastrophic' AI risks",
               "The head of MI6 warned of the dangers of artificial "
               "intelligence and urged a crisis hotline between the West and "
               "China, speaking at the Doha Forum.")

    # --- In brief -------------------------------------------------------
    y = max(ly, ry) + 8
    rule(draw, y, weight=2)
    y += 10
    brief_font = load_font(SANS_BOLD, 16)
    draw.text((MARGIN, y), "IN BRIEF", font=brief_font, fill=KICKER_BLUE)
    y += 26
    brief_w = (WIDTH - 2 * MARGIN - 2 * 24) // 3
    briefs = [
        ("WASHINGTON", "Trump names Mike Waltz White House press secretary, "
         "from 1 January."),
        ("MARKETS", "Nvidia misses its SEC filing deadline; S&P 500 −1.5%, "
         "Nasdaq −2.4%."),
        ("TUNISIA", "Boat sinks off Tunisia; at least 23 migrants die, four "
         "of them children."),
    ]
    bx = MARGIN
    bottom = y
    for tag_text, text in briefs:
        by = kicker(draw, tag_text, bx, y, size=14)
        by = body(draw, text, bx, by, brief_w, size=15, max_lines=2)
        bottom = max(bottom, by)
        bx += brief_w + 24

    # --- Footer ---------------------------------------------------------
    foot = load_font(SANS, 14)
    left = "All events reported on 5 December 2026."
    draw.text((MARGIN, HEIGHT - 24), left, font=foot, fill=SOFT_INK)
    right = "Sources: Reuters, BBC, AP"
    draw.text((WIDTH - MARGIN - draw.textlength(right, font=foot), HEIGHT - 24),
              right, font=foot, fill=SOFT_INK)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    image.save(os.path.join(out_dir, "entry.png"), "PNG")
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        image.save(os.path.join(here, "entry.png"), "PNG")
    except OSError:
        pass


if __name__ == "__main__":
    main()
