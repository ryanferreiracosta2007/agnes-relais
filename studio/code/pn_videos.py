# -*- coding: utf-8 -*-
"""Parfum Lattafa : « Ta phrase de chaque Noël » (01/12/2026).
   Détournement de la tendance « Say your stupid line » (on fait dire à quelqu'un sa phrase de chaque année) appliqué
   à la promesse que tout le monde fait : « cette année, j'achète les cadeaux en avance ».
   Mini Sarah (Aoede) tend le micro, mini David (Puck) récite sa phrase ; retour en arrière 2024 / 2025 (RATÉ) ;
   le 24 décembre il court partout ; « pas cette fois : c'est déjà fait » -> vraies images du flacon, 1er décembre FAIT ;
   Confidential Private Gold de Lattafa, tout doré, moins de 25 € ; « bon… pour une fois, bravo » ;
   question « ta phrase de chaque Noël ? » ; panier orange. Le vrai flacon est à l'écran dès 0 s."""
import math, random
from ink import *
from props import *
from fx import *
import scenes as S
from scenes import Shot, clip_len, footage, flash
import sklib as L
from sklib import SAFE_CX
from mini2 import mini, ease_out, GOLDC, REDX
from sl_videos import stamp, dark
from it_videos import mic, hand_pos
from ec_videos import comment_bubble
import pn_data as PN

WORDS = {c: PN.words_for(c) for c in PN.CUTS}
for w in ('NOËL.', 'AVANCE !', 'ANNÉE !', '24', 'DÉCEMBRE,', 'PARTOUT.', 'FOIS !', 'FAIT !', 'DÉJÀ', 'CADEAU ?!',
          'CONFIDENTIAL', 'PRIVATE', 'GOLD,', 'LATTAFA.', 'DORÉ,', '25', 'EUROS.', 'BRAVO.', 'NOËL,', 'QUOI ?',
          'COMMENTAIRE.'):
    if w not in S.HL: S.HL = S.HL + (w,)
NIGHT = hexc('#1b2a52'); GREENB = hexc('#2fa84f'); XRED = hexc('#c3302f'); CREAMP = hexc('#fff6e3')
BAN = 'TA PHRASE DE CHAQUE NOËL'
ORDER = [('ps_1', 'S'), ('pd_1', 'D'), ('ps_2', 'S'), ('ps_3', 'S'), ('pd_2', 'D'), ('ps_4', 'S'), ('pd_3', 'D'),
         ('ps_5', 'S'), ('ps_6', 'S'), ('pd_4', 'D')]
PAUSE = {'pd_1': 0.03, 'ps_2': 0.03, 'ps_3': 0.0, 'pd_2': 0.05, 'ps_4': 0.02, 'pd_3': 0.03, 'ps_5': 0.03,
         'ps_6': 0.04, 'pd_4': 0.02}
RCTA = 0.3
SX, DX, FY, SC = 215, 735, 1165, 0.40          # pieds de mini Sarah (gauche) et mini David (droite)

def wt(clip, prefix, default):
    return next((r for w, r in WORDS.get(clip, []) if w.startswith(prefix)), default)

def sarah(ctx, t, sh, x=SX, fy=FY, sc=SC, **kw):
    kw.setdefault('look', (1, -0.3)); mini(ctx, 'sarah', 'S', x, fy, t, sh, sc=sc, **kw)

def david(ctx, t, sh, x=DX, fy=FY, sc=SC, face=-1, **kw):
    kw.setdefault('look', (-1, -0.3)); kw.setdefault('outfit', 'noel')
    mini(ctx, 'david', 'D', x, fy, t, sh, sc=sc, face=face, **kw)

def sarah_mic(ctx, t, x, fy, sc, to, k=1.0):
    """micro tenu par mini Sarah (bras point_side) vers la bouche visée"""
    hx, hy = hand_pos(x, fy, sc, 1, 'point_side')
    mic(ctx, hx - 6, hy + 4, hx + (to[0] - hx) * k, hy + (to[1] - hy) * k, s=0.75 * sc / 0.4, flag=False)

# ---------------------------------------------------------------- accessoires
def cal_page(c, x, y, s, t, month, day, k=1.0, rot=0.05, head=XRED, day_col=INK, check=False, cross=False):
    """page de calendrier à arracher : bandeau du mois + gros numéro"""
    if k <= 0.01: return
    c.save(); c.translate(x, y); c.rotate(rot + 0.02 * math.sin(t * 4)); c.scale(s * k, s * k)
    c.new_path(); rrect(c, -122, -132, 260, 280, 20); c.set_source_rgba(*INK, 0.45); c.fill()
    ink_fill(c, lambda q: rrect(q, -130, -140, 260, 280, 20), CREAMP, lw=7)
    ink_fill(c, lambda q: rrect(q, -130, -140, 260, 78, 20), head, lw=7)
    for i in range(5):
        c.new_path(); c.arc(-96 + i * 48, -140, 9, 0, 7); c.set_source_rgb(*INK); c.fill()
    text(c, month, 0, -98, 44, fill=(1, 1, 1), stroke=None, shadow=False)
    text(c, day, 0, 40, 150, fill=day_col, stroke=None, shadow=False)
    if check: L.check(c, 70, 90, 1.2, 1.0)
    if cross:
        for a, b in (((-110, -50), (110, 130)), ((110, -50), (-110, 130))):
            ink_line(c, [a, b], boil_seed(t) + 5, 16, color=REDX)
    c.restore()

def say_bubble(c, txt, x, y, k, t, size=58, col=(1, 1, 1), fg=INK, tail=-1, rot=-0.03):
    """bulle de parole dessinée, queue vers le bas (tail = -1 gauche, 1 droite)"""
    if k <= 0.01: return
    w = text_w(c, txt, size) + 70; h = size * 1.6
    c.save(); c.translate(x, y); c.rotate(rot + 0.015 * math.sin(t * 6)); c.scale(k, k)
    def shp(q):
        rrect(q, -w / 2, -h / 2, w, h, 34)
        q.move_to(tail * w * 0.22 - 22, h / 2 - 4); q.line_to(tail * w * 0.30, h / 2 + 52); q.line_to(tail * w * 0.22 + 22, h / 2 - 4)
    ink_fill(c, shp, col, lw=7)
    text(c, txt, 0, 4, size, fill=fg, stroke=None, shadow=False)
    c.restore()

def rewind(c, t, label):
    """effet magnétoscope : bandes, grain, « << RETOUR EN … »"""
    rnd = random.Random(int(t * 30))
    for i in range(7):
        yy = rnd.uniform(120, 1700); hh = rnd.uniform(6, 26)
        c.new_path(); c.rectangle(0, yy, W, hh); c.set_source_rgba(1, 1, 1, rnd.uniform(0.08, 0.25)); c.fill()
    c.new_path(); c.rectangle(0, 0, W, H); c.set_source_rgba(0.25, 0.15, 0.05, 0.18); c.fill()
    blink = (t * 3) % 1 < 0.7
    if blink: text(c, '<< ' + label, 330, 440, 76, fill=(1, 1, 1), stroke=INK, sw=10, rot=-0.02)

def heart_pop(c, x, y, t, t0, n=5, seed=3):
    if t < t0: return
    rnd = random.Random(seed); u = t - t0
    for i in range(n):
        xx = x + rnd.uniform(-120, 120) + 18 * math.sin(u * 4 + i); yy = y - (u * 260 + i * 60) % 520
        c.save(); c.translate(xx, yy); c.scale(0.9 + 0.3 * math.sin(i), 0.9 + 0.3 * math.sin(i))
        c.new_path(); c.move_to(0, 18); c.curve_to(-46, -14, -22, -52, 0, -26); c.curve_to(22, -52, 46, -14, 0, 18)
        c.set_source_rgb(*REDX); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke(); c.restore()

def clock(c, x, y, s, t, k=1.0):
    """réveil qui tremble, aiguilles qui tournent vite"""
    if k <= 0.01: return
    c.save(); c.translate(x + 6 * math.sin(t * 60), y); c.scale(s * k, s * k)
    ink_fill(c, lambda q: q.arc(0, 0, 90, 0, 7), (1, 1, 1), lw=8)
    for a in (-0.7, 0.7):
        ink_fill(c, lambda q, a=a: q.arc(110 * math.sin(a) * 0.8, -88, 28, 0, 7), XRED, lw=6)
    for ln, sp_, lw in ((60, 9, 9), (75, 2.2, 6)):
        a = t * sp_
        c.new_path(); c.move_to(0, 0); c.line_to(ln * math.sin(a), -ln * math.cos(a)); c.set_source_rgb(*INK); c.set_line_width(lw)
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.restore()

# ---------------------------------------------------------------- dessin
def draw_pn(ctx, t, sh):
    TL = sh.tl; T = TL.T; s1, d1, s2, s3, d2, s4, d3, s5, s6, d4 = (T[c] for c, _ in ORDER)
    cap_y = 1255; ban = True
    ctx.save()
    if t < d1:                                       # 1. accroche : le vrai flacon + Sarah tend le micro à David
        footage(ctx, 'nom', t, 1.08, 1.0, 2.5, 470, 560, offset=95)
        dark(ctx, 0.12)
        kq = pop(t, 0.1)
        sarah(ctx, t, sh, x=150, sc=0.34, eyes='open', brows=0.8, smile=0.9, arms=('point_side', 'hip'), hat=True, look=(1, -0.4))
        david(ctx, t, sh, x=820, sc=0.34, eyes='open', brows=0.4, smile=0.6, arms=('hip', 'down'))
        sarah_mic(ctx, t, 150, FY, 0.34, (820 - 50, FY - 770 * 0.34 + 130), k=min(1, 0.6 + t / 1.2))
        text(ctx, 'ET TOI, C\'EST QUOI', SAFE_CX + 10, 1035, 64, fill=(1, 1, 1), scale=kq, rot=-0.04 + 0.012 * math.sin(t * 7))
        text(ctx, 'TA PHRASE DE NOËL ?', SAFE_CX + 10, 1108, 70, fill=GOLDC, scale=pop(t, 0.3), rot=0.03)
        if t < 0.15: flash(ctx, t, 0.15)
    elif t < s2:                                     # 2. « Cette année, j'achète les cadeaux en avance ! » (solennel)
        u = t - d1
        footage(ctx, 'edp', u * 0.6, 1.0, 1.06, 2.5, 640, 880)
        dark(ctx, 0.3)
        rays(ctx, DX - 120, 760, t, GOLDC, alpha=0.18)
        david(ctx, t, sh, x=DX - 120, sc=0.48, eyes='closed', brows=0.9, smile=0.8, arms=('face', 'cheer'), face=-1,
              jump=10 * abs(math.sin(u * 3)))
        sarah(ctx, t, sh, x=150, sc=0.34, eyes='half', brows=-0.5, smile=-0.2, arms=('point_side', 'hip'), hat=True)
        sarah_mic(ctx, t, 150, FY, 0.34, (DX - 200, FY - 770 * 0.48 + 120))
        say_bubble(ctx, 'EN AVANCE !', DX - 160, 560, pop(t, d1 + wt('pd_1', 'EN', 1.6)), t, size=70, col=GOLDC, tail=1)
        badge(ctx, 'PROMIS, JURÉ', SAFE_CX + 20, 440, 60, NIGHT, fg=(1, 1, 1), rot=-0.05, scale=pop(t, d1 + 0.2))
        flash(ctx, u)
    elif t < s3:                                     # 3. « Tu dis ça chaque année ! » : retour en 2024 puis 2025
        u = t - s2; second = u > (s3 - s2) / 2
        footage(ctx, 'fl1', u * 0.5, 1.05, 1.0, 2, 520, 760)
        dark(ctx, 0.55)
        yr = '2025' if second else '2024'
        cal_page(ctx, 300, 760, 0.95, t, 'NOËL', yr, k=pop(t, s2 + (0.75 if second else 0.0) * (s3 - s2) / 1.5), rot=-0.06,
                 head=NIGHT, day_col=INK)
        david(ctx, t, sh, x=720, sc=0.36, eyes='closed', brows=0.9, smile=0.8, arms=('face', 'cheer'), face=-1)
        say_bubble(ctx, 'EN AVANCE !', 690, 620, 0.85, t, size=56, tail=1)
        stamp(ctx, 'RATÉ', 300, 780, pop(t, s2 + (0.5 if not second else (s3 - s2) / 2 + 0.35), 0.2), rot=-0.18, col=REDX, size=110)
        rewind(ctx, t, 'NOËL ' + yr)
        if (u % ((s3 - s2) / 2)) < 0.1: flash(ctx, u % ((s3 - s2) / 2), 0.1)
    elif t < d2:                                     # 4. « … le 24 décembre, tu cours partout » : panique
        u = t - s3; t24 = s3 + wt('ps_3', '24', 0.6)
        footage(ctx, 'edp', 1 + u * 0.4, 1.0, 1.0, 2, 640, 880)
        dark(ctx, 0.5)
        speed_lines(ctx, t, 500, 900, col=(1, 1, 1), n=30, alpha=0.3)
        cal_page(ctx, 300, 640, 1.05, t, 'DÉCEMBRE', '24', k=pop(t, t24), rot=-0.07 + 0.05 * math.sin(t * 14))
        clock(ctx, 760, 560, 0.8, t, k=pop(t, t24 + 0.25))
        run_x = 520 + 300 * math.sin(u * 4.2)
        david(ctx, t, sh, x=run_x, sc=0.4, eyes='wide', brows=-0.9, smile=-0.8, arms=('run', 'run'),
              face=1 if math.cos(u * 4.2) > 0 else -1, walk=t * 22, jump=24 * abs(math.sin(t * 11)))
        sweat(ctx, run_x + 60, FY - 330, t)
        stamp(ctx, 'PANIQUE', SAFE_CX + 40, 940, pop(t, s3 + wt('ps_3', 'COURS', 1.6), 0.2), rot=0.1, col=REDX, size=100)
        flash(ctx, u)
    elif t < s4:                                     # 5. « Pas cette fois ! Regarde : c'est déjà fait ! » -> le vrai flacon
        u = t - d2; tf = d2 + wt('pd_2', 'REGARDE', 0.8)
        if t < tf:
            footage(ctx, 'edp', 2 + u * 0.4, 1.0, 1.0, 2, 640, 880); dark(ctx, 0.35)
            david(ctx, t, sh, x=DX - 60, sc=0.46, eyes='open', brows=1.0, smile=1.0, arms=('hip', 'point_side'), face=-1,
                  jump=30 * abs(math.sin(u * 7)))
            text(ctx, 'PAS CETTE FOIS !', SAFE_CX + 20, 600, 96, fill=GOLDC, scale=pop(t, d2 + 0.05), rot=-0.05)
        else:
            v = t - tf
            footage(ctx, 'fl2', v * 0.7, 1.1, 1.0, 1.4, 440, 900, offset=20)
            rays(ctx, 440, 760, t, GOLDC, alpha=0.16 * ease_out(v / 0.4))
            cal_page(ctx, 790, 520, 0.72, t, 'DÉCEMBRE', '1', k=pop(t, tf + 0.1), rot=0.08, head=GREENB, check=True)
            stamp(ctx, 'DÉJÀ FAIT', SAFE_CX + 10, 1010, pop(t, d2 + wt('pd_2', 'FAIT', 1.6), 0.2), rot=-0.08, col=GREENB, size=100)
            david(ctx, t, sh, x=820, sc=0.3, eyes='happy', brows=0.8, smile=1.0, arms=('point_side', 'cheer'), face=-1, fy=1180)
            if v < 0.12: flash(ctx, v, 0.12, col=(1, 0.95, 0.7))
        flash(ctx, u)
    elif t < d3:                                     # 6. « Attends… t'as vraiment déjà le cadeau ?! »
        u = t - s4; tc = s4 + wt('ps_4', 'CADEAU', 1.2)
        dx, dy = (12 * math.sin(t * 70), 8 * math.cos(t * 63)) if t > tc else (0, 0)
        ctx.save(); ctx.translate(dx, dy)
        footage(ctx, 'fl2', 1.6 + u * 0.6, 1.0, 1.06, 2, 440, 900, offset=20)
        ctx.restore()
        shock_lines(ctx, 260, 820, t, r=230, col=(1, 1, 1))
        sarah(ctx, t, sh, x=250, sc=0.46, eyes='wide', brows=1.0, smile=-0.6, arms=('face', 'face'), hat=True,
              jump=26 * abs(math.sin(u * 6)) if t > tc else 0)
        text(ctx, 'DÉJÀ ?!', 720, 560, 140, fill=GOLDC, scale=pop(t, s4 + wt('ps_4', 'DÉJÀ', 0.8)), rot=0.08)
        flash(ctx, u)
    elif t < s5:                                     # 7. Confidential Private Gold, de Lattafa ; tout doré ; moins de 25 €
        u = t - d3; tt = d3 + wt('pd_3', 'TOUT', 2.3); tm = d3 + wt('pd_3', 'MOINS', 3.8)
        if t < tt:
            footage(ctx, 'nom', u * 0.8, 1.12, 1.03, 2.5, 470, 560, offset=100)
            rays(ctx, 470, 540, t, GOLDC, alpha=0.12)
            badge(ctx, 'CONFIDENTIAL PRIVATE GOLD', SAFE_CX, 880, 58, GOLDC, fg=INK,
                  scale=pop(t, d3 + wt('pd_3', 'CONFIDENTIAL', 0.3)), rot=-0.03)
            badge(ctx, 'LATTAFA', SAFE_CX + 100, 990, 74, hexc('#141414'), fg=GOLDC,
                  scale=pop(t, d3 + wt('pd_3', 'LATTAFA', 1.6)), rot=0.05)
        else:
            v = t - tt
            footage(ctx, 'edp', 3 + v * 0.5, 1.15, 1.05, 3, 640, 880)
            for i in range(6): sparkle(ctx, 470 + (i * 97) % 340, 640 + (i * 131) % 420, 30, t, ph=i)
            badge(ctx, 'TOUT DORÉ', 330, 470, 70, GOLDC, fg=INK, rot=-0.06, scale=pop(t, tt + 0.05))
            price_tag(ctx, 430, 1000, 0.6 * pop(t, tm), t, 'MOINS DE 25 €', sub=None)
            if v < 0.1: flash(ctx, v, 0.1)
        david(ctx, t, sh, x=820, sc=0.3, eyes='happy', brows=0.6, smile=1.0, arms=('hip', 'point_side'), face=-1, fy=1180)
        flash(ctx, u)
    elif t < s6:                                     # 8. « Bon… pour une fois, bravo. »
        u = t - s5; tb = s5 + wt('ps_5', 'BRAVO', 0.9)
        footage(ctx, 'fl1', u * 0.5, 1.0, 1.06, 2, 520, 760)
        dark(ctx, 0.2)
        ok = t >= tb
        sarah(ctx, t, sh, x=240, sc=0.44, eyes='happy' if ok else 'half', brows=0.6 if ok else -0.3, smile=1.0 if ok else 0.1,
              arms=('cheer', 'cheer') if ok and (t * 6) % 1 < 0.5 else (('wave', 'cheer') if ok else ('hip', 'chin')), hat=True, blush=0.5)
        david(ctx, t, sh, x=800, sc=0.36, eyes='happy', brows=0.6, smile=1.0, arms=('cheer', 'cheer'), face=-1,
              jump=26 * abs(math.sin(u * 6)) if ok else 0, blush=0.6)
        if ok:
            stamp(ctx, 'BRAVO DAVID', SAFE_CX + 30, 520, pop(t, tb, 0.2), rot=-0.07, col=GREENB, size=92)
            heart_pop(ctx, 800, 820, t, tb)
        flash(ctx, u)
    elif t < d4:                                     # 9. question : et toi, ta phrase de chaque Noël ?
        u = t - s6
        footage(ctx, 'edp', 4 + u * 0.3, 1.0, 1.05, 3, 640, 880)
        dark(ctx, 0.45)
        text(ctx, 'ET TOI, TA PHRASE', SAFE_CX + 20, 520, 86, fill=(1, 1, 1), scale=pop(t, s6 + 0.05), rot=-0.04)
        text(ctx, 'DE CHAQUE NOËL ?', SAFE_CX + 20, 620, 86, fill=GOLDC, scale=pop(t, s6 + wt('ps_6', 'PHRASE', 0.5)), rot=0.03)
        sarah(ctx, t, sh, x=230, sc=0.42, eyes='open' if (u % 2) < 1.6 else 'wink', brows=0.7, smile=1.0, look=(0.4, 0.6),
              arms=('point_side', 'hip'), hat=True)
        sarah_mic(ctx, t, 230, FY, 0.42, (560, 980), k=min(1, 0.5 + u / 0.8))
        comment_bubble(ctx, 720, 880, pop(t, s6 + wt('ps_6', 'DIS', 1.9)) * 0.9, t)
        say_bubble(ctx, 'TA PHRASE ICI…', 700, 1040, pop(t, s6 + wt('ps_6', 'DIS', 1.9) + 0.15) * 0.8, t, size=54, tail=-1)
        flash(ctx, u)
    else:                                            # 10. prix + appel à l'action
        v = t - d4
        footage(ctx, 'nom', 1.5 + min(v, 0.8) * 0.5, 1.05, 1.05, 1, 470, 560, offset=100)
        price_tag(ctx, 470, 780, 0.55, t, 'MOINS DE 25 €', sub=None, rot=0.05)
        cal_page(ctx, 190, 520, 0.55, t, 'DÉCEMBRE', '1', k=1, rot=-0.08, head=GREENB, check=True)
        david(ctx, t, sh, x=840, sc=0.25, eyes='happy', brows=0.4, smile=1.0, arms=('hip', 'wave'), face=-1, fy=1080)
        ctx.restore(); L.banner(ctx, t, BAN, bg=NIGHT, fg=(1, 1, 1), size=60); L.cta(ctx, t, d4 + RCTA); TL.captions(ctx, t, 1000); return
    ctx.restore()
    if ban: L.banner(ctx, t, BAN, bg=NIGHT, fg=(1, 1, 1), size=60)
    TL.captions(ctx, t, cap_y)

def build_pn():
    TL = L.Timeline(ORDER, PAUSE, WORDS, start=0.05, gap=0.03, tail=0.6); T = TL.T
    s1, d1, s2, s3, d2, s4, d3, s5, s6, d4 = (T[c] for c, _ in ORDER)
    sfx = [('whoosh', 0.0, 0.5), ('bells', 0.05, 0.35), ('pop', 0.35, 0.4),
           ('sparkle', d1 + 0.1, 0.45), ('ding', d1 + wt('pd_1', 'EN', 1.6), 0.4),
           ('scratch', s2 - 0.02, 0.45), ('stamp', s2 + 0.5, 0.5), ('stamp', s2 + (s3 - s2) / 2 + 0.35, 0.5),
           ('swipe', s3 - 0.03, 0.4), ('buzz', s3 + wt('ps_3', '24', 0.6), 0.4), ('drumroll', s3 + 0.3, 0.3),
           ('stamp', s3 + wt('ps_3', 'COURS', 1.6), 0.5),
           ('scratch', d2 - 0.03, 0.4), ('whoosh', d2 + wt('pd_2', 'REGARDE', 0.8), 0.5), ('ding', d2 + wt('pd_2', 'FAIT', 1.6), 0.6),
           ('boing', s4 + wt('ps_4', 'CADEAU', 1.2), 0.5),
           ('sparkle', d3 + wt('pd_3', 'GOLD', 0.9), 0.5), ('pop', d3 + wt('pd_3', 'LATTAFA', 1.6), 0.5),
           ('sparkle', d3 + wt('pd_3', 'TOUT', 2.3), 0.5), ('coins', d3 + wt('pd_3', 'MOINS', 3.8), 0.6),
           ('stamp', s5 + wt('ps_5', 'BRAVO', 0.9), 0.4), ('heart', s5 + wt('ps_5', 'BRAVO', 0.9) + 0.15, 0.4),
           ('whoosh', s6 - 0.03, 0.45), ('pop', s6 + wt('ps_6', 'DIS', 1.9), 0.5),
           ('ding', d4 + RCTA + 0.05, 0.6)]
    sh = Shot('phrase_de_noel', TL.dur, draw_pn, TL.voices(), sfx, []); sh.tl = TL
    return [sh], None
