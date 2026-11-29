# -*- coding: utf-8 -*-
"""Tondeuse Philips OneBlade 360 : « Le test du bisou sous le gui ».
   Accroche : mini Inès, sous une branche de gui dessinée au-dessus de la VRAIE image du OneBlade sur une barbe,
   demande au spectateur « Tu veux un bisou sous le gui, avec cette barbe ? ». Mini Hamza, barbe en broussaille
   qui pique (piquants de hérisson), tend les lèvres : « Bah oui ! C'est Noël ! » → « Ça pique comme un hérisson ! REFUSÉ ».
   Il court chercher la solution (vraie main qui prend le OneBlade), vraies images : taille, contours, rase,
   « conçu pour couper les poils, et non la peau » (selon Philips). Il revient : « Alors ? Ça passe ? » → « Bon… d'accord. Ça passe. »
   Prix sur la fiche (aucun chiffre : prix d'après Black Friday non reconfirmé), panier orange,
   question au spectateur « une barbe sous le gui : ça passe ou ça pique ? » sur écran partagé vert/rouge."""
import math, random
from ink import *
from props import *
from fx import *
import scenes as S
from scenes import Shot, clip_len, footage, flash
import sklib as L
from sklib import SAFE_CX
from mini2 import mini, ease_out
from tb_videos import comment_bubble
from rasoir_videos import coupon_note, beard, LIME
import bg_data as BG

WORDS = {c: BG.words_for(c) for c in BG.CUTS}
for w in ('BISOU', 'GUI,', 'BARBE ?', 'NOËL !', 'PIQUE', 'HÉRISSON !', 'REFUSÉ.', 'SOLUTION !', 'PHILIPS', 'ONEBLADE',
          'TAILLE,', 'CONTOURS', 'RASE.', 'POILS,', 'PEAU.', 'PASSE ?', 'PASSE.', 'PRIX,', 'COUPONS,', 'FICHE.',
          'DESSOUS,', 'ORANGE.', 'GUI :', 'PASSE', 'PIQUE ?', 'COMMENTAIRE.'):
    if w not in S.HL: S.HL = S.HL + (w,)
GREEN = hexc('#2fa84f'); GREEN_D = hexc('#1d6b33'); REDL = hexc('#e8263d'); BERRY = hexc('#fbfbf2'); RIB = hexc('#d0182f')
PINK = hexc('#ff6fa5'); NIGHT = hexc('#1b2a4a')
BAN = "LE TEST DU BISOU SOUS LE GUI"
ORDER = [('bg_i1', 'I'), ('bg_h1', 'H'), ('bg_i2', 'I'), ('bg_h2', 'H'), ('bg_i3', 'I'), ('bg_i4', 'I'), ('bg_h3', 'H'),
         ('bg_i5', 'I'), ('bg_i6', 'I'), ('bg_i7', 'I'), ('bg_i8', 'I')]
PAUSE = {'bg_h1': 0.05, 'bg_i2': 0.0, 'bg_h2': 0.05, 'bg_i3': 0.05, 'bg_i4': 0.05, 'bg_h3': 0.1, 'bg_i5': 0.08,
         'bg_i6': 0.1, 'bg_i7': 0.05, 'bg_i8': 0.1}

def wt(clip, prefix, default):
    return next((r for w, r in WORDS.get(clip, []) if w.startswith(prefix)), default)

# ---------------------------------------------------------------- accessoires
def gui(ctx, x, y, s, t, top=330):
    """branche de gui suspendue par un ruban rouge, qui se balance"""
    if s <= 0.01: return
    a = 0.12 * math.sin(t * 2.2)
    ctx.save(); ctx.translate(x, top); ctx.rotate(a)
    L_ = y - top
    ctx.new_path(); ctx.move_to(0, -40); ctx.line_to(0, L_); ctx.set_source_rgb(*INK); ctx.set_line_width(12); ctx.stroke()
    ctx.new_path(); ctx.move_to(0, -40); ctx.line_to(0, L_); ctx.set_source_rgb(*RIB); ctx.set_line_width(6); ctx.stroke()
    ctx.translate(0, L_); ctx.scale(s, s)
    for i, (ang, ln) in enumerate(((-0.9, 120), (-0.35, 140), (0.35, 140), (0.9, 120), (0.0, 110))):
        ctx.save(); ctx.rotate(ang)
        ink_fill(ctx, lambda c: (c.save(), c.translate(0, ln * 0.55), c.scale(34, ln * 0.55), c.arc(0, 0, 1, 0, 7), c.restore()),
                 GREEN if i % 2 else GREEN_D, lw=5)
        ctx.restore()
    for bx, by in ((-26, 30), (22, 36), (0, 58), (-6, 18), (30, 10)):
        ink_fill(ctx, lambda c, bx=bx, by=by: c.arc(bx, by, 15, 0, 7), BERRY, lw=4)
    # noeud
    for sg in (-1, 1):
        ink_fill(ctx, lambda c, sg=sg: (c.move_to(0, 0), c.line_to(sg * 70, -36), c.line_to(sg * 70, 30), c.close_path()), RIB, lw=5)
    ink_fill(ctx, lambda c: c.arc(0, 0, 16, 0, 7), RIB, lw=5)
    ctx.restore()

def spikes(ctx, x, y, sc, t, k=1.0):
    """piquants de hérisson qui sortent de la barbe (centre tête x, y ; échelle sc du personnage)"""
    if k <= 0.01: return
    rnd = random.Random(9)
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc)
    for i in range(22):
        a = math.pi * (0.05 + 0.9 * i / 21) + rnd.uniform(-0.05, 0.05)
        r0 = 150 + 40 * math.sin(a); ln = (95 + rnd.uniform(0, 60)) * k * (1 + 0.08 * math.sin(t * 20 + i))
        px, py = 120 * math.cos(a) * 1.3, 90 + r0 * math.sin(a) * 0.9
        qx, qy = px + ln * math.cos(a), py + ln * math.sin(a)
        ctx.new_path(); ctx.move_to(px - 9 * math.sin(a), py + 9 * math.cos(a)); ctx.line_to(qx, qy)
        ctx.line_to(px + 9 * math.sin(a), py - 9 * math.cos(a)); ctx.close_path()
        ctx.set_source_rgb(*hexc('#3b2516')); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()

def float_hearts(ctx, x, y, t, t0, n=5):
    if t < t0: return
    for i in range(n):
        u = ((t - t0) * 0.8 + i / n) % 1.0
        hx = x + 60 * math.sin(i * 2.1 + u * 6); hy = y - 260 * u
        ctx.save(); ctx.set_source_rgba(*PINK, 1 - u)
        ctx.new_path(); heart(ctx, hx, hy, 34 * (0.6 + 0.4 * u)); ctx.fill_preserve()
        ctx.set_source_rgba(*INK, 1 - u); ctx.set_line_width(4); ctx.stroke(); ctx.restore()

def stamp(ctx, txt, x, y, k, col, rot=-0.12, size=120):
    if k <= 0.01: return
    s = 1 + 1.4 * max(0, 1 - k) if k < 1 else 1
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    w = text_w(ctx, txt, size) + 70
    ctx.new_path(); rrect(ctx, -w / 2, -size * 0.62, w, size * 1.2, 18); ctx.set_source_rgba(1, 1, 1, 0.85); ctx.fill_preserve()
    ctx.set_source_rgb(*col); ctx.set_line_width(12); ctx.stroke()
    text(ctx, txt, 0, 4, size, fill=col, stroke=None, shadow=False)
    ctx.restore()

def ines(ctx, t, sh, x=210, fy=1385, sc=0.5, **kw):
    kw.setdefault('eyes', 'open'); kw.setdefault('brows', 0.4); kw.setdefault('smile', 0.6)
    mini(ctx, 'ines', 'I', x, fy, t, sh, sc=sc, arms=kw.pop('arms', ('hip', 'point_side')), face=1, **kw)

def hamza(ctx, t, sh, x=740, fy=1385, sc=0.5, look='bush', spk=0.0, **kw):
    kw.setdefault('eyes', 'open'); kw.setdefault('brows', 0.0); kw.setdefault('smile', 0.6)
    jump = kw.get('jump', 0.0)
    mini(ctx, 'hamza', 'H', x, fy, t, sh, sc=sc, arms=kw.pop('arms', ('hip', 'hip')), face=-1, **kw)
    hy = fy - 770 * sc - jump
    if look != 'clean':
        spikes(ctx, x, hy, sc, t, spk)
        beard(ctx, x, hy, sc, look, t)

def check_line(ctx, txt, x, y, k, col=LIME):
    badge(ctx, txt, x, y, 76, col, fg=INK, scale=k, rot=-0.03)
    L.check(ctx, x + text_w(ctx, txt, 76) / 2 + 60, y, 0.75, k)

def lower_third(ctx, t, t0, y=1060):
    k = ease_out((t - t0) / 0.3)
    if k <= 0: return
    x = -500 + 560 * k
    ctx.new_path(); rrect(ctx, x, y - 44, 600, 88, 12); ctx.set_source_rgb(1, 1, 1); ctx.fill_preserve()
    ctx.set_source_rgb(*INK); ctx.set_line_width(5); ctx.stroke()
    ctx.new_path(); rrect(ctx, x, y + 34, 420, 52, 10); ctx.set_source_rgb(*LIME); ctx.fill_preserve()
    ctx.set_source_rgb(*INK); ctx.set_line_width(5); ctx.stroke()
    text(ctx, 'PHILIPS ONEBLADE 360', x + 300, y + 2, 54, fill=INK, stroke=None, shadow=False)
    text(ctx, 'la solution de Hamza', x + 210, y + 62, 36, font='Patrick Hand', fill=INK, stroke=None, shadow=False)

def split_card(ctx, x, w, col, lab, sub, k, t):
    if k <= 0.01: return
    ctx.save(); ctx.translate(x + w / 2, 690); ctx.scale(k, k); ctx.rotate(0.03 * math.sin(t * 3 + x))
    ctx.new_path(); rrect(ctx, -w / 2 + 6, -190 + 8, w, 380, 28); ctx.set_source_rgba(*INK, 0.5); ctx.fill()
    ink_fill(ctx, lambda c: rrect(c, -w / 2, -190, w, 380, 28), col, lw=6)
    text(ctx, lab, 0, -60, 92, fill=(1, 1, 1))
    text(ctx, sub, 0, 40, 40, font='Patrick Hand', fill=(1, 1, 1), sw=5, max_w=w - 30)
    ctx.restore()

# ---------------------------------------------------------------- scènes
def draw_bg(ctx, t, sh):
    TL = sh.tl; T = TL.T; i1, h1, i2, h2, i3, i4, h3, i5, i6, i7, i8 = (T[c] for c, _ in ORDER)
    cap_y = 1250; ban = True
    ctx.save()
    if t < h1:                                     # 1. accroche : vraie barbe + OneBlade, gui au-dessus
        footage(ctx, 'r_rase', 0.3 + t, 1.0, 1.08, h1, 540, 600)
        gui(ctx, 480, 600 + 20 * math.sin(t * 3), 1.1 * pop(t, 0.0, 0.25), t)
        badge(ctx, 'ÇA PIQUE OU ÇA PASSE ?', SAFE_CX, 420, 84, RIB, fg=(1, 1, 1), scale=pop(t, 0.0, 0.25), rot=-0.04)
        ines(ctx, t, sh, x=200, eyes='half', brows=1.0, smile=0.8, arms=('hip', 'point_side'), jump=abs(math.sin(t * 6)) * 10)
        hamza(ctx, t, sh, x=740, sc=0.56, eyes='happy', smile=1.0, arms=('hip', 'wave'), spk=0.8)
        if t < 0.15: ctx.set_source_rgba(1, 1, 1, 0.7 * (1 - t / 0.15)); ctx.paint()
        cap_y = 1250
    elif t < i2:                                   # 2. Hamza : « Bah oui ! C'est Noël ! » (il tend les lèvres)
        u = t - h1
        footage(ctx, 'r_rase', 1.4 + u, 1.08, 1.14, 1.4, 540, 600)
        gui(ctx, 470, 560, 1.0, t)
        hx = 760 - 200 * ease_out(u / 0.8)
        hamza(ctx, t, sh, x=hx, eyes='heart', smile=1.0, arms=('cheer', 'cheer'), spk=0.6, jump=abs(math.sin(u * 9)) * 18)
        ines(ctx, t, sh, x=200, eyes='wide', brows=0.9, smile=0.2, arms=('hip', 'hip'))
        float_hearts(ctx, hx, 900, t, h1 + 0.1, 4)
        badge(ctx, "C'EST NOËL !", SAFE_CX + 60, 700, 90, RIB, fg=(1, 1, 1), scale=pop(t, h1 + wt('bg_h1', 'NOËL', 0.6)), rot=0.04)
        flash(ctx, u)
        cap_y = 1250
    elif t < h2:                                   # 3. « Ça pique comme un hérisson ! REFUSÉ. »
        u = t - i2
        footage(ctx, 'r_rase', 2.2 + u * 0.6, 1.16, 1.24, 2.6, 540, 520)
        gui(ctx, 470, 560, 1.0, t)
        tp = i2 + wt('bg_i2', 'PIQUE', 0.2)
        spk = 1.0 + 0.6 * ease_out((t - tp) / 0.3) if t > tp else 0.6
        hamza(ctx, t, sh, x=560, eyes='tiny' if t > i2 + wt('bg_i2', 'REFUSÉ', 1.7) else 'happy', smile=0.1 if t > i2 + 1.7 else 0.9,
              arms=('hip', 'hip'), spk=spk)
        if t > tp: shock_lines(ctx, 560, 1000, t, r=260)
        ines(ctx, t, sh, x=200 - 40 * ease_out((t - tp) / 0.3), eyes='wide', brows=1.0, smile=0.0, arms=('face', 'face'),
             body_rot=-0.15 if t > tp else 0.0)
        badge(ctx, 'AÏE ! ÇA PIQUE !', SAFE_CX, 520, 84, hexc('#3b2516'), fg=(1, 1, 1), scale=pop(t, tp), rot=-0.05)
        stamp(ctx, 'REFUSÉ', SAFE_CX, 760, pop(t, i2 + wt('bg_i2', 'REFUSÉ', 1.7), 0.25), REDL)
        flash(ctx, u)
        cap_y = 1250
    elif t < i3:                                   # 4. « Attends, attends ! J'ai une solution ! » : la main prend le OneBlade
        u = t - h2
        footage(ctx, 'r_prise', 0.5 + u * 1.1, 1.0, 1.06, 2.0, 540, 900)
        hx = 900 - 520 * min(1, u / 1.2)
        hamza(ctx, t, sh, x=hx, fy=1400, sc=0.42, eyes='wide', brows=1.0, smile=0.3, arms=('run', 'run'), walk=t * 16, spk=0.5)
        sweat(ctx, hx + 50, 1400 - 380, t, 1.0)
        ts = h2 + wt('bg_h2', 'SOLUTION', 0.9)
        badge(ctx, "J'AI UNE SOLUTION !", SAFE_CX, 500, 84, LIME, fg=INK, scale=pop(t, ts), rot=-0.04)
        flash(ctx, u)
        cap_y = 1220
    elif t < i4:                                   # 5. il taille, fait les contours et rase (vraies images)
        u = t - i3
        if u < 1.5: footage(ctx, 'r_rase', 2.0 + u, 1.02, 1.08, 1.5, 520, 800)
        else: footage(ctx, 'r_rase2', 0.3 + (u - 1.5), 1.0, 1.06, 2.2, 540, 800)
        lower_third(ctx, t, i3 + 0.05, y=940)
        for j, (lab, pre, d) in enumerate((('TAILLE', 'TAILLE', 1.9), ('CONTOURS', 'CONTOURS', 2.6), ('RASE', 'RASE', 3.1))):
            check_line(ctx, lab, 330, 560 + j * 120, pop(t, i3 + wt('bg_i3', pre, d)))
        flash(ctx, u if u < 1.5 else u - 1.5)
        cap_y = 1250
    elif t < h3:                                   # 6. conçu pour couper les poils, et non la peau
        u = t - i4
        footage(ctx, 'r_lisse2', 0.2 + u, 1.0, 1.06, 2.2, 540, 800)
        check_line(ctx, 'LES POILS', 330, 560, pop(t, i4 + wt('bg_i4', 'POILS', 0.9)))
        kp = pop(t, i4 + wt('bg_i4', 'NON', 1.5) - 0.1)
        badge(ctx, 'PAS LA PEAU', 330, 690, 76, (1, 1, 1), fg=INK, scale=kp, rot=0.03)
        if kp > 0:
            ctx.save(); ctx.translate(330 + text_w(ctx, 'PAS LA PEAU', 76) / 2 + 60, 690); ctx.scale(kp, kp)
            ink_fill(ctx, lambda c: c.arc(0, 0, 30, 0, 7), REDL, lw=5)
            ctx.new_path(); ctx.move_to(-12, -12); ctx.line_to(12, 12); ctx.move_to(12, -12); ctx.line_to(-12, 12)
            ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(7); ctx.set_line_cap(1); ctx.stroke(); ctx.restore()
        if kp > 0: text(ctx, 'conçu pour couper les poils et non la peau, selon Philips', SAFE_CX, 800, 34, font='Patrick Hand', fill=(1, 1, 1), sw=5, max_w=820)
        flash(ctx, u)
        cap_y = 1250
    elif t < i5:                                   # 7. Hamza revient rasé : « Alors ? Ça passe ? »
        u = t - h3
        footage(ctx, 'r_lisse', 0.3 + u, 1.0, 1.05, 2.0, 540, 800)
        gui(ctx, 480, 640, 1.0, t)
        hamza(ctx, t, sh, x=600, look='clean', eyes='open', brows=0.8, smile=0.7, arms=('point_side', 'hip'))
        ines(ctx, t, sh, x=220, eyes='half', brows=0.6, smile=0.3, arms=('chin', 'hip'))
        for i in range(3): sparkle(ctx, 560 + 70 * i, 960 - 30 * (i % 2), 22, t, ph=i)
        flash(ctx, u)
        cap_y = 1250
    elif t < i6:                                   # 8. « Bon… d'accord. Ça passe. » : le bisou
        u = t - i5
        footage(ctx, 'r_lisse', 1.5 + u * 0.5, 1.05, 1.1, 2.0, 540, 800)
        gui(ctx, 450, 640, 1.0, t)
        tk = i5 + wt('bg_i5', 'ÇA', 0.85)
        ok = t >= tk
        ix = 220 + (110 * ease_out((t - tk) / 0.3) if ok else 0)
        hamza(ctx, t, sh, x=600, look='clean', eyes='heart' if ok else 'open', brows=0.8, smile=1.0, arms=('cheer', 'hip') if ok else ('hip', 'hip'))
        ines(ctx, t, sh, x=ix, eyes='closed' if ok else 'half', brows=0.5, smile=1.0 if ok else 0.2,
             arms=('lips', 'hip') if ok else ('hip', 'hip'), jump=12 * abs(math.sin(u * 8)) if ok else 0)
        float_hearts(ctx, 470, 940, t, tk, 7)
        stamp(ctx, 'ÇA PASSE !', SAFE_CX, 520, pop(t, tk, 0.25), GREEN, rot=0.08, size=110)
        flash(ctx, u)
        cap_y = 1250
    elif t < i7:                                   # 9. le prix est sur la fiche
        u = t - i6
        footage(ctx, 'r_kit2', 0.3 + u * 0.8, 1.0, 1.06, 2.0, 540, 900)
        badge(ctx, 'LE PRIX AVEC LES COUPONS', SAFE_CX, 540, 64, (1, 1, 1), fg=INK, scale=pop(t, i6 + 0.05), rot=-0.03)
        badge(ctx, 'EST SUR LA FICHE', SAFE_CX, 660, 92, LIME, fg=INK, scale=pop(t, i6 + wt('bg_i6', 'EST', 1.1)), rot=0.03)
        coupon_note(ctx, y=780)
        flash(ctx, u)
        cap_y = 1290; ban = True
    elif t < i8:                                   # 10. appel à l'action
        u = t - i7
        footage(ctx, 'r_kit', 0.5 + u * 0.5, 1.05, 1.1, 2.5, 540, 1000)
        badge(ctx, 'PHILIPS ONEBLADE 360', SAFE_CX, 520, 70, LIME, fg=INK, scale=pop(t, i7 + 0.05), rot=-0.03)
        coupon_note(ctx, y=640)
        ines(ctx, t, sh, x=790, fy=1075, sc=0.34, eyes='happy', smile=1.0, arms=('wave', 'point_down'))
        ctx.restore(); L.banner(ctx, t, BAN, bg=LIME, fg=INK)
        L.cta(ctx, t, i7 + 0.25); TL.captions(ctx, t, 900); flash(ctx, u); return
    else:                                          # 11. question au spectateur : ça passe ou ça pique ?
        u = t - i8
        footage(ctx, 'r_kit2', 1.0 + u * 0.4, 1.0, 1.04, 4.0, 540, 900)
        ctx.set_source_rgba(0.05, 0.1, 0.2, 0.35); ctx.paint()
        gui(ctx, SAFE_CX, 400, 0.55, t)
        split_card(ctx, 90, 380, GREEN, 'ÇA PASSE', 'barbe ou pas, bisou OK', pop(t, i8 + wt('bg_i8', 'PASSE', 1.4)), t)
        split_card(ctx, 490, 380, REDL, 'ÇA PIQUE', 'pas de bisou !', pop(t, i8 + wt('bg_i8', 'PIQUE', 1.9)), t)
        comment_bubble(ctx, 800, 470, 0.55 * pop(t, i8 + wt('bg_i8', 'DIS-LE', 2.4)), t)
        ctx.restore(); L.banner(ctx, t, BAN, bg=LIME, fg=INK)
        L.cta(ctx, t, i7 + 0.25); TL.captions(ctx, t, 975, size=84); flash(ctx, u); return
    ctx.restore()
    if ban: L.banner(ctx, t, BAN, bg=LIME, fg=INK)
    TL.captions(ctx, t, cap_y)

def build_bg():
    TL = L.Timeline(ORDER, PAUSE, WORDS, start=0.05, gap=0.05, tail=0.8); T = TL.T
    i1, h1, i2, h2, i3, i4, h3, i5, i6, i7, i8 = (T[c] for c, _ in ORDER)
    sfx = [('whoosh', 0.0, 0.3), ('bells', 1.3, 0.25), ('pop', 0.02, 0.3),
           ('boing', h1 + 0.05, 0.45), ('heart', h1 + 0.2, 0.4), ('sparkle', h1 + wt('bg_h1', 'NOËL', 0.6), 0.4),
           ('buzz', i2 + wt('bg_i2', 'PIQUE', 0.2), 0.35), ('scratch', i2 + wt('bg_i2', 'HÉRISSON', 0.9), 0.35),
           ('stamp', i2 + wt('bg_i2', 'REFUSÉ', 1.7), 0.7),
           ('whoosh', h2 - 0.02, 0.5), ('swipe', h2 + 0.5, 0.35), ('ding', h2 + wt('bg_h2', 'SOLUTION', 0.9), 0.5),
           ('swipe', i3 - 0.02, 0.5), ('ding', i3 + wt('bg_i3', 'TAILLE', 1.9), 0.5), ('ding', i3 + wt('bg_i3', 'CONTOURS', 2.6), 0.5),
           ('ding', i3 + wt('bg_i3', 'RASE', 3.1), 0.5),
           ('swipe', i4 - 0.02, 0.45), ('pop', i4 + wt('bg_i4', 'POILS', 0.9), 0.45), ('pop', i4 + wt('bg_i4', 'PEAU', 1.6), 0.45),
           ('whoosh', h3 - 0.02, 0.5), ('sparkle', h3 + 0.1, 0.5),
           ('heart', i5 + wt('bg_i5', 'ÇA', 0.85), 0.7), ('bells', i5 + wt('bg_i5', 'ÇA', 0.85) + 0.05, 0.4),
           ('swipe', i6 - 0.03, 0.5), ('pop', i6 + 0.05, 0.45), ('ding', i6 + wt('bg_i6', 'FICHE', 1.4), 0.5),
           ('whoosh', i7 - 0.03, 0.5), ('ding', i7 + 0.3, 0.7),
           ('swipe', i8 - 0.03, 0.5), ('pop', i8 + wt('bg_i8', 'PASSE', 1.4), 0.45), ('pop', i8 + wt('bg_i8', 'PIQUE', 1.9), 0.45),
           ('bells', i8 + wt('bg_i8', 'DIS-LE', 2.4), 0.35)]
    sh = Shot('bisou_gui', TL.dur, draw_bg, TL.voices(), sfx, []); sh.tl = TL
    return [sh], None
