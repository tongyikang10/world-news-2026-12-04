#!/usr/bin/env python3
"""Render 'The World in One Day' — a newspaper front page for Friday, 4 December 2026.

Draws a 1024x1024 PNG with Pillow: masthead, one lead story, four mid-page
stories in two columns, and a bottom strip story. Each story card carries a
coloured top bar, a region/field label, a serif headline, a short body and a
small geometric icon drawn from primitives. All six stories were reported on
4 December 2026 (see the footer sources line).
"""

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 243, 234)
INK = (26, 26, 26)
MUTED = (92, 86, 76)
RULE = (26, 26, 26)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap: returns list of lines that fit max_w pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- icons
# Small geometric marks, one per story, drawn inside a (x, y, s) square.

def icon_scales(d, x, y, s, c):
    cx = x + s // 2
    d.line([(cx, y + 4), (cx, y + s - 8)], fill=c, width=4)
    d.line([(x + 4, y + 10), (x + s - 4, y + 10)], fill=c, width=4)
    for px in (x + 8, x + s - 8):
        d.line([(px, y + 10), (px - 9, y + 26)], fill=c, width=3)
        d.line([(px, y + 10), (px + 9, y + 26)], fill=c, width=3)
        d.arc([px - 11, y + 20, px + 11, y + 36], 0, 180, fill=c, width=3)
    d.line([(cx - 12, y + s - 6), (cx + 12, y + s - 6)], fill=c, width=4)


def icon_train(d, x, y, s, c):
    d.rounded_rectangle([x + 4, y + 6, x + s - 4, y + s - 14], 6, outline=c, width=4)
    d.rectangle([x + 10, y + 12, x + s - 10, y + 24], fill=c)
    for wx in (x + 12, x + s - 16):
        d.ellipse([wx, y + s - 14, wx + 8, y + s - 6], fill=c)
    d.line([(x, y + s - 3), (x + s, y + s - 3)], fill=c, width=3)


def icon_chart(d, x, y, s, c):
    pts = [(x + 2, y + 8), (x + s * 0.35, y + 14), (x + s * 0.55, y + s - 16),
           (x + s * 0.8, y + s - 22), (x + s - 2, y + s - 10)]
    d.line(pts, fill=c, width=4, joint="curve")
    ax, ay = pts[-1]
    d.polygon([(ax, ay), (ax - 12, ay - 1), (ax - 4, ay - 10)], fill=c)
    d.line([(x, y + s - 4), (x + s, y + s - 4)], fill=c, width=3)


def icon_globe(d, x, y, s, c):
    d.ellipse([x + 3, y + 3, x + s - 3, y + s - 3], outline=c, width=4)
    d.ellipse([x + s * 0.32, y + 3, x + s * 0.68, y + s - 3], outline=c, width=3)
    d.line([(x + 3, y + s // 2), (x + s - 3, y + s // 2)], fill=c, width=3)


def icon_euro(d, x, y, s, c):
    f = font(SERIF_B, int(s * 0.95))
    d.text((x + 2, y - 4), "€", font=f, fill=c)


def icon_yen(d, x, y, s, c):
    f = font(SERIF_B, int(s * 0.95))
    d.text((x + 2, y - 4), "¥", font=f, fill=c)
    d.line([(x + 2, y + s - 4), (x + s - 4, y + 4)], fill=c, width=4)


ICONS = {"scales": icon_scales, "train": icon_train, "chart": icon_chart,
         "globe": icon_globe, "euro": icon_euro, "yen": icon_yen}

# ---------------------------------------------------------------- stories

LEAD = {
    "label": "SEOUL · LAW & POLITICS",
    "color": (154, 32, 40),
    "icon": "scales",
    "headline": "Ex-president Yoon's drone-case sentence cut to 23 years",
    "body": ("A Seoul appeals court on Friday cut Yoon Suk Yeol's term from "
             "30 to 23 years for ordering drone flights over North Korea to "
             "create a pretext for his 2024 martial-law bid."),
}

STORIES = [
    {
        "label": "PYONGYANG · DIPLOMACY",
        "color": (32, 74, 135),
        "icon": "train",
        "headline": "Kim Jong Un home after first China state visit in 44 years",
        "body": ("He returned by train early Friday from a Dec 1–3 state "
                 "visit to Beijing, the first by a North Korean leader "
                 "since 1982."),
    },
    {
        "label": "GLOBAL MARKETS · CRYPTO",
        "color": (176, 96, 16),
        "icon": "chart",
        "headline": "Bitcoin stuck near 2-year low as NSA encryption alarm bites",
        "body": ("Near $52,000 on Friday — close to a two-year low — after "
                 "the NSA urged a rush to post-quantum encryption. $1.7B "
                 "liquidated in 24 hours."),
    },
    {
        "label": "MONTEVIDEO · TRADE",
        "color": (28, 110, 74),
        "icon": "globe",
        "headline": "Mercosur summit opens amid Brazil–Argentina rift",
        "body": ("Leaders met in Montevideo on Friday as Brazil warned it "
                 "may strike trade deals alone. Argentina takes over the "
                 "bloc's rotating presidency."),
    },
    {
        "label": "ROME · EUROPE",
        "color": (84, 52, 140),
        "icon": "euro",
        "headline": "Meloni presses von der Leyen for 'balanced' EU budget deal",
        "body": ("Italy's PM told the EU chief in Rome on Friday: no backing "
                 "for the 2028–34 budget unless farm and cohesion funds "
                 "are protected."),
    },
]

STRIP = {
    "label": "TOKYO · BUSINESS",
    "color": (190, 60, 90),
    "icon": "yen",
    "headline": "Japan pulls plug on Cool Japan Fund after ¥54B losses",
    "body": ("Tokyo will shut the fund promoting anime, food and culture "
             "abroad early after ¥54 billion ($335M) in losses."),
}

FOOTER = ("Sources: Yonhap · Xinhua · Kyodo · KCNA · CNBC · ANSA · MercoPress "
          "— all reported Friday, 4 December 2026")


# ---------------------------------------------------------------- layout

PAD = 18
LABEL_H = 25
GAP = 6


def measure_card(d, w, story, head_size, body_size, icon_s):
    """Height a card needs so its wrapped headline and body fit inside."""
    hf = font(SERIF_B, head_size)
    bf = font(SANS, body_size)
    head_lines = wrap(d, story["headline"], hf, w - 2 * PAD - icon_s - 8)
    body_lines = wrap(d, story["body"], bf, w - 2 * PAD)
    return (PAD + LABEL_H + len(head_lines) * int(head_size * 1.12) + GAP
            + len(body_lines) * int(body_size * 1.2) + 10)


def card(d, x, y, w, h, story, head_size, body_size, icon_s):
    d.rectangle([x, y, x + w, y + h], outline=(190, 182, 166), width=2)
    d.rectangle([x, y, x + w, y + 10], fill=story["color"])
    lx = x + PAD
    ty = y + PAD
    d.text((lx, ty), story["label"], font=font(SANS_B, 18), fill=story["color"])
    ICONS[story["icon"]](d, x + w - PAD - icon_s, y + 16, icon_s, story["color"])
    ty += LABEL_H
    hf = font(SERIF_B, head_size)
    ty = draw_lines(d, lx, ty, wrap(d, story["headline"], hf, w - 2 * PAD - icon_s - 8),
                    hf, INK, int(head_size * 1.12))
    ty += GAP
    bf = font(SANS, body_size)
    draw_lines(d, lx, ty, wrap(d, story["body"], bf, w - 2 * PAD), bf,
               (52, 48, 42), int(body_size * 1.2))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 40
    CW = W - 2 * M

    # masthead
    title = "The World in One Day"
    tf = font(SERIF_B, 56)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 20), title, font=tf, fill=INK)
    d.line([(M, 90), (W - M, 90)], fill=RULE, width=3)
    dateline = "Friday, 4 December 2026  ·  Six stories that shaped the day"
    df = font(SANS_B, 20)
    dw = d.textlength(dateline, font=df)
    d.text(((W - dw) / 2, 98), dateline, font=df, fill=MUTED)
    d.line([(M, 126), (W - M, 126)], fill=RULE, width=1)

    y = 140
    # lead story (full width)
    lh = measure_card(d, CW, LEAD, 38, 24, 48)
    card(d, M, y, CW, lh, LEAD, 38, 24, 48)
    y += lh + 10

    # two-column rows; each row is as tall as its taller card
    col_w = (CW - 16) // 2
    for left, right in ((STORIES[0], STORIES[1]), (STORIES[2], STORIES[3])):
        rh = max(measure_card(d, col_w, left, 26, 21, 40),
                 measure_card(d, col_w, right, 26, 21, 40))
        card(d, M, y, col_w, rh, left, 26, 21, 40)
        card(d, M + col_w + 16, y, col_w, rh, right, 26, 21, 40)
        y += rh + 10

    # bottom strip
    sh = measure_card(d, CW, STRIP, 28, 21, 38)
    card(d, M, y, CW, sh, STRIP, 28, 21, 38)
    y += sh

    # footer
    ff = font(SANS, 17)
    fw = d.textlength(FOOTER, font=ff)
    d.text(((W - fw) / 2, H - 30), FOOTER, font=ff, fill=MUTED)
    print("content ends at", y, "of", H)

    img.save("entry.png", "PNG")
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
