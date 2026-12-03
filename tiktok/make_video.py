"""Génère la vidéo TikTok 1080x1920 : cadeaux à droite, action GTA à gauche.

Usage : python3 make_video.py <dossier_icones> <sortie.mp4>
Pour changer un texte, modifie simplement la liste PAGES ci-dessous.
"""
import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ICONS, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/inter/"
def font(n, s): return ImageFont.truetype(F + n, s)
BLACK = lambda s: font("InterDisplay-Black.otf", s)
BLACKI = lambda s: font("InterDisplay-BlackItalic.otf", s)
BOLD = lambda s: font("Inter-Bold.otf", s)

# (titre, couleur, [(texte action, petite ligne, icône)])
PAGES = [
    ("TÉLÉPORTE-MOI", (0, 200, 255), [
        ("TP MONT CHILIAD", "au sommet de la montagne", "chiliad"),
        ("TP CAYO PERICO", "direction l'île", "tpcayo"),
        ("TP BASE", "retour à la base", "tpbase"),
        ("TP AÉROPORT", "direct sur le tarmac", "tpaero"),
        ("TP CIEL", "chute libre", "tpciel"),
        ("TP ALÉATOIRE", "n'importe où sur la map", "tpalea"),
        ("PRISON", "direct en cellule", "prison"),
        ("SORTIE DE PRISON", "libéré !", "sortieprison"),
    ]),
    ("DÉCLENCHE LE CHAOS", (255, 60, 60), [
        ("NUKE", "explosion nucléaire", "nuke"),
        ("MÉTÉORITE", "ça tombe du ciel", "meteorite"),
        ("TROU NOIR", "tout est aspiré", "trounoir"),
        ("HORDE DE ZOMBIES", "bonne chance...", "zombies"),
        ("SPAWN TANK", "un tank débarque", "tank"),
        ("SPAWN ALIEN", "invasion", "alien"),
        ("SPAWN SINGE", "un singe sauvage", "singe"),
        ("ROCKET", "envoyé en l'air", "rocket"),
    ]),
    ("SABOTE MA PARTIE", (255, 170, 0), [
        ("CHANGE VÉHICULE", "surprise...", "changeveh"),
        ("SUPPRIMER VÉHICULE", "à pied maintenant", "suppveh"),
        ("DÉTRUIRE VÉHICULE", "boum", "detveh"),
        ("FLIP", "véhicule retourné", "flip"),
        ("DEMI-TOUR", "dans l'autre sens", "demitour"),
        ("BIG JUMP", "saut géant", "bigjump"),
        ("TRAIN DANS LA FACE", "aïe", "train"),
        ("DANCE", "je danse en pleine partie", "dance"),
    ]),
    ("COMPTEUR DE WINS", (60, 230, 120), [
        ("+1 WIN", "", "p1"),
        ("+5 WINS", "", "p5"),
        ("+25 WINS", "", "p25"),
        ("+75 WINS", "", "p75"),
        ("-1 WIN", "", "m1"),
        ("-5 WINS", "", "m5"),
        ("-25 WINS", "", "m25"),
        ("-75 WINS", "", "m75"),
    ]),
    ("BONUS", (200, 90, 255), [
        ("+10", "", "p10"),
        ("-10", "", "m10"),
        ("X2", "", "x2"),
        ("X50", "", "x50"),
        ("ROUE DU JOUR", "tourne la roue", "coeur"),
        ("MUTE", "je me tais", "mute"),
        ("DÉMUTE", "je reparle", "demute"),
        ("ALT + F4", "tu as perdu", "altf4"),
        ("TG", "", "tg"),
    ]),
]

INTRO, PAGE, OUTRO = 2.6, 4.2, 2.8
TOTAL = INTRO + PAGE * len(PAGES) + OUTRO

icons = {}
def icon(name, size):
    k = (name, size)
    if k not in icons:
        icons[k] = Image.open(f"{ICONS}/{name}.png").convert("RGBA").resize((size, size), Image.LANCZOS)
    return icons[k]

def ease_out_back(x):
    x = min(max(x, 0), 1); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def ease_out(x):
    x = min(max(x, 0), 1); return 1 - (1 - x) ** 3

# --- fond animé (pré-calculé en petite taille puis agrandi) ---
def background(t, accent):
    g = Image.new("RGB", (54, 96))
    px = g.load()
    for y in range(96):
        for x in range(54):
            v = 0.5 + 0.5 * math.sin(x * 0.12 + y * 0.07 + t * 0.9)
            w = 0.5 + 0.5 * math.sin(-x * 0.09 + y * 0.05 - t * 0.6)
            r = int(12 + accent[0] * 0.22 * v + 40 * w * 0.3)
            gg = int(8 + accent[1] * 0.18 * v)
            b = int(28 + accent[2] * 0.22 * v + 50 * w)
            px[x, y] = (min(r, 255), min(gg, 255), min(b, 255))
    bg = g.resize((W, H), Image.BICUBIC)
    # bandes diagonales
    d = ImageDraw.Draw(bg, "RGBA")
    off = int(t * 80) % 160
    for i in range(-20, 30):
        x0 = i * 160 + off
        d.polygon([(x0, 0), (x0 + 50, 0), (x0 + 50 - H // 2, H), (x0 - H // 2, H)], fill=(255, 255, 255, 7))
    return bg

def text_center(d, y, s, f, fill, stroke=0, sfill=(0, 0, 0)):
    w = d.textlength(s, font=f)
    d.text(((W - w) / 2, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)

def glow_text(img, y, s, f, fill, glow):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    text_center(d, y, s, f, glow + (255,), stroke=10, sfill=glow + (255,))
    layer = layer.filter(ImageFilter.GaussianBlur(18))
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    text_center(d, y, s, f, fill, stroke=6, sfill=(0, 0, 0))

def fit(d, s, fn, size, maxw):
    while d.textlength(s, font=fn(size)) > maxw and size > 30:
        size -= 2
    return fn(size)

# --- page de cadeaux ---
TOP, BOT = 360, 1560
ROW_X0, ROW_X1 = 50, 930        # garde la marge droite libre pour les boutons TikTok
def draw_page(img, title, accent, rows, lt):
    d = ImageDraw.Draw(img, "RGBA")
    # bandeau titre
    a = ease_out(lt / 0.35)
    bx = int(-W * (1 - a))
    d.rounded_rectangle((bx + 40, 190, bx + W - 40, 320), 30, fill=accent + (235,))
    f = fit(d, title, BLACKI, 92, W - 140)
    tw = d.textlength(title, font=f)
    d.text((bx + (W - tw) / 2, 205), title, font=f, fill=(255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0))
    hf = BOLD(34)
    hw = d.textlength("CE QUI M'ARRIVE   ◀   TON CADEAU", font=hf)
    d.text(((W - hw) / 2 - 20, TOP - 20), "CE QUI M'ARRIVE   ◀   TON CADEAU", font=hf, fill=(255, 255, 255, int(200 * a)))

    n = len(rows)
    gap = (BOT - TOP - 30) / n
    rh = min(126, gap - 12)
    isz = int(rh * 1.3)
    for i, (name, sub, ic) in enumerate(rows):
        st = 0.25 + i * 0.11
        p = ease_out_back((lt - st) / 0.45)
        if lt < st:
            continue
        cy = TOP + 40 + gap * i + gap / 2
        y0, y1 = cy - rh / 2, cy + rh / 2
        dx = (1 - ease_out((lt - st) / 0.4)) * -600
        # carte
        d.rounded_rectangle((ROW_X0 + dx, y0, ROW_X1 - 170 + dx, y1), 26, fill=(0, 0, 0, 150), outline=accent + (255,), width=4)
        nf = fit(d, name, BLACK, 58 if not sub else 54, ROW_X1 - 170 - ROW_X0 - 110)
        ty = cy - (40 if sub else 32)
        d.text((ROW_X0 + 34 + dx, ty), name, font=nf, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
        if sub:
            d.text((ROW_X0 + 36 + dx, cy + 18), sub, font=BOLD(30), fill=accent + (255,))
        # flèche vers la gauche
        ax = ROW_X1 - 170 - 70 + dx
        d.polygon([(ax + 50, cy - 22), (ax + 50, cy + 22), (ax + 10, cy)], fill=accent + (255,))
        # cadeau (pop + petit rebond)
        cx = ROW_X1 - 70
        s = max(0.01, p) * (1 + 0.05 * math.sin(lt * 5 + i))
        r = int(rh * 0.62 * s)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(20, 10, 40, 200), outline=accent + (255,), width=4)
        sz = max(2, int(isz * s))
        im = icon(ic, sz)
        img.alpha_composite(im, (int(cx - sz / 2), int(cy - sz / 2)))

def draw_intro(img, lt):
    d = ImageDraw.Draw(img, "RGBA")
    p = ease_out_back(lt / 0.5)
    # cadeaux qui tournent autour
    names = ["chiliad", "nuke", "meteorite", "trounoir", "tank", "zombies", "flip", "rocket", "tpciel", "alien"]
    for k, nme in enumerate(names):
        ang = lt * 0.8 + k * 2 * math.pi / len(names)
        rx, ry = 430, 720
        x = W / 2 + rx * math.cos(ang); y = 960 + ry * math.sin(ang)
        sz = int(150 * min(1, lt / 0.6))
        if sz > 4:
            img.alpha_composite(icon(nme, sz), (int(x - sz / 2), int(y - sz / 2)))
    sc = max(p, 0.01)
    glow_text(img, 560, "LIVE GTA", BLACKI(int(150 * sc)), (255, 255, 255), (255, 40, 120))
    if lt > 0.35:
        glow_text(img, 830, "TU CONTRÔLES", BLACK(110), (255, 220, 0), (255, 120, 0))
        glow_text(img, 960, "MA PARTIE", BLACK(110), (255, 220, 0), (255, 120, 0))
    if lt > 0.8:
        glow_text(img, 1140, "avec tes cadeaux TikTok", BOLD(62), (255, 255, 255), (0, 160, 255))
    if lt > 1.3 and int(lt * 4) % 2 == 0:
        text_center(d, 1260, "▼ REGARDE CE QUE ÇA FAIT ▼", BLACK(46), (255, 255, 255))

def draw_outro(img, lt):
    d = ImageDraw.Draw(img, "RGBA")
    p = ease_out_back(lt / 0.5)
    sc = max(p, 0.01)
    glow_text(img, 600, "VIENS EN LIVE", BLACKI(int(130 * sc)), (255, 255, 255), (255, 40, 120))
    if lt > 0.3:
        glow_text(img, 790, "ET FAIS-MOI", BLACK(105), (255, 220, 0), (255, 120, 0))
        glow_text(img, 910, "GALÉRER", BLACK(140), (255, 220, 0), (255, 60, 0))
    if lt > 0.8:
        pulse = 1 + 0.06 * math.sin(lt * 9)
        glow_text(img, 1140, "ABONNE-TOI", BLACK(int(90 * pulse)), (255, 255, 255), (0, 200, 255))
        text_center(d, 1260, "pour ne pas rater le prochain live", BOLD(44), (230, 230, 230))

def frame(t):
    if t < INTRO:
        img = background(t, (255, 40, 120)).convert("RGBA"); draw_intro(img, t)
    elif t < INTRO + PAGE * len(PAGES):
        k = int((t - INTRO) // PAGE); lt = (t - INTRO) - k * PAGE
        title, accent, rows = PAGES[k]
        img = background(t, accent).convert("RGBA"); draw_page(img, title, accent, rows, lt)
        if lt < 0.12:  # flash de transition
            fl = Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - lt / 0.12))))
            img.alpha_composite(fl)
    else:
        lt = t - INTRO - PAGE * len(PAGES)
        img = background(t, (255, 40, 120)).convert("RGBA"); draw_outro(img, lt)
    # barre de progression
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, int(W * t / TOTAL), 10), fill=(255, 40, 120))
    return img.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 3:  # aperçu : images fixes aux instants donnés
        for ts in sys.argv[3].split(","):
            frame(float(ts)).save(f"{OUT}_{ts}.png")
        sys.exit()
    n = int(TOTAL * FPS)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                           "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(frame(i / FPS).tobytes())
    ff.stdin.close(); ff.wait()
    print("ok", OUT, n, "frames")
