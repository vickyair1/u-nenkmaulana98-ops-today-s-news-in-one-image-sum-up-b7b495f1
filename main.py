"""Sunday 6 December 2026 in one page.

Renders a 1024x1024 newspaper front page to /output/entry.png.
Every story on the page was reported on Sunday 6 December 2026 (UTC)
or is a Sunday event; older items sit in a labelled background strip
with their true dates. Sources are printed on the page.
Deterministic: no clock, no randomness, no network.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (250, 246, 236)
INK = (24, 26, 34)
NAVY = (16, 32, 64)
GOLD = (201, 152, 46)
RED = (178, 34, 34)
TEAL = (18, 110, 110)
GREY = (96, 100, 110)
CARD = (255, 253, 248)
LINE = (214, 206, 188)

FONT_DIRS = ["/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/truetype/"]


def font(name, size):
    # Font sizes must be whole points: some Pillow builds reject
    # fractional sizes in truetype/load_default and exit the run.
    size = int(round(size))
    for d in FONT_DIRS:
        p = d + name
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


SERIF_B = "DejaVuSerif-Bold.ttf"
SERIF = "DejaVuSerif.ttf"
SANS_B = "DejaVuSans-Bold.ttf"
SANS = "DejaVuSans.ttf"


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, max_w, leading, fill=INK, max_lines=None):
    lines = wrap(draw, text, fnt, max_w)
    if max_lines:
        lines = lines[:max_lines]
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def badge(draw, x_right, y, label, fill):
    f = font(SANS_B, 13)
    w = draw.textlength(label, font=f) + 16
    draw.rounded_rectangle([x_right - w, y, x_right, y + 22], 5, fill=fill)
    draw.text((x_right - w + 8, y + 4), label, font=f, fill=(255, 255, 255))
    return w


def card_frame(draw, x, y, w, h):
    draw.rounded_rectangle([x, y, x + w, y + h], 8, fill=CARD, outline=LINE, width=2)


def scene_knesset(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(30, 44, 84))
    cx, cy = x + w - 78, y + 62
    draw.ellipse([cx - 44, cy - 44, cx + 44, cy + 44], fill=(246, 240, 220), outline=GOLD, width=4)
    draw.line([cx, cy, cx, cy - 30], fill=INK, width=5)
    draw.line([cx, cy, cx + 24, cy + 10], fill=RED, width=5)
    bx, by = x + 26, y + h - 26
    draw.rectangle([bx, by - 66, bx + 190, by], fill=(226, 216, 192))
    for i in range(5):
        cxp = bx + 18 + i * 38
        draw.rectangle([cxp, by - 54, cxp + 12, by], fill=(120, 108, 84))
    draw.polygon([(bx - 8, by - 66), (bx + 198, by - 66), (bx + 95, by - 92)], fill=(150, 60, 50))
    total_w = w - 52
    segs = [(48, TEAL, "48"), (7, GOLD, "UTJ 7"), (8, (120, 140, 180), "Ra'am 8"), (57, (70, 76, 92), "others 57")]
    sx = x + 26
    for n, col, _ in segs:
        sw = total_w * n / 120
        draw.rectangle([sx, y + h - 18, sx + sw, y + h - 6], fill=col)
        sx += sw
    mx = x + 26 + total_w * 61 / 120
    draw.line([mx, y + h - 24, mx, y + h - 2], fill=RED, width=3)
    draw.text((mx + 4, y + h - 24), "61", font=font(SANS_B, 13), fill=RED)


def scene_marbles(draw, x, y, w, h):
    stripes = [(206, 17, 38), (255, 255, 255), (17, 34, 140), (255, 255, 255), (59, 140, 60)]
    sh = h // len(stripes)
    for i, c in enumerate(stripes):
        draw.rectangle([x, y + i * sh, x + w, y + (i + 1) * sh], fill=c)
    for i in range(4):
        cx = x + 46 + i * (w - 80) // 3
        cy = y + h - 34
        draw.ellipse([cx - 17, cy - 17, cx + 17, cy + 17], fill=(24, 24, 28))
        draw.ellipse([cx - 6, cy - 9, cx + 1, cy - 2], fill=(120, 124, 140))


def scene_f1(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(18, 20, 30))
    for i in range(8):
        for j in range(2):
            if (i + j) % 2 == 0:
                draw.rectangle([x + i * w // 8, y, x + (i + 1) * w // 8, y + 16], fill=(240, 240, 240))
    gy = y + h - 12
    draw.line([x + 10, gy + 8, x + w - 10, gy + 8], fill=(240, 240, 240), width=3)
    carx = x + w // 2 - 70
    draw.polygon([(carx, gy), (carx + 46, gy - 10), (carx + 94, gy - 10), (carx + 140, gy)], fill=(30, 80, 190))
    draw.rectangle([carx + 60, gy - 18, carx + 82, gy - 8], fill=(30, 80, 190))
    draw.rectangle([carx - 6, gy - 16, carx + 3, gy - 2], fill=RED)
    for wx in (carx + 20, carx + 114):
        draw.ellipse([wx - 9, gy - 5, wx + 9, gy + 12], fill=(10, 10, 12), outline=(200, 200, 200), width=2)
    draw.text((x + 14, y + 20), "HADJAR 1:23.956", font=font(SANS_B, 14), fill=(255, 210, 90))


def scene_mine(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(196, 160, 110))
    draw.polygon([(x, y + h), (x + w * 0.4, y + 14), (x + w * 0.75, y + h)], fill=(140, 104, 66))
    draw.polygon([(x + w * 0.45, y + h), (x + w * 0.8, y + 30), (x + w, y + h)], fill=(112, 82, 52))
    gx = x + w // 2 - 40
    draw.rectangle([gx, y + h - 46, gx + 80, y + h - 8], outline=(40, 32, 24), width=4)
    draw.line([gx, y + h - 46, gx + 80, y + h - 8], fill=(40, 32, 24), width=3)
    draw.line([gx + 80, y + h - 46, gx, y + h - 8], fill=(40, 32, 24), width=3)


def scene_grid(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(22, 26, 44))
    px = x + w // 2
    draw.line([px, y + 8, px, y + h - 6], fill=(170, 178, 196), width=4)
    draw.line([px - 46, y + 20, px + 46, y + 20], fill=(170, 178, 196), width=4)
    draw.line([px - 46, y + 20, px, y + 52], fill=(120, 128, 148), width=2)
    draw.line([px + 46, y + 20, px, y + 52], fill=(120, 128, 148), width=2)
    draw.line([x + 6, y + 16, px - 46, y + 20], fill=(90, 98, 120), width=2)
    draw.line([px + 46, y + 20, x + w - 6, y + 16], fill=(90, 98, 120), width=2)
    for i, wx in enumerate(range(x + 14, x + w - 14, 26)):
        lit = (i % 3 == 0)
        draw.rectangle([wx, y + h - 26, wx + 12, y + h - 12], fill=(255, 206, 84) if lit else (52, 58, 80))


def scene_tanker(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(30, 90, 130))
    draw.rectangle([x, y, x + w, y + 30], fill=(150, 170, 190))
    sy = y + h - 34
    draw.polygon([(x + 24, sy), (x + w - 24, sy), (x + w - 52, sy + 20), (x + 52, sy + 20)], fill=(34, 38, 48))
    draw.rectangle([x + w - 84, sy - 26, x + w - 56, sy], fill=(220, 220, 220))
    for i in range(4):
        tx = x + 44 + i * 52
        draw.rectangle([tx, sy - 14, tx + 38, sy], fill=(180, 60, 40))
    draw.ellipse([x + 60, y + 12, x + 96, y + 34], fill=(90, 96, 108))
    draw.ellipse([x + 84, y + 4, x + 128, y + 30], fill=(70, 76, 90))


def scene_tunnel(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(88, 92, 102))
    cx = x + w // 2
    draw.pieslice([cx - 84, y + 6, cx + 84, y + h + 66], 180, 360, fill=(26, 26, 30))
    draw.rectangle([cx - 84, y + h // 2 + 24, cx + 84, y + h], fill=(26, 26, 30))
    draw.ellipse([cx - 20, y + h - 44, cx + 22, y + h - 6], fill=(226, 120, 40))
    draw.ellipse([cx - 10, y + h - 36, cx + 12, y + h - 12], fill=(246, 190, 70))
    draw.ellipse([cx - 34, y + 12, cx + 30, y + 44], fill=(120, 124, 134))


def scene_g20(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(240, 234, 218))
    ty = y + h - 12
    draw.rectangle([x + 20, ty, x + w - 20, ty + 7], fill=(90, 70, 50))
    flags = [(0, 120, 60), (170, 30, 40), (30, 60, 150), (240, 180, 30), (20, 20, 24)]
    for i, c in enumerate(flags):
        fx = x + 90 + i * (w - 120) // 4
        draw.line([fx, ty, fx, ty - 26], fill=(60, 56, 48), width=3)
        draw.rectangle([fx, ty - 26, fx + 22, ty - 13], fill=c)
    draw.text((x + 12, y + 4), "G20", font=font(SERIF_B, 22), fill=NAVY)


def scene_chess(draw, x, y, w, h):
    sq = min(w, h) // 8
    ox, oy = x + (w - sq * 8) // 2, y + (h - sq * 8) // 2
    for r in range(8):
        for c in range(8):
            col = (238, 228, 204) if (r + c) % 2 == 0 else (110, 84, 58)
            draw.rectangle([ox + c * sq, oy + r * sq, ox + (c + 1) * sq, oy + (r + 1) * sq], fill=col)
    kx, ky = ox + sq * 4 + sq // 2, oy + sq * 3 + sq // 2
    draw.ellipse([kx - 9, ky - 12, kx + 9, ky + 6], fill=(250, 250, 250), outline=INK, width=2)
    draw.line([kx, ky - 16, kx, ky - 8], fill=INK, width=3)
    draw.line([kx - 4, ky - 13, kx + 4, ky - 13], fill=INK, width=3)


def story_card(draw, x, y, w, h, kicker, head, body, src, tag, tag_fill, scene, scene_h=50, head_size=17.5, body_size=12.5, body_lines=3):
    card_frame(draw, x, y, w, h)
    scene(draw, x + 8, y + 8, w - 16, scene_h)
    badge(draw, x + w - 8, y + 8, tag, tag_fill)
    cy = y + scene_h + 13
    draw.text((x + 12, cy), kicker, font=font(SANS_B, 12), fill=RED)
    cy += 16
    cy = text_block(draw, x + 12, cy, head, font(SERIF_B, head_size), w - 24, head_size + 3.5, max_lines=2)
    cy += 3
    cy = text_block(draw, x + 12, cy, body, font(SANS, body_size), w - 24, body_size + 3, max_lines=body_lines)
    draw.text((x + 12, y + h - 22), src, font=font(SANS_B, 11.5), fill=TEAL)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 24

    d.rectangle([0, 0, W, 118], fill=NAVY)
    d.text((M, 12), "THE SUNDAY WORLD · ONE PAGE, ONE DAY", font=font(SANS_B, 15), fill=GOLD)
    rt = "9 SUNDAY STORIES · ALL SOURCED · TIMES UTC"
    d.text((W - M - d.textlength(rt, font=font(SANS_B, 15)), 12), rt, font=font(SANS_B, 15), fill=(210, 218, 235))
    d.text((M, 34), "Sunday 6 December 2026", font=font(SERIF_B, 46), fill=(255, 255, 255))
    d.text((M, 92), "Israel's midnight deadline · Gambia verdict tonight · F1 finale day · Ukraine rations power", font=font(SANS_B, 15), fill=(255, 222, 150))

    stats = [("61", "seats to govern Israel"), ("1.15M", "Gambia marble ballots"), ("8", "Reko Diq hostages dead"),
             ("13", "Ukrainian regions struck"), ("26", "dead in Fujian tunnel"), ("58", "laps in today's F1 finale")]
    ny = 130
    d.rectangle([M, ny, W - M, ny + 58], fill=CARD, outline=LINE, width=2)
    sw = (W - 2 * M) / 6
    for i, (num, lab) in enumerate(stats):
        cx = M + i * sw + 12
        d.text((cx, ny + 6), num, font=font(SERIF_B, 26), fill=NAVY)
        text_block(d, cx, ny + 38, lab, font(SANS, 11), sw - 16, 13, fill=GREY, max_lines=1)
        if i:
            d.line([M + i * sw, ny + 8, M + i * sw, ny + 50], fill=LINE, width=2)

    ly = 200
    lw = 584
    card_frame(d, M, ly, lw, 318)
    scene_knesset(d, M + 10, ly + 10, lw - 20, 88)
    badge(d, M + lw - 10, ly + 10, "LEAD · DEADLINE MIDNIGHT", RED)
    cy = ly + 106
    d.text((M + 14, cy), "ISRAEL · POLITICS", font=font(SANS_B, 13), fill=RED)
    cy += 20
    cy = text_block(d, M + 14, cy, "Israel's government clock runs out at midnight", font(SERIF_B, 26), lw - 28, 30, max_lines=2)
    cy += 4
    cy = text_block(d, M + 14, cy,
                    "Gadi Eisenkot's mandate expires at midnight Sunday. Israeli media say the former army chief "
                    "will tell President Herzog today he has a government — no extension — on his 48-seat change "
                    "bloc, with ultra-Orthodox UTJ talks in play. A Knesset vote follows within a week.",
                    font(SANS, 13.5), lw - 28, 17, max_lines=4)
    cy += 5
    cy = text_block(d, M + 14, cy,
                    "WHY IT MATTERS  61 of 120 seats make a majority. Miss tonight and the mandate passes to another "
                    "lawmaker — or Israel heads back to elections.",
                    font(SANS, 12.5), lw - 28, 15.5, fill=(70, 74, 86), max_lines=2)
    d.text((M + 14, ly + 318 - 24), "Reuters · The Guardian · JTA — 6 Dec 2026", font=font(SANS_B, 12.5), fill=TEAL)

    rx = M + lw + 12
    rw = W - M - rx
    story_card(d, rx, ly, rw, 155, "GAMBIA · AFRICA", "Gambia verdict due tonight",
               "Counting ran through the night; final results are due Sunday night. Barrow, seeking a "
               "third term, was favoured at 37.9% to Darboe's 24.2% in a November survey.",
               "Reuters · AP — 6 Dec 2026", "RESULT TONIGHT", TEAL, scene_marbles, 40, 16, 11.5, 3)
    story_card(d, rx, ly + 163, rw, 155, "ABU DHABI · SPORT", "Hadjar's first pole, finale today",
               "Hadjar starts today's finale from his maiden pole (1:23.956), champion Antonelli alongside "
               "— F1's youngest front row. Lights out 13:00 UTC; third in both titles is still live.",
               "Formula1.com · Reuters — 6 Dec 2026", "RACE 13:00 UTC", NAVY, scene_f1, 40, 16, 11.5, 3)

    gy = ly + 328
    gw = (W - 2 * M - 24) // 3
    row1 = [
        ("REKO DIQ · PAKISTAN", "Siege over: 8 hostages dead, mine shut",
         "Ended Sunday: all 7 gunmen dead, 1,000+ evacuated, but 8 hostages killed — an Australian, "
         "two South Africans, five Pakistanis.",
         "ANI · Al Jazeera — 6 Dec 2026", "SIEGE ENDED", RED, scene_mine),
        ("UKRAINE · EUROPE", "Sunday in the dark: power rationed",
         "Round-the-clock outages in most regions, Ukrenergo ordered, after strikes hit 13 regions, "
         "killed four, Kaniv hydro plant hit.",
         "Ukrenergo · Ukrinform — 6 Dec 2026", "CUTS ALL DAY", NAVY, scene_grid),
        ("HORMUZ · MIDDLE EAST", "Strait on alert after 24 hours of attacks",
         "UKMTO logged four vessel attacks in a day off the UAE, incl. a projectile fire off "
         "Fujairah injuring crew. Iran says it seized a US vessel.",
         "UKMTO · Anadolu — 6 Dec 2026", "STRAIT ALERT", TEAL, scene_tanker),
    ]
    row2 = [
        ("FUJIAN · CHINA", "Tunnel-fire probe: 26 dead, drivers held",
         "The State Council took over the probe Sunday into the Jikeng blaze that killed 26, most "
         "on a bus behind a burning truck. Both drivers held.",
         "CCTV · Xinhua · AFP — 6 Dec 2026", "PROBE OPENS", RED, scene_tunnel),
        ("MIAMI · DIPLOMACY", "G20 guest list sparks a row",
         "Nigeria and Kenya are the only African states among 15 guests at the Dec 14–15 Miami "
         "summit. A US firm disputes Tinubu's invite; Abuja says it is real.",
         "The Nation · Capital FM — 6 Dec 2026", "SUMMIT DEC 14", NAVY, scene_g20),
        ("GENEVA · SPORT", "Game 10: champion must win to survive",
         "Sindarov leads Gukesh 5½–3½. Game 10 starts 14:00 UTC, Gukesh on White: four draws would "
         "nearly seal it, so the champion needs wins.",
         "FIDE · Chess.com — 6 Dec 2026", "GAME 10 TODAY", TEAL, scene_chess),
    ]
    for i, (k, hd, bd, src, tag, tf, sc) in enumerate(row1):
        story_card(d, M + i * (gw + 12), gy, gw, 193, k, hd, bd, src, tag, tf, sc)
    for i, (k, hd, bd, src, tag, tf, sc) in enumerate(row2):
        story_card(d, M + i * (gw + 12), gy + 201, gw, 193, k, hd, bd, src, tag, tf, sc)

    by = gy + 402
    d.rectangle([M, by, W - M, by + 56], fill=(238, 232, 216), outline=LINE, width=2)
    d.text((M + 12, by + 7), "BACKGROUND — EARLIER DAYS, TRUE DATES", font=font(SANS_B, 12.5), fill=RED)
    text_block(d, M + 12, by + 26,
               "Sat 5 Dec: Fort Hood killer Nidal Hasan executed by firing squad (AP).   Fri 4 Dec: US F-16 down off Oman, "
               "pilot rescued by drone boat (CENTCOM).   Sat 5 Dec: India names five-judge bench on election-commissioner "
               "law, hearing Dec 8 (Live Law).   Wed 2 Dec: Gaza storm floods 20,000 tents (Al Jazeera).",
               font(SANS, 12), W - 2 * M - 24, 15.5, fill=(64, 66, 76), max_lines=2)

    d.text((M, H - 26), "Every story above was reported on Sunday 6 December 2026 (UTC) or happens today; background is labelled with its true date. Running edition, as reported by 03:00 UTC.",
           font=font(SANS, 11), fill=GREY)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        out = os.path.join(out_dir, "entry.png")
    except OSError:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    os.chmod(out, 0o644)
    print("wrote", out)


if __name__ == "__main__":
    main()
