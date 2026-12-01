# -*- coding: utf-8 -*-
"""Dentifrice Miswak : « L'échange de cadeaux à 5 € » (tendance des fêtes : chacun apporte le même petit cadeau
   de 5 € maximum pour tout le monde). Mini Inès (bonnet de Noël) explique la règle sur la vraie table, 4 sacs
   kraft étiquetés (LÉA, SARAH, DAVID, TOI) ; mini Hamza arrive avec son gros sac et le vide : « un dentifrice pour
   chacun ! » ; Inès : « un dentifrice ?! » (tampon, secousse) ; Hamza défend son cadeau, étiquettes cadeau sur les
   vraies images (aux plantes, extrait pur d'Al-Arak, mentions de la boîte) ; Inès admet « on s'en sert tous les
   jours » (semaine cochée) ; question au spectateur « et toi, tu apporterais quoi ? » (sac vide « ? », max 5 €) ;
   prix moins de 5 € + panier orange."""
import math
from ink import *
from props import *
from fx import *
import scenes as S
from scenes import Shot, footage, flash
import sklib as L
from sklib import SAFE_CX
from mini2 import mini, leaf
import ec_data as EC

WORDS = {c: EC.words_for(c) for c in EC.CUTS}
for w in ('CINQ', 'EUROS ?', 'CHACUN', 'MÊME', 'MONDE.', 'HAMZA,', 'QUOI ?', 'CHACUN !', 'DENTIFRICE ?!', 'MISWAK',
          'PLANTES,', "D'AL-ARAK.", 'FORTES,', 'SAINES,', 'FRAÎCHE.', 'JOURS.', 'APPORTERAIS', 'COMMENTAIRE.', 'EUROS.'):
    if w not in S.HL: S.HL = S.HL + (w,)
MINT = hexc('#3ddc97'); GREEN_D = hexc('#0f5132'); REDX = hexc('#e8263d'); YELC = hexc('#ffd23f')
KRAFT = hexc('#c89a62'); KRAFT_D = hexc('#a7773f'); XRED = hexc('#d42a2a'); XGREEN = hexc('#1f8f4e'); GOLDC = hexc('#f2c14e')
BAN_A = 'ÉCHANGE DE CADEAUX À 5 €'; BAN_B = 'SON CADEAU : UN DENTIFRICE'; BAN_C = 'MAX 5 € PAR CADEAU'
ORDER = [('ei_1', 'I'), ('ei_2', 'I'), ('ei_3', 'I'), ('eh_1', 'H'), ('ei_4', 'I'), ('eh_2', 'H'), ('eh_3', 'H'),
         ('ei_5', 'I'), ('ei_6', 'I'), ('eh_4', 'H'), ('eh_5', 'H')]
PAUSE = {}
HK = dict(outfit='sweat')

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

def stamp(ctx, txt, x, y, k, col, rot=-0.12, size=120):
    if k <= 0.01: return
    s = 1 + 1.4 * max(0, 1 - k) if k < 1 else 1
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    w = text_w(ctx, txt, size) + 70
    ctx.new_path(); rrect(ctx, -w / 2, -size * 0.62, w, size * 1.2, 18); ctx.set_source_rgba(1, 1, 1, 0.88); ctx.fill_preserve()
    ctx.set_source_rgb(*col); ctx.set_line_width(12); ctx.stroke()
    text(ctx, txt, 0, 4, size, fill=col, stroke=None, shadow=False)
    ctx.restore()

# ------------------------------------------------------------------ accessoires
def kraft_bag(ctx, x, y, s, t, label=None, tilt=0.0, col=KRAFT, mark=None):
    """sac cadeau kraft (bas du sac en (x, y)), anses, papier de soie rouge qui dépasse, étiquette"""
    if s <= 0.01: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); ctx.scale(s, s)
    for j, cc in enumerate((XRED, XGREEN, XRED)):
        ph = 0.06 * math.sin(t * 4 + j)
        ink_fill(ctx, lambda c, j=j, ph=ph: (c.move_to(-60 + j * 50, -230), c.line_to(-30 + j * 50 + 40 * ph, -300 - 20 * j % 30),
                                          c.line_to(-5 + j * 50, -230), c.close_path()), cc, lw=5)
    ink_fill(ctx, lambda c: (c.move_to(-95, 0), c.line_to(95, 0), c.line_to(85, -235), c.line_to(-85, -235), c.close_path()), col, lw=6)
    ctx.set_source_rgba(*KRAFT_D, 0.6); ctx.rectangle(-85, -235, 20, 235); ctx.fill()
    ctx.set_source_rgb(*INK); ctx.set_line_width(7)
    for sx in (-1, 1):
        ctx.new_path(); ctx.arc(sx * 40, -235, 26, math.pi, 0); ctx.stroke()
    if label:
        ctx.save(); ctx.translate(30, -110); ctx.rotate(0.12 + 0.05 * math.sin(t * 3))
        ink_fill(ctx, lambda c: (c.move_to(-70, -34), c.line_to(60, -34), c.line_to(86, 0), c.line_to(60, 34), c.line_to(-70, 34), c.close_path()),
                 (1, 1, 1), lw=5)
        text(ctx, label, -5, 4, 40, fill=INK, stroke=None, shadow=False)
        ctx.restore()
    if mark:
        text(ctx, mark, 0, -110, 150, fill=YELC)
    ctx.restore()

def gift_tag(ctx, txt, x, y, k, t, col=(1, 1, 1), fg=INK, size=62, rot=-0.04, hook_y=None):
    """étiquette cadeau (forme de tag + œillet + ficelle)"""
    if k <= 0.01: return
    w = text_w(ctx, txt, size) + 110; h = size * 1.35
    sw = 0.05 * math.sin(t * 3 + x * 0.01)
    if hook_y is not None:
        ctx.save(); ctx.set_source_rgb(*INK); ctx.set_line_width(5)
        ctx.move_to(x - w / 2 + 30, hook_y); ctx.line_to(x - w / 2 + 30, y - 4); ctx.stroke(); ctx.restore()
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot + sw); ctx.scale(k, k)
    ink_fill(ctx, lambda c: (c.move_to(-w / 2 + 40, -h / 2), c.line_to(w / 2, -h / 2), c.line_to(w / 2, h / 2),
                             c.line_to(-w / 2 + 40, h / 2), c.line_to(-w / 2, 0), c.close_path()), col, lw=6)
    ctx.new_path(); ctx.arc(-w / 2 + 34, 0, 11, 0, 7); ctx.set_source_rgb(*INK); ctx.fill()
    text(ctx, txt, 22, 4, size, fill=fg, stroke=INK if fg != INK else None, shadow=False)
    ctx.restore()

def bow(ctx, x, y, s, t, col=XRED):
    """gros nœud de ruban posé sur le vrai tube"""
    if s <= 0.01: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(0.08 * math.sin(t * 3)); ctx.scale(s, s)
    for sx in (-1, 1):
        ink_fill(ctx, lambda c, sx=sx: (c.move_to(0, 0), c.curve_to(sx * 60, -110, sx * 170, -60, sx * 140, 10),
                                       c.curve_to(sx * 120, 60, sx * 40, 30, 0, 0)), col, lw=6)
        ink_fill(ctx, lambda c, sx=sx: (c.move_to(sx * 10, 10), c.line_to(sx * 90, 150), c.line_to(sx * 50, 150),
                                       c.line_to(sx * 0, 30), c.close_path()), col, lw=6)
    ink_fill(ctx, lambda c: c.arc(0, 4, 30, 0, 7), col, lw=6)
    ctx.restore()

def coin(ctx, x, y, s, t, txt='5 €'):
    if s <= 0.01: return
    sq = abs(math.cos(t * 3.2)) * 0.75 + 0.25        # pièce qui tourne
    ctx.save(); ctx.translate(x, y); ctx.scale(s * sq, s)
    ink_fill(ctx, lambda c: c.arc(0, 0, 110, 0, 7), GOLDC, lw=7)
    ctx.set_source_rgba(*INK, 0.25); ctx.set_line_width(5); ctx.new_path(); ctx.arc(0, 0, 86, 0, 7); ctx.stroke()
    ctx.restore()
    if sq > 0.55: text(ctx, txt, x, y + 6, 78 * s, fill=(1, 1, 1))

def mini_tube(ctx, x, y, s, t, rot=0.0):
    """petit tube de dentifrice dessiné (vert, bouchon blanc)"""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    ink_fill(ctx, lambda c: (c.move_to(-40, -70), c.line_to(40, -70), c.line_to(30, 60), c.line_to(-30, 60), c.close_path()), GREEN_D, lw=5)
    ink_fill(ctx, lambda c: c.rectangle(-30, -70, 60, 10), GOLDC, lw=3)
    ink_fill(ctx, lambda c: rrect(c, -20, 60, 40, 28, 6), (1, 1, 1), lw=5)
    ctx.restore()

def week(ctx, x, y, k, t, t0):
    """semaine de 7 cases cochées une par une (« tous les jours »)"""
    if k <= 0.01: return
    days = ('L', 'M', 'M', 'J', 'V', 'S', 'D')
    for i, d in enumerate(days):
        cx = x + (i - 3) * 112
        ink_fill(ctx, lambda c, cx=cx: rrect(c, cx - 48, y - 48, 96, 96, 16), (1, 1, 1), lw=5)
        text(ctx, d, cx, y - 70, 40, fill=(1, 1, 1))
        L.check(ctx, cx - 14, y + 4, 0.75, pop(t, t0 + 0.12 * i, 0.2))

def comment_bubble(ctx, x, y, s, t):
    if s <= 0.01: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(0.06 * math.sin(t * 5))
    ink_fill(ctx, lambda c: (rrect(c, -110, -80, 220, 140, 40), c.move_to(-40, 58), c.line_to(-70, 110), c.line_to(10, 58)), (1, 1, 1), lw=7)
    for i in range(3):
        ctx.new_path(); ctx.arc(-50 + 50 * i, -10, 14, 0, 7); ctx.set_source_rgb(*INK); ctx.fill()
    ctx.restore()

def ines(ctx, t, sh, x, fy, sc, face=1, **kw):
    kw.setdefault('eyes', 'open'); kw.setdefault('brows', 0.3); kw.setdefault('smile', 0.5)
    kw.setdefault('look', (1, 0.1)); kw.setdefault('arms', ('hip', 'hip'))
    mini(ctx, 'ines', 'I', x, fy, t, sh, sc=sc, face=face, hat=True, **kw)

def hamza(ctx, t, sh, x, fy, sc, face=-1, **kw):
    kw.setdefault('eyes', 'open'); kw.setdefault('brows', 0.3); kw.setdefault('smile', 0.7)
    kw.setdefault('look', (-1, 0))
    mini(ctx, 'hamza', 'H', x, fy, t, sh, sc=sc, face=face, **HK, **kw)

# ------------------------------------------------------------------ montage
def draw_ec(ctx, t, sh):
    TL = sh.tl; T = TL.T
    i1, i2, i3, h1, i4, h2, h3, i5, i6, h4, h5 = (T[c] for c, _ in ORDER)
    cap_y = 1190; ban = BAN_A
    ctx.save()
    dx, dy = shake_at(t, i4 + wt('ei_4', 'DENTIFRICE', 0.2), 28, 0.55); ctx.translate(dx, dy)
    if t < i3:                                     # 1. la règle : vrai tube emballé + pièce de 5 € + 4 sacs étiquetés
        footage(ctx, 'd_hero', t, 1.16, 1.04, i3, 470, 800)
        bow(ctx, 395, 470, pop(t, 0.0, 0.3) * 0.85, t)
        sparkle(ctx, 520, 560 + 30 * math.sin(t * 3), 30 + 10 * math.sin(t * 9), t)
        coin(ctx, 760, 560, pop(t, i1 + wt('ei_1', 'CINQ', 1.2), 0.3) * 0.95, t)
        ines(ctx, t, sh, 700 if t < i2 else 190, 1420, 0.44, face=-1 if t < i2 else 1, eyes='open', brows=0.6, smile=0.9,
             look=(-1, 0.2) if t < i2 else (1, 0.1), arms=('point_side', 'hip') if t < i2 else ('cheer', 'hip'),
             jump=14 * abs(math.sin(t * 5)))
        if t >= i2:
            names = ('LÉA', 'SARAH', 'DAVID', 'TOI')
            for j, nm in enumerate(names):
                k = pop(t, i2 + wt('ei_2', 'MÊME', 0.8) + 0.18 * j, 0.25)
                kraft_bag(ctx, 450 + j * 148, 1420, 0.78 * k, t, label=nm, tilt=0.05 * math.sin(t * 3 + j),
                          col=KRAFT if nm != 'TOI' else hexc('#e9c48c'))
            word_pop(ctx, 'LE MÊME POUR TOUS', SAFE_CX + 60, 720, 70, (1, 1, 1), t, i2 + wt('ei_2', 'TOUT', 1.8), rot=0.03)
            word_pop(ctx, 'MAX 5 €', 760, 420, 60, YELC, t, i2 + 0.05, rot=-0.06)
            cap_y = 1000
        else:
            cap_y = 1080
        if t < 0.15: ctx.set_source_rgba(1, 1, 1, 0.6 * (1 - t / 0.15)); ctx.paint()
        if t >= i2: flash(ctx, t - i2)
    elif t < i4:                                   # 2. Hamza arrive avec son gros sac et le vide
        if t < h1:
            u = t - i3
            footage(ctx, 'd_glisse', u, 1.04, 1.1, h1 - i3, 540, 900)
            ines(ctx, t, sh, 230, 1420, 0.42, face=1, eyes='open', brows=0.7, smile=0.6, look=(1, 0), arms=('hip', 'point_side'))
            hx = 1000 - 260 * min(1, u / 0.6)
            hamza(ctx, t, sh, hx, 1420, 0.46, face=-1, walk=t * 14 if u < 0.6 else 0, eyes='happy', brows=0.6, smile=1.0,
                  arms=('grab', 'down'))
            kraft_bag(ctx, hx - 120, 1300, 0.85, t, label='HAMZA', tilt=-0.1)
            word_pop(ctx, 'HAMZA ?', 300, 560, 80, (1, 1, 1), t, i3 + 0.02, rot=-0.05)
            cap_y = 900
        else:
            u = t - h1
            footage(ctx, 'd_duo', u * 0.8, 1.0, 1.1, i4 - h1, 540, 900)
            kraft_bag(ctx, 700, 760, 0.85, t, tilt=2.7 * min(1, u / 0.3))     # sac retourné au-dessus de sa tête
            for j in range(7):                                                # les tubes dessinés tombent
                v = u - 0.25 - 0.09 * j
                if v > 0: mini_tube(ctx, 600 + (j * 67) % 260 - 60, min(1330, 800 + 1600 * v * v), 0.8, t, rot=0.6 * j + 3 * v)
            dust(ctx, 600, 1380, t, h1 + 0.6)
            hamza(ctx, t, sh, 760, 1420, 0.46, face=-1, eyes='happy', brows=0.7, smile=1.0, arms=('cheer', 'cheer'),
                  jump=30 * abs(math.sin(u * 7)))
            ines(ctx, t, sh, 220, 1420, 0.40, face=1, eyes='half', brows=-0.3, smile=0.0, look=(1, -0.2), arms=('hip', 'hip'))
            word_pop(ctx, 'UN POUR CHACUN !', SAFE_CX, 440, 86, MINT, t, h1 + wt('eh_1', 'CHACUN', 1.0), rot=0.04)
            cap_y = 1000
            flash(ctx, u)
    elif t < h2:                                   # 3. « un dentifrice ?! »
        u = t - i4; tk = i4 + wt('ei_4', 'DENTIFRICE', 0.2)
        footage(ctx, 'd_main', u, 1.04, 1.14, h2 - i4, 540, 860)
        if t >= tk:
            ctx.set_source_rgba(*REDX, 0.28 * max(0, 1 - (t - tk) / 0.5)); ctx.paint()
            shock_lines(ctx, 300, 1000, t, r=230)
        ines(ctx, t, sh, 300, 1420, 0.48, face=1, eyes='wide', brows=1.0, smile=-0.9, look=(1, 0), arms=('face', 'face'),
             jump=30 * max(0, math.sin((t - tk) * 9)) if t >= tk else 0)
        hx, hy = head_c(300, 1420, 0.48)
        if t >= tk: vein(ctx, hx + 70, hy - 110, t, 0.9)
        hamza(ctx, t, sh, 770, 1420, 0.38, face=-1, eyes='open', brows=0.4, smile=1.0, arms=('hip', 'hip'))
        stamp(ctx, 'UN DENTIFRICE ?!', SAFE_CX, 560, pop(t, tk, 0.25), XRED, rot=-0.08, size=104)
        cap_y = 880; ban = BAN_B
        flash(ctx, u)
    elif t < i5:                                   # 4. Hamza défend son cadeau : étiquettes sur les vraies images
        ban = BAN_B
        if t < h3:
            u = t - h2; ta = h2 + wt('eh_2', 'AUX', 1.4)
            if t < ta: footage(ctx, 'd_sortie', u * 0.7, 1.05, 1.15, ta - h2, 540, 820)
            else: footage(ctx, 'd_boite', (t - ta) * 0.7, 1.05, 1.15, h3 - ta, 540, 900)
            for j in range(4): leaf(ctx, 140 + j * 230, (t * 140 + j * 300) % 1400 + 300, 1.0, t * 2 + j)
            gift_tag(ctx, 'MISWAK DE DABUR', SAFE_CX + 20, 450, pop(t, h2 + wt('eh_2', 'MISWAK', 0.2)), t, col=GREEN_D, fg=GOLDC,
                     size=66, hook_y=300)
            gift_tag(ctx, 'AUX PLANTES', SAFE_CX - 60, 600, pop(t, h2 + wt('eh_2', 'PLANTES', 1.6)), t, col=MINT, size=70, rot=0.03,
                     hook_y=300)
            gift_tag(ctx, "EXTRAIT PUR D'AL-ARAK", SAFE_CX + 10, 740, pop(t, h2 + wt('eh_2', "L'EXTRAIT", 2.6)), t, size=56,
                     rot=-0.02, hook_y=300)
            flash(ctx, u)
            if t >= ta: flash(ctx, t - ta)
        else:
            u = t - h3
            footage(ctx, 'd_face', 0.4 + u * 0.6, 1.02, 1.12, i5 - h3, 540, 960)
            badge(ctx, 'SUR LA BOÎTE :', SAFE_CX, 430, 66, (1, 1, 1), fg=INK, scale=pop(t, h3 + 0.1), rot=-0.03)
            for j, (lab, pre) in enumerate((('DENTS FORTES', 'DENTS'), ('GENCIVES SAINES', 'GENCIVES'), ('HALEINE FRAÎCHE', 'HALEINE'))):
                gift_tag(ctx, lab, SAFE_CX - 10, 580 + j * 135, pop(t, h3 + wt('eh_3', pre, 1.3 + j * 1.0)), t,
                         col=MINT if j != 1 else hexc('#141414'), fg=INK if j != 1 else MINT, size=64, rot=(-0.04, 0.03, -0.02)[j])
            flash(ctx, u)
        # Hamza vendeur, fier, en bas
        hamza(ctx, t, sh, 760, 1440, 0.36, face=-1, eyes='happy', brows=0.6, smile=1.0, look=(-1, -0.4),
              arms=('point_side', 'hip'), tilt=0.06 * math.sin(t * 3))
        cap_y = 1100
    elif t < i6:                                   # 5. Inès admet : « on s'en sert tous les jours »
        u = t - i5; tj = i5 + wt('ei_5', 'TOUS', 1.1)
        footage(ctx, 'd_pate', u * 0.8, 1.0, 1.08, i6 - i5, 540, 900)
        ok = t >= i5 + wt('ei_5', 'EN', 0.5)
        ines(ctx, t, sh, 270, 1420, 0.44, face=1, eyes='happy' if ok else 'half', brows=0.5 if ok else -0.8,
             smile=0.8 if ok else -0.4, look=(1, 0), arms=('hip', 'hip') if not ok else ('cheer', 'hip'))
        hamza(ctx, t, sh, 780, 1420, 0.38, face=-1, eyes='heart', brows=0.6, smile=1.0, arms=('cheer', 'cheer'),
              jump=24 * abs(math.sin(u * 6)))
        word_pop(ctx, 'BON…', 300, 470, 80, (1, 1, 1), t, i5 + 0.02, rot=-0.05)
        badge(ctx, 'TOUS LES JOURS', SAFE_CX, 600, 80, MINT, fg=INK, scale=pop(t, tj), rot=0.03)
        week(ctx, SAFE_CX, 780, pop(t, tj), t, tj + 0.1)
        cap_y = 980; ban = BAN_B
        flash(ctx, u)
    elif t < h4:                                   # 6. question au spectateur
        u = t - i6; ban = BAN_C
        footage(ctx, 'd_bouchon', u * 0.8, 1.0, 1.08, h4 - i6, 540, 900)
        ctx.set_source_rgba(*XGREEN, 0.42); ctx.paint()
        snow(ctx, t, n=40, alpha=0.8)
        badge(ctx, 'ET TOI,', SAFE_CX, 400, 76, (1, 1, 1), fg=INK, scale=pop(t, i6 + 0.05), rot=-0.03)
        badge(ctx, 'TU APPORTERAIS QUOI ?', SAFE_CX, 520, 74, YELC, fg=INK, scale=pop(t, i6 + wt('ei_6', 'APPORTERAIS', 0.5)), rot=0.03)
        kraft_bag(ctx, 420, 1020, 1.15 * pop(t, i6 + 0.4), t, label='TOI', mark='?', tilt=0.04 * math.sin(t * 3))
        coin(ctx, 720, 700, 0.75 * pop(t, i6 + 0.6), t, txt='5 €')
        kc = pop(t, i6 + wt('ei_6', 'DIS', 1.4))
        if kc > 0.01: comment_bubble(ctx, 740, 1060, kc * 0.8, t)
        cap_y = 1300
        flash(ctx, u)
    else:                                          # 7. prix + appel à l'action
        u = t - h4; ban = BAN_A
        footage(ctx, 'd_debout', 0.3 + min(u, 3.2) * 0.9, 1.0, 1.06, 3, 540, 1000)
        kp = pop(t, h4 + wt('eh_4', 'CINQ', 0.6))
        if t < h5:
            hamza(ctx, t, sh, 700, 1100, 0.40, face=-1, jump=40 * abs(math.sin(u * 6)), eyes='happy', brows=0.6, smile=1.0,
                  arms=('cheer', 'cheer'))
            if kp > 0.01: price_tag(ctx, SAFE_CX - 60, 620, 0.95 * kp, t, 'MOINS DE 5 €', sub=None)
            flash(ctx, u)
        else:
            v = t - h5
            hamza(ctx, t, sh, 660, 895, 0.30, face=-1, eyes='happy' if (v % 2.2) < 1.6 else 'wink', brows=0.5, smile=1.0,
                  look=(-0.6, 0.8), arms=(('down', 'point_down', min(1, v / 0.3)), 'hip'))
            ines(ctx, t, sh, 330, 895, 0.26, face=1, eyes='happy', brows=0.3, smile=0.9, arms=('hip', 'hip'), look=(1, 0.5))
            price_tag(ctx, SAFE_CX - 60, 505, 0.8, t, 'MOINS DE 5 €', sub=None)
            ctx.restore(); L.banner(ctx, t, ban, bg=(1, 1, 1), fg=INK); L.cta(ctx, t, h5 + 0.1); TL.captions(ctx, t, 975); return
    ctx.restore()
    if ban == BAN_A: L.banner(ctx, t, ban, bg=(1, 1, 1), fg=INK)
    elif ban == BAN_B: L.banner(ctx, t, ban, bg=MINT, fg=INK, size=62)
    elif ban: L.banner(ctx, t, ban, bg=YELC, fg=INK, size=62)
    TL.captions(ctx, t, cap_y)

def build_ec():
    TL = L.Timeline(ORDER, PAUSE, WORDS, start=0.04, tail=0.5); T = TL.T
    i1, i2, i3, h1, i4, h2, h3, i5, i6, h4, h5 = (T[c] for c, _ in ORDER)
    tk = i4 + wt('ei_4', 'DENTIFRICE', 0.2)
    sfx = [('pop', 0.02, 0.3), ('sparkle', 0.25, 0.25), ('coins', i1 + wt('ei_1', 'CINQ', 1.2), 0.35),
           ('pop', i2 + wt('ei_2', 'MÊME', 0.8), 0.3), ('pop', i2 + wt('ei_2', 'MÊME', 0.8) + 0.36, 0.3),
           ('pop', i2 + wt('ei_2', 'MÊME', 0.8) + 0.54, 0.35),
           ('whoosh', i3 - 0.03, 0.35), ('swipe', h1 - 0.03, 0.35), ('boing', h1 + 0.25, 0.4),
           ('scratch', i4 - 0.05, 0.45), ('stamp', tk, 0.5),
           ('swipe', h2 - 0.03, 0.35), ('ding', h2 + wt('eh_2', 'PLANTES', 1.6), 0.4), ('ding', h2 + wt('eh_2', "L'EXTRAIT", 2.6), 0.4),
           ('swipe', h3 - 0.03, 0.35), ('ding', h3 + wt('eh_3', 'DENTS', 1.3), 0.45), ('ding', h3 + wt('eh_3', 'GENCIVES', 2.3), 0.45),
           ('ding', h3 + wt('eh_3', 'HALEINE', 3.3), 0.5),
           ('wah', i5 + 0.05, 0.25), ('sparkle', i5 + wt('ei_5', 'TOUS', 1.1), 0.4),
           ('whoosh', i6 - 0.03, 0.45), ('bells', i6 + 0.1, 0.25), ('pop', i6 + wt('ei_6', 'DIS', 1.4), 0.35),
           ('swipe', h4 - 0.03, 0.5), ('coins', h4 + wt('eh_4', 'CINQ', 0.6), 0.55), ('ding', h5 + 0.15, 0.6)]
    sh = Shot('echange_5', TL.dur, draw_ec, TL.voices(), sfx, []); sh.tl = TL
    return [sh], None
