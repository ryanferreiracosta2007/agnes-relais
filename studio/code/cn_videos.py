# -*- coding: utf-8 -*-
"""Parfum Lattafa : « Chargement : soirée de Noël » (30/11/2026).
   Format « barre de chargement 0 -> 100 % » (tendance « loading percentage transition ») appliqué à « se préparer
   pour la soirée de Noël ». Le vrai flacon est à l'écran dès 0 s, la barre de chargement par-dessus.
   Voix off de chargement : Léa (Zephyr). Mini Hamza (Fenrir) : pyjama 0 %, douche 25 %, pull de Noël 50 %,
   tenue chic 99 % … BLOQUÉ ; « Attends ! Il manque le parfum ! » ; pschht sur les vraies images -> 100 % ;
   Confidential Private Gold de Lattafa ; question « ton dernier geste avant de sortir ? » ; moins de 25 € ; panier orange."""
import math, random
from ink import *
from props import *
from fx import *
import scenes as S
from scenes import Shot, clip_len, footage, flash
import sklib as L
from sklib import SAFE_CX
from mini2 import mini, ease_out, mist, GOLDC, REDX
from tb_videos import comment_bubble, zoom_about
from sl_videos import stamp, dark
import cn_data as CN

WORDS = {c: CN.words_for(c) for c in CN.CUTS}
for w in ('NOËL ?', 'CHARGEMENT…', '0 %.', '25 %', 'DOUCHE.', '50 %', 'PULL', 'NOËL.', '99 %…', 'BLOQUÉ ?!', 'PARFUM !',
          '100 %.', 'SOIRÉE !', 'CONFIDENTIAL', 'PRIVATE', 'GOLD,', 'LATTAFA.', 'DERNIER', 'GESTE', 'QUOI ?',
          'COMMENTAIRE.', 'VINGT-CINQ', 'EUROS !'):
    if w not in S.HL: S.HL = S.HL + (w,)
NIGHT = hexc('#1b2a52'); GREENB = hexc('#2fa84f'); BLUE_W = hexc('#7cc7ff'); TOWEL = hexc('#f4f1ea'); CAPB = hexc('#3d63c9')
BAN = 'CHARGEMENT : SOIRÉE DE NOËL'
ORDER = [('cn_s1', 'L'), ('cn_s2', 'L'), ('cn_s3', 'L'), ('cn_s4', 'L'), ('cn_s5', 'L'), ('cn_h1', 'H'), ('cn_s6', 'L'),
         ('cn_h2', 'H'), ('cn_s7', 'L'), ('cn_h3', 'H'), ('cn_s8', 'L')]
PAUSE = {'cn_s2': 0.02, 'cn_s3': 0.02, 'cn_s4': 0.02, 'cn_s5': 0.02, 'cn_h1': 0.05, 'cn_s6': 0.05, 'cn_h2': 0.05,
         'cn_s7': 0.08, 'cn_h3': 0.05, 'cn_s8': 0.03}
RCTA = 0.3
HX, HY, HS = 250, 1160, 0.5                   # pieds de mini Hamza (bas gauche, hors du flacon)

def wt(clip, prefix, default):
    return next((r for w, r in WORDS.get(clip, []) if w.startswith(prefix)), default)

# ---------------------------------------------------------------- accessoires
def loading_bar(c, t, pct, y=430, col=None, label='CHARGEMENT…', shake=0.0, k=1.0, red=False):
    """grosse barre de chargement façon jeu vidéo, rayures animées, pourcentage au centre"""
    if k <= 0.01: return
    w, h = 800, 104; x0 = SAFE_CX - w / 2 + 20
    dx = 10 * math.sin(t * 53) * shake
    c.save(); c.translate(x0 + w / 2 + dx, y); c.scale(k, k); c.translate(-(x0 + w / 2), -y)
    c.new_path(); rrect(c, x0 + 8, y - h / 2 + 10, w, h, 30); c.set_source_rgba(*INK, 0.5); c.fill()
    c.new_path(); rrect(c, x0, y - h / 2, w, h, 30); c.set_source_rgb(1, 1, 1); c.fill()
    fill_w = (w - 24) * max(0.0, min(1.0, pct / 100))
    col = col or (REDX if red else (GREENB if pct >= 100 else ORANGE_B))
    if fill_w > 2:
        c.save(); c.new_path(); rrect(c, x0 + 12, y - h / 2 + 12, max(fill_w, 40), h - 24, 22); c.clip()
        c.set_source_rgb(*col); c.paint()
        off = (t * 90) % 60
        for i in range(-2, 18):                                # rayures qui défilent
            xx = x0 + i * 60 + off
            c.new_path(); c.move_to(xx, y + h / 2); c.line_to(xx + 30, y + h / 2); c.line_to(xx + 70, y - h / 2); c.line_to(xx + 40, y - h / 2)
            c.close_path(); c.set_source_rgba(1, 1, 1, 0.22); c.fill()
        c.restore()
    c.new_path(); rrect(c, x0, y - h / 2, w, h, 30); c.set_source_rgb(*INK); c.set_line_width(8); c.stroke()
    text(c, f'{int(round(pct))} %', x0 + w / 2, y + 6, 92, fill=(1, 1, 1), stroke=INK, sw=13)
    if label: badge(c, label, x0 + 160, y - h / 2 - 30, 44, NIGHT, fg=(1, 1, 1), rot=-0.04)
    c.restore()

ORANGE_B = hexc('#ff8a1f')

def spinner(c, x, y, t, r=34, col=(1, 1, 1)):
    for i in range(8):
        a = i * math.pi / 4 + t * 7
        c.new_path(); c.arc(x + r * math.cos(a), y + r * math.sin(a), 6 + i * 0.9, 0, 7)
        c.set_source_rgba(*col, 0.25 + 0.09 * i); c.fill()

def nightcap(c, x, y, s, t):
    """bonnet de nuit bleu à rayures, pompon qui pend"""
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(-0.15)
    ink_fill(c, lambda k: blob(k, [(-150, 40), (150, 40), (60, -120), (210, -40), (240, 30)], boil_seed(t) + 3, 1.2), CAPB, lw=7)
    for i in range(3):
        ink_line(c, [(-110 + i * 70, 30), (-30 + i * 70, -80)], boil_seed(t) + i, 5, color=(1, 1, 1))
    ink_fill(c, lambda k: rrect(k, -165, 20, 330, 50, 22), (1, 1, 1), lw=6)
    ink_fill(c, lambda k: k.arc(250, 50 + 6 * math.sin(t * 3), 34, 0, 7), (1, 1, 1), lw=6)
    c.restore()

def zzz(c, x, y, t):
    for i in range(3):
        u = ((t * 0.8 + i / 3) % 1)
        text(c, 'Z', x + 50 * u + i * 10, y - 140 * u, 50 + 30 * i, fill=(1, 1, 1), rot=0.2, scale=1 - 0.3 * u)

def towel(c, x, feet_y, sc, t):
    """serviette autour de la taille + bulles + gouttes (douche)"""
    y0 = feet_y - 770 * sc
    ink_fill(c, lambda k: blob(k, [(x - 170 * sc, y0 + 420 * sc), (x + 170 * sc, y0 + 420 * sc),
                                    (x + 185 * sc, y0 + 700 * sc), (x - 185 * sc, y0 + 700 * sc)], boil_seed(t) + 9, 1.0), TOWEL, lw=6)
    for i in range(3):
        ink_line(c, [(x - 160 * sc, y0 + (480 + 70 * i) * sc), (x + 160 * sc, y0 + (480 + 70 * i) * sc)], boil_seed(t) + i, 4,
                 color=hexc('#7bb6d9'))
    rnd = random.Random(4)
    for i in range(9):                                         # mousse sur la tête
        bx = x + rnd.uniform(-120, 120) * sc; by = y0 + rnd.uniform(-150, -95) * sc
        c.new_path(); c.arc(bx, by, rnd.uniform(26, 44) * sc / 0.4 * 0.4, 0, 7)
        c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()

def shower(c, x, y, t):
    """pommeau de douche + pluie"""
    ink_fill(c, lambda k: blob(k, [(x - 110, y), (x + 110, y), (x + 70, y - 50), (x - 70, y - 50)], boil_seed(t) + 2, 1.0), hexc('#c9ccd2'), lw=6)
    ink_line(c, [(x, y - 50), (x + 60, y - 90), (x + 240, y - 90)], boil_seed(t) + 3, 12, color=hexc('#9aa0a8'))
    rnd = random.Random(11)
    for i in range(34):
        dx = rnd.uniform(-110, 110); ph = rnd.random()
        u = (t * 2.4 + ph) % 1; yy = y + 20 + u * 420
        c.new_path(); c.move_to(x + dx * (1 + 0.5 * u), yy); c.line_to(x + dx * (1 + 0.5 * u), yy + 30)
        c.set_source_rgba(*BLUE_W, 0.85); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()

def confetti(c, t, t0, n=60):
    if t < t0: return
    u = t - t0; rnd = random.Random(21)
    for i in range(n):
        x = rnd.uniform(60, 1020) + 40 * math.sin(u * 3 + i); y = -40 + (rnd.uniform(0, 500) + 620 * u) % 1500 + 150
        c.save(); c.translate(x, y); c.rotate(u * 6 + i); c.new_path(); c.rectangle(-12, -6, 24, 12)
        c.set_source_rgb(*[GOLDC, REDX, GREENB, (1, 1, 1), BLUE_W][i % 5]); c.fill(); c.restore()

def check_badge(c, txt, x, y, k, rot=0.0):
    if k <= 0.01: return
    badge(c, txt, x, y, 58, (1, 1, 1), fg=INK, rot=rot, scale=k)
    L.check(c, x - text_w(c, txt, 58) / 2 - 40, y, 0.9, k)

# ---------------------------------------------------------------- dessin
def draw_cn(ctx, t, sh):
    TL = sh.tl; T = TL.T; s1, s2, s3, s4, s5, h1, s6, h2, s7, h3, s8 = (T[c] for c, _ in ORDER)
    cap_y = 1250; ban = True
    ctx.save()
    if t < s2:                                       # 1. accroche : le vrai flacon + barre à 0 % + Hamza en pyjama
        footage(ctx, 'edp', t, 1.12, 1.0, 1.6, 540, 760)
        dark(ctx, 0.15)
        loading_bar(ctx, t, 0, k=pop(t, 0.0, 0.25))
        spinner(ctx, 860, 430, t, col=INK)
        mini(ctx, 'hamza', 'H', HX, HY, t, sh, sc=HS, eyes='half', brows=-0.4, smile=-0.2, look=(1, -0.3),
             arms=('down', 'down'), tilt=0.12 * math.sin(t * 2.5), outfit='sweat')
        nightcap(ctx, HX, HY - 770 * HS - 95 * HS, HS * 0.85, t)
        zzz(ctx, HX + 130, HY - 440, t)
        kq = pop(t, 0.15)
        text(ctx, 'ET TOI, T\'ES À COMBIEN ?', SAFE_CX + 20, 600, 78, fill=GOLDC, scale=kq, rot=-0.04 + 0.015 * math.sin(t * 7))
        if t < 0.15: flash(ctx, t, 0.15)
    elif t < s3:                                     # 2. « chargement… 0 % » : il bâille, la barre clignote
        u = t - s2
        footage(ctx, 'edp', 1.6 + u, 1.0, 1.05, 2, 540, 760)
        dark(ctx, 0.2)
        loading_bar(ctx, t, 0, shake=0.0 if (u % 0.5) < 0.25 else 0.0, k=1.0 if (u % 0.6) < 0.45 or u > 1.2 else 0.92)
        spinner(ctx, 860, 430, t, col=INK)
        yawn = 0.5 + 0.5 * math.sin(min(1, u / 0.9) * math.pi)
        mini(ctx, 'hamza', 'H', HX, HY, t, sh, sc=HS, eyes='closed', brows=-0.6, smile=-0.3, look=(0, -0.2),
             arms=('down', 'face') if yawn > 0.6 else ('down', 'down'), outfit='sweat')
        nightcap(ctx, HX, HY - 770 * HS - 95 * HS, HS * 0.85, t)
        zzz(ctx, HX + 130, HY - 440, t)
        badge(ctx, 'EN PYJAMA', HX + 260, HY - 120, 54, CAPB, fg=(1, 1, 1), rot=-0.06, scale=pop(t, s2 + 0.1))
        flash(ctx, u)
    elif t < s4:                                     # 3. 25 % : la douche
        u = t - s3; pct = 25 * ease_out(u / 0.5)
        footage(ctx, 'fl1', u * 0.6, 1.0, 1.06, 2, 600, 820)
        dark(ctx, 0.25)
        loading_bar(ctx, t, pct)
        shower(ctx, HX, HY - 600, t)
        mini(ctx, 'hamza', 'H', HX, HY, t, sh, sc=HS, eyes='happy', brows=0.4, smile=1.0, look=(1, -0.6),
             arms=('cheer', 'face'), outfit='tee')
        towel(ctx, HX, HY, HS, t)
        check_badge(ctx, 'LA DOUCHE', 690, 1040, pop(t, s3 + wt('cn_s3', 'DOUCHE', 0.9)), rot=0.04)
        flash(ctx, u)
    elif t < s5:                                     # 4. 50 % : le pull de Noël
        u = t - s4; pct = 25 + 25 * ease_out(u / 0.5)
        footage(ctx, 'fl1', 1.2 + u * 0.6, 1.06, 1.0, 2, 600, 820)
        dark(ctx, 0.2)
        loading_bar(ctx, t, pct)
        mini(ctx, 'hamza', 'H', HX, HY, t, sh, sc=HS, eyes='open', brows=0.7, smile=1.0, look=(1, -0.4),
             arms=('hip', 'point_side'), outfit='noel', jump=24 * abs(math.sin(u * 5)) if u < 0.7 else 0, hat=True)
        for i in range(4): sparkle(ctx, HX - 90 + i * 60, HY - 220 + (i % 2) * 60, 22, t, ph=i)
        check_badge(ctx, 'PULL DE NOËL', 700, 1040, pop(t, s4 + wt('cn_s4', 'PULL', 0.9)), rot=-0.04)
        flash(ctx, u)
    elif t < h1:                                     # 5. 99 % … BLOQUÉ (tenue chic)
        u = t - s5; tb = s5 + wt('cn_s5', 'BLOQUÉ', 1.2)
        pct = 50 + 49 * ease_out(u / 0.7)
        footage(ctx, 'edp', 2 + u * 0.4, 1.0, 1.04, 2, 540, 760)
        stuck = t >= tb
        dark(ctx, 0.25 + (0.15 if stuck else 0))
        loading_bar(ctx, t, pct, shake=1.0 if stuck else 0.0, red=stuck, label='BLOQUÉ…' if stuck else 'CHARGEMENT…')
        mini(ctx, 'hamza', 'H', HX, HY, t, sh, sc=HS, eyes='wide' if stuck else 'open', brows=-0.8 if stuck else 0.6,
             smile=-0.7 if stuck else 0.8, look=(1, -0.8), arms=('hip', 'chin') if stuck else ('hip', 'hip'), outfit='chic')
        if stuck:
            sweat(ctx, HX + 80, HY - 400, t)
            stamp(ctx, 'BLOQUÉ À 99 %', SAFE_CX + 40, 640, pop(t, tb, 0.25), rot=-0.12, col=REDX, size=104)
            if (t - tb) < 0.35: flash(ctx, t - tb, 0.15, col=(1, 0.3, 0.3))
        else:
            check_badge(ctx, 'TENUE CHIC', 700, 1040, pop(t, s5 + 0.25), rot=0.04)
        flash(ctx, u)
    elif t < s6:                                     # 6. « Attends ! Il manque le parfum ! » : le vrai flacon arrive
        u = t - h1
        footage(ctx, 'fl2', u * 0.5, 1.15, 1.02, 1.5, 620, 700)
        rays(ctx, 620, 640, t, GOLDC, alpha=0.16 * ease_out(u / 0.4))
        loading_bar(ctx, t, 99, red=True, label='BLOQUÉ…', shake=0.3)
        mini(ctx, 'hamza', 'H', HX, HY, t, sh, sc=HS, eyes='wide', brows=1.0, smile=0.4, look=(1, -0.8),
             arms=('down', 'face') if u < 0.9 else ('hip', 'point_side'), outfit='chic', jump=20 * abs(math.sin(u * 8)) if u < 0.5 else 0)
        shock_lines(ctx, HX, HY - 300, t, r=220)
        kp = pop(t, h1 + wt('cn_h1', 'PARFUM', 1.3))
        text(ctx, 'IL MANQUE LE PARFUM !', SAFE_CX + 20, 1040, 84, fill=GOLDC, scale=kp, rot=-0.05)
        flash(ctx, u)
    elif t < h2:                                     # 7. pschht -> 100 % ! confettis
        u = t - s6; pct = 99 + ease_out((u - 0.25) / 0.2)
        footage(ctx, 'fl2', 1.5 + u * 0.5, 1.02, 1.0, 1.5, 620, 700)
        mist(ctx, 610, 520, t, s6 + 0.05, dirx=-1, dur=1.6)
        ok = u > 0.3
        loading_bar(ctx, t, pct, label='PRÊT !' if ok else 'CHARGEMENT…', k=1 + 0.12 * max(0, 1 - abs(u - 0.4) * 5))
        confetti(ctx, t, s6 + 0.3)
        mini(ctx, 'hamza', 'H', HX, HY, t, sh, sc=HS, eyes='happy' if ok else 'closed', brows=0.8, smile=1.0, blush=0.6,
             look=(1, -0.5), arms=('cheer', 'cheer') if ok else ('down', 'down'), outfit='chic', jump=40 * abs(math.sin(u * 6)) if ok else 0)
        if ok:
            stamp(ctx, 'PRÊT POUR LA SOIRÉE', SAFE_CX + 30, 1030, pop(t, s6 + 0.35, 0.25), rot=-0.06, col=GREENB, size=76)
        flash(ctx, u, 0.15, col=(1, 0.95, 0.7))
    elif t < s7:                                     # 8. Confidential Private Gold, de Lattafa
        u = t - h2
        footage(ctx, 'nom', u * 0.8, 1.12, 1.03, 2.5, 540, 700, offset=40)
        rays(ctx, 560, 650, t, GOLDC, alpha=0.12)
        kn = pop(t, h2 + wt('cn_h2', 'CONFIDENTIAL', 0.4))
        badge(ctx, 'CONFIDENTIAL PRIVATE GOLD', SAFE_CX, 450, 58, GOLDC, fg=INK, scale=kn, rot=-0.03)
        badge(ctx, 'LATTAFA', SAFE_CX + 100, 560, 74, hexc('#141414'), fg=GOLDC, scale=pop(t, h2 + wt('cn_h2', 'LATTAFA', 2.0)), rot=0.05)
        mini(ctx, 'hamza', 'H', HX - 40, HY, t, sh, sc=0.4, eyes='open', brows=0.6, smile=1.0, look=(1, -0.8),
             arms=('hip', 'point_side'), outfit='chic')
        for i in range(4): sparkle(ctx, 450 + (i * 83) % 260, 700 + (i * 113) % 300, 28, t, ph=i)
        flash(ctx, u)
    elif t < h3:                                     # 9. question : ton dernier geste avant de sortir ?
        u = t - s7
        footage(ctx, 'fl1', 0.5 + u * 0.4, 1.0, 1.05, 3.5, 600, 820)
        dark(ctx, 0.35)
        kr = min(1, max(0, (u - 1.0) / 2.4))
        loading_bar(ctx, t, 100 * kr * 0.0 + 0, label='TA RÉPONSE…', k=pop(t, s7 + 0.05))
        spinner(ctx, 860, 430, t, col=INK)
        text(ctx, 'TON DERNIER GESTE', SAFE_CX + 20, 600, 86, fill=(1, 1, 1), scale=pop(t, s7 + wt('cn_s7', 'DERNIER', 0.7)), rot=-0.04)
        text(ctx, 'AVANT DE SORTIR ?', SAFE_CX + 20, 700, 86, fill=GOLDC, scale=pop(t, s7 + wt('cn_s7', 'AVANT', 1.1)), rot=0.03)
        mini(ctx, 'lea', 'L', 230, HY, t, sh, sc=0.4, eyes='open', brows=0.7, smile=1.0, look=(1, -0.3),
             arms=('point_side', 'chin'), hat=True, outfit='noel')
        comment_bubble(ctx, 720, 960, pop(t, s7 + wt('cn_s7', 'DIS', 2.9)) * 0.85, t)
        cap_y = 1250
        flash(ctx, u)
    elif t < s8:                                     # 10. prix : moins de 25 €
        u = t - h3
        footage(ctx, 'edp', 3 + u * 0.4, 1.04, 1.0, 1.5, 540, 760)
        price_tag(ctx, SAFE_CX + 10, 560, 0.8 * pop(t, h3 + wt('cn_h3', 'MOINS', 0.4)), t, 'MOINS DE 25 €', sub=None)
        mini(ctx, 'hamza', 'H', HX - 40, HY, t, sh, sc=0.4, eyes='happy', brows=0.6, smile=1.0, look=(1, -0.5),
             arms=('cheer', 'point_side'), outfit='chic', jump=26 * abs(math.sin(u * 6)))
        flash(ctx, u)
    else:                                            # 11. prix + appel à l'action
        v = t - s8
        footage(ctx, 'edp', 4.5 + min(v, 0.6) * 0.5, 1.0, 1.0, 1, 540, 760)
        price_tag(ctx, 330, 470, 0.6, t, 'MOINS DE 25 €', sub=None)
        loading_bar(ctx, t, 100, y=640, label='PRÊT !', k=0.62)
        mini(ctx, 'hamza', 'H', 820, 900, t, sh, sc=0.27, eyes='happy', brows=0.4, smile=1.0, look=(-1, 0.4), arms=('hip', 'wave'), face=-1, outfit='chic')
        mini(ctx, 'lea', 'L', 160, 900, t, sh, sc=0.3, eyes='open' if (v % 2.2) < 1.6 else 'wink', brows=0.5, smile=1.0,
             look=(0.4, 0.8), arms=('point_down', 'hip'), hat=True, outfit='noel')
        ctx.restore(); L.banner(ctx, t, BAN, bg=NIGHT, fg=(1, 1, 1), size=60); L.cta(ctx, t, s8 + RCTA); TL.captions(ctx, t, 1000); return
    ctx.restore()
    if ban: L.banner(ctx, t, BAN, bg=NIGHT, fg=(1, 1, 1), size=60)
    TL.captions(ctx, t, cap_y)

def build_cn():
    TL = L.Timeline(ORDER, PAUSE, WORDS, start=0.05, gap=0.05, tail=0.8); T = TL.T
    s1, s2, s3, s4, s5, h1, s6, h2, s7, h3, s8 = (T[c] for c, _ in ORDER)
    sfx = [('whoosh', 0.0, 0.5), ('bells', 0.05, 0.35),
           ('pop', s2 + 0.05, 0.5), ('swipe', s3 - 0.03, 0.4), ('pschht', s3 + 0.1, 0.25), ('ding', s3 + wt('cn_s3', 'DOUCHE', 0.9), 0.4),
           ('swipe', s4 - 0.03, 0.4), ('sparkle', s4 + 0.2, 0.4), ('ding', s4 + wt('cn_s4', 'PULL', 0.9), 0.4),
           ('swipe', s5 - 0.03, 0.4), ('buzz', s5 + wt('cn_s5', 'BLOQUÉ', 1.2), 0.45), ('stamp', s5 + wt('cn_s5', 'BLOQUÉ', 1.2) + 0.05, 0.6),
           ('scratch', h1 - 0.03, 0.45), ('boing', h1 + 0.1, 0.4),
           ('pschht', s6 + 0.05, 0.7), ('ding', s6 + 0.32, 0.7), ('bells', s6 + 0.35, 0.5), ('heart', s6 + 0.5, 0.4),
           ('sparkle', h2 + wt('cn_h2', 'GOLD', 1.2), 0.5), ('pop', h2 + wt('cn_h2', 'LATTAFA', 2.0), 0.5),
           ('whoosh', s7 - 0.03, 0.45), ('pop', s7 + wt('cn_s7', 'DIS', 2.9), 0.5),
           ('coins', h3 + wt('cn_h3', 'MOINS', 0.4), 0.6), ('ding', s8 + RCTA + 0.05, 0.6)]
    sh = Shot('chargement_noel', TL.dur, draw_cn, TL.voices(), sfx, []); sh.tl = TL
    return [sh], None
