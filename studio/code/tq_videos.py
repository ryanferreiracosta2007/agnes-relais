# -*- coding: utf-8 -*-
"""Dentifrice Miswak : mème de couple « Elle : tu penses à quoi ? — Moi : à rien. »
   Mini David fixe le vrai tube avec des yeux rêveurs ; mini Sarah lui demande à quoi il pense ; « à rien ».
   « MOI EN VRAI : » rêve rose entouré de nuages sur les vraies images (aux plantes, extrait pur d'Al-Arak, mentions
   de la boîte) ; scratch, Sarah : « tu penses à un dentifrice ?! » ; David : « euh… non. Enfin… oui. » ;
   question au spectateur : « quand tu réponds à rien, tu penses à quoi ? » ; prix + panier orange."""
import math
from ink import *
from props import *
from fx import *
import scenes as S
from scenes import Shot, clip_len, footage, flash
import sklib as L
from sklib import SAFE_CX
from mini2 import mini, leaf, ease_out
import tq_data as TQ

WORDS = {c: TQ.words_for(c) for c in TQ.CUTS}
for w in ('QUOI,', 'RIEN.', 'PLANTES...', "D'AL-ARAK...", 'DENTIFRICE ?!', 'NON.', 'OUI.', 'RIEN »,', 'QUOI ?',
          'CINQ', 'EUROS.', 'COMMENTAIRE.', 'FORTES,', 'SAINES,', 'FRAÎCHE.'):
    if w not in S.HL: S.HL = S.HL + (w,)
MINT = hexc('#3ddc97'); GREEN_D = hexc('#0f5132'); REDX = hexc('#e8263d'); YELC = hexc('#ffd23f')
PINK = hexc('#ff9ecf'); LILAC = hexc('#b9a2ff'); DREAM = hexc('#ffd6ec'); GREENF = hexc('#22c55e')
BAN_A = 'ELLE : « TU PENSES À QUOI ? »'; BAN_B = 'MOI EN VRAI :'; BAN_C = 'TU PENSES À QUOI ?'
ORDER = [('ts_1', 'S'), ('td_1', 'D'), ('tr_1', 'R'), ('tr_2', 'R'), ('ts_2', 'S'), ('td_2', 'D'), ('ts_3', 'S'), ('td_3', 'D')]
PAUSE = {'tr_1': 0.25, 'ts_2': 0.15, 'td_2': 0.1}

def wt(clip, prefix, default):
    return next((r for w, r in WORDS.get(clip, []) if w.startswith(prefix)), default)

def head_c(x, fy, sc):
    return x, fy - 770 * sc + 165 * sc

def word_pop(ctx, txt, x, y, size, col, t, t0, rot=0.0, fg=INK):
    k = pop(t, t0, 0.25)
    if k > 0.01: badge(ctx, txt, x, y, size, col, fg=fg, scale=k, rot=rot)

def shake_at(t, t0, amp=26, d=0.5):
    u = t - t0
    if u < 0 or u > d: return 0.0, 0.0
    e = (1 - u / d) * amp
    return e * math.sin(u * 91), e * math.cos(u * 73)

# ------------------------------------------------------------------ accessoires
def cloud_shape(ctx, cx, cy, w, h, t, seed=0):
    """liste de bulles qui forment un nuage de pensée"""
    n = 9; out = []
    for i in range(n):
        a = i / n * 2 * math.pi
        r = 0.34 * min(w, h) * (1 + 0.12 * math.sin(i * 2.7 + seed) + 0.04 * math.sin(t * 3 + i))
        out.append((cx + 0.5 * w * math.cos(a) * 0.82, cy + 0.5 * h * math.sin(a) * 0.78, r))
    out.append((cx, cy, 0.42 * min(w, h)))
    return out

def thought_cloud(ctx, cx, cy, w, h, t, k=1.0, fill=(1, 1, 1), seed=0, tail=None):
    if k <= 0.01: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k); ctx.translate(-cx, -cy)
    blobs = cloud_shape(ctx, cx, cy, w, h, t, seed)
    for x, y, r in blobs:
        ctx.new_path(); ctx.arc(x, y, r + 7, 0, 7); ctx.set_source_rgb(*INK); ctx.fill()
    for x, y, r in blobs:
        ctx.new_path(); ctx.arc(x, y, r, 0, 7); ctx.set_source_rgb(*fill); ctx.fill()
    if tail:
        (x0, y0), (x1, y1) = tail
        for j, rr in enumerate((30, 21, 13)):
            f = (j + 1) / 4; px, py = x1 + (x0 - x1) * f, y1 + (y0 - y1) * f
            ink_fill(ctx, lambda c, px=px, py=py, rr=rr: c.arc(px, py, rr, 0, 7), fill, lw=6)
    ctx.restore()

def dream_frame(ctx, t, alpha=0.30):
    """voile rose + bordure de nuages tout autour (code « rêve » compris sans le son)"""
    ctx.set_source_rgba(*PINK, alpha); ctx.paint()
    g = cairo.RadialGradient(W / 2, H / 2, 380, W / 2, H / 2, 1100)
    g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(1, 1, 0.92, 0.97, 0.75)
    ctx.set_source(g); ctx.paint()
    pts = []
    for i in range(12): pts.append((i * 95 + 20, -10 + 18 * math.sin(t * 1.6 + i)))
    for i in range(12): pts.append((i * 95 + 20, H + 10 + 18 * math.sin(t * 1.6 + i)))
    for j in range(20): pts.append((-20 + 16 * math.sin(t * 1.4 + j), j * 100))
    for j in range(20): pts.append((W + 20 + 16 * math.sin(t * 1.4 + j), j * 100))
    for x, y in pts:
        ctx.new_path(); ctx.arc(x, y, 92, 0, 7); ctx.set_source_rgb(*INK); ctx.fill()
    for x, y in pts:
        ctx.new_path(); ctx.arc(x, y, 85, 0, 7); ctx.set_source_rgb(1, 0.97, 0.99); ctx.fill()
    for i in range(10):
        sparkle(ctx, 140 + (i * 197) % 800, 330 + (i * 263) % 1000, 16 + 8 * math.sin(t * 4 + i), t, ph=i)

def heart(ctx, x, y, s, col=REDX, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    def hp(c):
        c.move_to(0, 30); c.curve_to(-70, -20, -40, -75, 0, -40); c.curve_to(40, -75, 70, -20, 0, 30); c.close_path()
    ink_fill(ctx, hp, col, lw=6); ctx.restore()

def comment_bubble(ctx, x, y, s, t):
    if s <= 0.01: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(0.06 * math.sin(t * 5))
    ink_fill(ctx, lambda c: (rrect(c, -110, -80, 220, 140, 40), c.move_to(-40, 58), c.line_to(-70, 110), c.line_to(10, 58)), (1, 1, 1), lw=7)
    for i in range(3):
        ctx.new_path(); ctx.arc(-50 + 50 * i, -10, 14, 0, 7); ctx.set_source_rgb(*INK); ctx.fill()
    ctx.restore()

def sarah(ctx, t, sh, x, fy, sc, face=1, **kw):
    kw.setdefault('eyes', 'open'); kw.setdefault('brows', 0.3); kw.setdefault('smile', 0.4)
    kw.setdefault('look', (1, 0.1)); kw.setdefault('arms', ('hip', 'hip'))
    mini(ctx, 'sarah', 'S', x, fy, t, sh, sc=sc, face=face, **kw)

def david(ctx, t, sh, x, fy, sc, face=-1, **kw):
    kw.setdefault('eyes', 'open'); kw.setdefault('brows', 0.3); kw.setdefault('smile', 0.5)
    kw.setdefault('look', (-1, 0)); kw.setdefault('arms', ('down', 'down')); kw.setdefault('outfit', 'rose'); kw.setdefault('legcol', '#3b5b8c')
    mini(ctx, 'david', 'D', x, fy, t, sh, sc=sc, face=face, **kw)

# ------------------------------------------------------------------ montage
def draw_tq(ctx, t, sh):
    TL = sh.tl; T = TL.T; s1, d1, r1, r2, s2, d2, s3, d3 = (T[c] for c, _ in ORDER)
    cap_y = 1190; ban = BAN_A
    ctx.save()
    dx, dy = shake_at(t, s2 + wt('ts_2', 'DENTIFRICE', 1.2), 26, 0.5); ctx.translate(dx, dy)
    if t < r1:                                     # 1. le vrai tube ; David le fixe, rêveur ; « tu penses à quoi ? » « à rien. »
        u = t
        footage(ctx, 'd_hero', t, 1.10, 1.2, r1, 420, 820)
        sparkle(ctx, 430, 520 + 40 * math.sin(t * 3), 34 + 10 * math.sin(t * 9), t)
        sparkle(ctx, 360, 900, 22 + 8 * math.sin(t * 7 + 1), t, ph=1.0)
        guilty = t >= d1
        david(ctx, t, sh, 650, 1420, 0.44, face=-1, eyes='wide' if guilty else 'half', brows=0.9 if guilty else 0.5,
              smile=0.2 if guilty else 1.0, look=(1, 0) if guilty else (-1, -0.5), arms=('down', 'down') if guilty else ('chin', 'down'),
              tilt=0.0 if guilty else 0.08 * math.sin(t * 2.5))
        hx, hy = head_c(650, 1420, 0.44)
        if not guilty:
            for j in range(4):
                ph = (t * 1.2 + j / 4) % 1
                heart(ctx, hx - 60 - 170 * ph, hy - 110 - 300 * ph, 0.6 + 0.4 * ph, rot=0.2 * math.sin(t * 4 + j))
        else:
            sweat(ctx, hx + 70, hy - 40, t, 0.9)
            word_pop(ctx, 'MOI : « À RIEN. »', SAFE_CX, 520, 74, (1, 1, 1), t, d1 + 0.02, rot=0.04)
        sarah(ctx, t, sh, 880, 1430, 0.40, face=-1, eyes='open', brows=0.6 if t < d1 else -0.6,
              smile=0.5 if t < d1 else -0.2, look=(-1, 0.1), arms=('hip', 'chin') if t < d1 else ('hip', 'hip'),
              tilt=-0.06)
        text(ctx, '?', 965, 1085 - 15 * math.sin(t * 5), 100, fill=YELC, scale=pop(t, 0.35), rot=0.15)
        cap_y = 880
        if t < 0.15: ctx.set_source_rgba(1, 1, 1, 0.6 * (1 - t / 0.15)); ctx.paint()
    elif t < s2:                                   # 2. MOI EN VRAI : le rêve rose sur les vraies images
        ban = BAN_B
        if t < r2:
            u = t - r1; ta = r1 + wt('tr_1', 'AVEC', 2.2)
            if t < ta: footage(ctx, 'd_sortie', u * 0.6, 1.05, 1.15, ta - r1, 540, 820)
            else: footage(ctx, 'd_boite', (t - ta) * 0.7, 1.05, 1.15, r2 - ta, 540, 900)
            dream_frame(ctx, t, alpha=0.22)
            for j in range(5): leaf(ctx, 140 + j * 180, (t * 140 + j * 260) % 1500 + 250, 1.1, t * 2 + j)
            word_pop(ctx, 'AUX PLANTES', SAFE_CX, 470, 88, MINT, t, r1 + wt('tr_1', 'PLANTES', 1.2), rot=-0.04)
            word_pop(ctx, "EXTRAIT PUR D'AL-ARAK", SAFE_CX, 610, 64, GREEN_D, t, r1 + wt('tr_1', "L'EXTRAIT", 2.6), rot=0.03, fg=YELC)
            flash(ctx, u, col=(1, 0.9, 0.97));
            if t >= ta: flash(ctx, t - ta, col=(1, 0.9, 0.97))
        else:
            u = t - r2
            footage(ctx, 'd_face', 0.4 + u * 0.6, 1.02, 1.12, s2 - r2, 540, 960)
            dream_frame(ctx, t, alpha=0.22)
            badge(ctx, 'SUR LA BOÎTE :', SAFE_CX, 430, 66, (1, 1, 1), fg=INK, scale=pop(t, r2 + 0.1), rot=-0.03)
            for j, (lab, pre) in enumerate((('DENTS FORTES', 'DENTS'), ('GENCIVES SAINES', 'GENCIVES'), ('HALEINE FRAÎCHE', 'HALEINE'))):
                k = pop(t, r2 + wt('tr_2', pre, 1.5 + j * 1.4))
                badge(ctx, lab, SAFE_CX - 40, 580 + j * 130, 70, MINT if j != 1 else hexc('#141414'),
                      fg=INK if j != 1 else MINT, scale=k, rot=(-0.04, 0.03, -0.02)[j])
                if k > 0.01: heart(ctx, SAFE_CX + 330, 580 + j * 130, 0.55 * k, rot=0.15 * math.sin(t * 5 + j))
            flash(ctx, u, col=(1, 0.9, 0.97))
        # petit David amoureux qui flotte dans le rêve
        bob = 22 * math.sin(t * 2.4)
        david(ctx, t, sh, 190, 1450 + bob, 0.32, face=1, eyes='heart', brows=0.6, smile=1.0, look=(1, -0.4),
              arms=('lips', 'down'), tilt=0.1 * math.sin(t * 2))
        S.hearts_float(ctx, t, 200, 1100, n=5, start=r1)
        cap_y = 1080
    elif t < d2:                                   # 3. scratch : « attends… tu penses à un dentifrice ?! »
        u = t - s2; tk = s2 + wt('ts_2', 'DENTIFRICE', 1.2)
        footage(ctx, 'd_duo', u * 1.0, 1.0, 1.1, d2 - s2, 540, 900)
        if t >= tk:
            ctx.set_source_rgba(*REDX, 0.25 * max(0, 1 - (t - tk) / 0.5)); ctx.paint()
            shock_lines(ctx, 330, 900, t, r=230)
        sarah(ctx, t, sh, 300, 1420, 0.44, face=1, eyes='half' if t < tk else 'wide', brows=-0.8 if t < tk else 1.0,
              smile=-0.3 if t < tk else -0.9, look=(1, 0), arms=('hip', 'hip') if t < tk else ('face', 'face'),
              jump=30 * max(0, math.sin((t - tk) * 9)) if t >= tk else 0)
        hx, hy = head_c(300, 1420, 0.44)
        if t >= tk: vein(ctx, hx + 70, hy - 110, t, 0.9)
        david(ctx, t, sh, 760, 1420, 0.36, face=-1, eyes='wide', brows=1.0, smile=-0.2, look=(-1, 0.2), arms=('down', 'down'))
        sweat(ctx, 830, 1060, t, 0.8)
        word_pop(ctx, 'ATTENDS…', 300, 470, 80, (1, 1, 1), t, s2 + 0.05, rot=-0.05)
        word_pop(ctx, 'UN DENTIFRICE ?!', SAFE_CX, 610, 86, YELC, t, tk, rot=0.04)
        cap_y = 880
        flash(ctx, u)
    elif t < s3:                                   # 4. « euh… non. Enfin… oui. »
        u = t - d2; te = d2 + wt('td_2', 'ENFIN', 1.1)
        footage(ctx, 'd_main', u * 1.0, 1.0, 1.08, s3 - d2, 540, 860)
        ok = t >= te
        david(ctx, t, sh, 620, 1420, 0.44, face=-1, eyes='happy' if ok else 'wide', brows=0.7 if ok else 1.0,
              smile=0.9 if ok else -0.4, look=(-1, 0.3), arms=('lips', 'down') if ok else ('face', 'down'),
              tilt=0.08 * math.sin(t * 6) if ok else 0.0)
        hx, hy = head_c(620, 1420, 0.44)
        if not ok: sweat(ctx, hx + 80, hy - 40, t, 1.0)
        else: S.hearts_float(ctx, t, hx, hy - 120, n=4, start=te)
        sarah(ctx, t, sh, 220, 1420, 0.34, face=1, eyes='half', brows=-0.9, smile=-0.5, look=(1, 0), arms=('hip', 'hip'))
        kn = pop(t, d2 + wt('td_2', 'NON', 0.8))
        if kn > 0.01:
            badge(ctx, 'NON.', 330, 520, 96, REDX, fg=(1, 1, 1), scale=kn, rot=-0.08)
            if ok:
                ctx.save(); ctx.set_source_rgb(*INK); ctx.set_line_width(16)
                ctx.move_to(220, 470); ctx.line_to(440, 570); ctx.stroke(); ctx.restore()
        word_pop(ctx, 'OUI.', 650, 640, 110, GREENF, t, d2 + wt('td_2', 'OUI', 1.5), rot=0.06)
        cap_y = 880
        flash(ctx, u)
    elif t < d3:                                   # 5. question au spectateur
        u = t - s3; ban = None
        footage(ctx, 'd_pate', u * 0.8, 1.0, 1.08, d3 - s3, 540, 900)
        ctx.set_source_rgba(*LILAC, 0.55); ctx.paint()
        badge(ctx, 'ET TOI, QUAND TU DIS', SAFE_CX, 400, 66, (1, 1, 1), fg=INK, scale=pop(t, s3 + 0.05), rot=-0.03)
        badge(ctx, '« À RIEN »,', SAFE_CX, 510, 90, YELC, fg=INK, scale=pop(t, s3 + wt('ts_3', '«', 0.9)), rot=0.03)
        badge(ctx, 'TU PENSES À QUOI ?', SAFE_CX, 630, 76, PINK, fg=INK, scale=pop(t, s3 + wt('ts_3', 'QUOI', 1.9)), rot=-0.02)
        thought_cloud(ctx, 700, 830, 260, 180, t, k=pop(t, s3 + 0.6), fill=(1, 1, 1), tail=((560, 1010), (640, 900)))
        text(ctx, '???', 700, 830, 80, fill=LILAC, scale=pop(t, s3 + 0.8))
        sarah(ctx, t, sh, 420, 1240, 0.40, face=1, eyes='open', brows=0.6, smile=1.0, arms=('point_side', 'hip'), look=(0.3, 0.7))
        kc = pop(t, s3 + wt('ts_3', 'COMMENTAIRE', 3.2))
        if kc > 0.01:
            comment_bubble(ctx, 780, 1080, kc * 0.8, t)
        cap_y = 1300
        flash(ctx, u)
    else:                                          # 6. prix + appel à l'action
        u = t - d3; ban = BAN_C
        footage(ctx, 'd_debout', 0.3 + min(u, 3.2) * 0.9, 1.0, 1.06, 3, 540, 1000)
        kp = pop(t, d3 + wt('td_3', 'CINQ', 0.6))
        tc = d3 + wt('td_3', 'LE', 1.4)
        if t < tc:
            david(ctx, t, sh, 680, 1050, 0.40, face=-1, jump=40 * abs(math.sin(u * 6)), eyes='happy', brows=0.6, smile=1.0,
                  look=(-1, 0), arms=('cheer', 'cheer'))
            if kp > 0.01: price_tag(ctx, SAFE_CX - 60, 620, 0.95 * kp, t, 'MOINS DE 5 €', sub=None)
            flash(ctx, u)
        else:
            v = t - tc
            david(ctx, t, sh, 650, 895, 0.30, face=-1, eyes='heart' if (v % 2.2) < 1.6 else 'wink', brows=0.5, smile=1.0,
                  look=(-0.6, 0.8), arms=(('down', 'point_down', min(1, v / 0.3)), 'hip'))
            sarah(ctx, t, sh, 330, 895, 0.26, face=1, eyes='half', brows=0.2, smile=0.8, arms=('hip', 'hip'), look=(1, 0.5))
            price_tag(ctx, SAFE_CX - 60, 505, 0.8, t, 'MOINS DE 5 €', sub=None)
            ctx.restore(); L.banner(ctx, t, ban, bg=PINK, fg=INK); L.cta(ctx, t, tc + 0.1); TL.captions(ctx, t, 975); return
    ctx.restore()
    if ban == BAN_A: L.banner(ctx, t, ban, bg=(1, 1, 1), fg=INK, size=62)
    elif ban == BAN_B: L.banner(ctx, t, ban, bg=PINK, fg=INK)
    elif ban: L.banner(ctx, t, ban, bg=PINK, fg=INK)
    TL.captions(ctx, t, cap_y)

def build_tq():
    TL = L.Timeline(ORDER, PAUSE, WORDS, start=0.04, tail=0.5); T = TL.T; s1, d1, r1, r2, s2, d2, s3, d3 = (T[c] for c, _ in ORDER)
    tk = s2 + wt('ts_2', 'DENTIFRICE', 1.2)
    sfx = [('pop', 0.02, 0.3), ('sparkle', 0.3, 0.25), ('boing', d1 + 0.05, 0.3),
           ('sparkle', r1 - 0.05, 0.5), ('heart', r1 + 0.3, 0.35), ('pop', r1 + wt('tr_1', 'PLANTES', 1.2), 0.35),
           ('sparkle', r1 + wt('tr_1', "L'EXTRAIT", 2.6), 0.35), ('swipe', r1 + wt('tr_1', 'AVEC', 2.2), 0.3),
           ('swipe', r2 - 0.03, 0.35), ('ding', r2 + wt('tr_2', 'DENTS', 1.5), 0.45), ('ding', r2 + wt('tr_2', 'GENCIVES', 2.9), 0.45),
           ('ding', r2 + wt('tr_2', 'HALEINE', 4.3), 0.5),
           ('scratch', s2 - 0.12, 0.6), ('stamp', tk, 0.45),
           ('buzz', d2 + wt('td_2', 'NON', 0.8), 0.35), ('heart', d2 + wt('td_2', 'OUI', 1.5), 0.45),
           ('whoosh', s3 - 0.03, 0.45), ('drumroll', s3 + 0.1, 0.2), ('sparkle', s3 + wt('ts_3', 'COMMENTAIRE', 3.2), 0.45),
           ('swipe', d3 - 0.03, 0.5), ('coins', d3 + wt('td_3', 'CINQ', 0.6), 0.55),
           ('ding', d3 + wt('td_3', 'LE', 1.4) + 0.15, 0.6)]
    sh = Shot('tu_penses', TL.dur, draw_tq, TL.voices(), sfx, []); sh.tl = TL
    return [sh], None
