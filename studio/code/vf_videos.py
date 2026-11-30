# -*- coding: utf-8 -*-
"""Tondeuse Philips OneBlade 360 : « VRAI OU FAUX ? », le quiz des doutes d'acheteur.
   Plateau de jeu télé dessiné par-dessus les VRAIES images : mini Sarah animatrice, mini Hamza candidat trop sûr de lui
   derrière son pupitre à buzzer. 3 questions, boutons VRAI / FAUX, minuteur :
   1. « il rase d'aussi près qu'une lame classique ? » Hamza : « Vrai ! » → FAUX (ne rase pas d'aussi près, préserve la peau) ;
   2. « il passe sous l'eau ? » Hamza : « Faux ! » → VRAI (étanche) ;
   3. « il glisse même à contre-sens ? » Hamza : « Euh… vrai ? » → VRAI (la lame glisse en douceur, même à contre-sens).
   Score de Hamza 1/3. Prix sur la fiche (aucun chiffre : prix d'après Black Friday non reconfirmé), panier orange,
   question au spectateur « tu as eu combien de bonnes réponses sur trois ? »."""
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
from rasoir_videos import coupon_note, LIME
from bg_videos import stamp
import vf_data as VF

WORDS = {c: VF.words_for(c) for c in VF.CUTS}
for w in ('VRAI', 'FAUX ?', 'FAUX !', 'VRAI !', 'VRAI.', 'VRAI ?', 'LAME', 'CLASSIQUE ?', 'PHILIPS', 'ONEBLADE', 'PRÉSERVE', 'PEAU.',
          "L'EAU ?", 'ÉTANCHE.', 'CONTRE-SENS ?', 'CONTRE-SENS.', 'DOUCEUR,', 'PRIX,', 'COUPONS,', 'FICHE.', 'DESSOUS,',
          'ORANGE.', 'COMBIEN', 'TROIS ?', 'COMMENTAIRE.'):
    if w not in S.HL: S.HL = S.HL + (w,)
GREEN = hexc('#2fa84f'); REDL = hexc('#e8263d'); BLUE = hexc('#2e7bd6'); NAVY = hexc('#1b2350'); GOLD = hexc('#f6c453')
WATER = hexc('#59b8ff')
BAN = "VRAI OU FAUX ?"
ORDER = [('vf_s1', 'S'), ('vf_h1', 'H'), ('vf_s2', 'S'), ('vf_s3', 'S'), ('vf_h3', 'H'), ('vf_s4', 'S'),
         ('vf_s5', 'S'), ('vf_h4', 'H'), ('vf_s6', 'S'), ('vf_s7', 'S'), ('vf_s8', 'S'), ('vf_s9', 'S')]
PAUSE = {'vf_s3': 0.06, 'vf_s5': 0.06, 'vf_s7': 0.04, 'vf_s9': 0.04}

def wt(clip, prefix, default):
    return next((r for w, r in WORDS.get(clip, []) if w.startswith(prefix)), default)

# ---------------------------------------------------------------- plateau de jeu
def q_card(ctx, num, txt, k, t):
    """carte question sous le bandeau : onglet QUESTION n/3 + énoncé"""
    if k <= 0.01: return
    ctx.save(); ctx.translate(SAFE_CX, 445); ctx.scale(k, k); ctx.rotate(0.012 * math.sin(t * 3))
    w = 820
    ctx.new_path(); rrect(ctx, -w / 2 + 8, -70 + 10, w, 150, 26); ctx.set_source_rgba(*INK, 0.5); ctx.fill()
    ink_fill(ctx, lambda c: rrect(c, -w / 2, -70, w, 150, 26), NAVY, lw=6)
    badge(ctx, f'QUESTION {num}/3', -w / 2 + 150, -72, 40, GOLD, fg=INK, rot=-0.04)
    text(ctx, txt, 0, 10, 58, fill=(1, 1, 1), sw=5, max_w=w - 50)
    ctx.restore()

def buttons(ctx, t, lit=None, k=1.0, y=1060, good=None):
    """deux gros boutons VRAI / FAUX ; lit = bouton enfoncé par Hamza ; good = bonne réponse (entourée)"""
    if k <= 0.01: return
    for lab, x, col in (('VRAI', 335, GREEN), ('FAUX', 565, REDL)):
        on = lit == lab; g = good == lab
        s = k * (1.08 + 0.04 * math.sin(t * 14) if on or g else 1.0)
        ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
        if g:
            ctx.new_path(); rrect(ctx, -122, -62, 244, 124, 36); ctx.set_source_rgb(*GOLD); ctx.set_line_width(16); ctx.stroke()
        ctx.new_path(); rrect(ctx, -105 + 6, -48 + 10, 210, 96, 30); ctx.set_source_rgba(*INK, 0.55); ctx.fill()
        fill = col if (on or g or lit is None) else tuple(0.55 * c + 0.3 for c in col)
        ink_fill(ctx, lambda c: rrect(c, -105, -48, 210, 96, 30), fill, lw=6)
        text(ctx, lab, 0, 4, 70, fill=(1, 1, 1))
        ctx.restore()

def timer(ctx, t, t0, t1, x=820, y=560):
    """minuteur rond qui se vide pendant la question"""
    if t < t0: return
    u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
    ink_fill(ctx, lambda c: c.arc(x, y, 62, 0, 7), (1, 1, 1), lw=6)
    ctx.new_path(); ctx.move_to(x, y); ctx.arc(x, y, 50, -math.pi / 2, -math.pi / 2 + 2 * math.pi * (1 - u)); ctx.close_path()
    ctx.set_source_rgb(*(REDL if u > 0.66 else GOLD)); ctx.fill()
    text(ctx, str(max(1, 3 - int(u * 3))), x, y + 4, 56, fill=(1, 1, 1))

def podium(ctx, t, x, score, press=0.0):
    """pupitre du candidat avec buzzer rouge et score"""
    y = 1255
    ink_fill(ctx, lambda c: (c.move_to(x - 135, y), c.line_to(x + 135, y), c.line_to(x + 110, y + 180), c.line_to(x - 110, y + 180), c.close_path()),
             BLUE, lw=6)
    ink_fill(ctx, lambda c: rrect(c, x - 150, y - 22, 300, 34, 10), NAVY, lw=6)
    # buzzer
    by = y - 30 + 10 * press
    ink_fill(ctx, lambda c: rrect(c, x - 52, y - 40, 104, 26, 8), hexc('#333333'), lw=5)
    ctx.save(); ctx.translate(x, by); ctx.scale(1, 0.55)
    ink_fill(ctx, lambda c: c.arc(0, 0, 44, math.pi, 2 * math.pi), REDL, lw=6)
    ctx.restore()
    text(ctx, 'HAMZA', x, y + 50, 44, fill=GOLD, sw=4)
    text(ctx, f'{score}/3', x, y + 110, 62, fill=(1, 1, 1), sw=5)

def hamza(ctx, t, sh, x=790, sc=0.4, score=0, press=0.0, **kw):
    kw.setdefault('eyes', 'open'); kw.setdefault('brows', 0.2); kw.setdefault('smile', 0.6)
    mini(ctx, 'hamza', 'H', x, 1360, t, sh, sc=sc, arms=kw.pop('arms', ('hip', 'point_down')), face=-1, **kw)
    podium(ctx, t, x, score, press)

def sarah(ctx, t, sh, x=115, fy=1385, sc=0.3, **kw):
    kw.setdefault('eyes', 'open'); kw.setdefault('brows', 0.4); kw.setdefault('smile', 0.7)
    kw.setdefault('look', (1, 0.1))
    mini(ctx, 'sarah', 'S', x, fy, t, sh, sc=sc, arms=kw.pop('arms', ('hip', 'point_side')), face=1, **kw)
    # micro de l'animatrice (main gauche, côté hanche)
    mx, my = x - 160 * sc, fy - 750 * sc
    ctx.save(); ctx.translate(mx, my); ctx.rotate(-0.3)
    ink_fill(ctx, lambda c: rrect(c, -9, 0, 18, 80, 6), hexc('#333333'), lw=4)
    ink_fill(ctx, lambda c: c.arc(0, -6, 20, 0, 7), hexc('#9aa0a8'), lw=4)
    ctx.restore()

def drops(ctx, t, t0, n=16, seed=4):
    if t < t0: return
    rnd = random.Random(seed)
    for i in range(n):
        x = rnd.uniform(110, 880); sp = rnd.uniform(700, 1100); ph = rnd.uniform(0, 1)
        y = 520 + ((t - t0) * sp + ph * 600) % 650
        ctx.save(); ctx.translate(x, y); ctx.scale(0.8 + 0.4 * (i % 3) / 2, 0.8 + 0.4 * (i % 3) / 2)
        ink_fill(ctx, lambda c: (c.move_to(0, -34), c.curve_to(18, -6, 22, 6, 0, 22), c.curve_to(-22, 6, -18, -6, 0, -34)), WATER, lw=4)
        ctx.restore()

def updown(ctx, x, y, t, k):
    """double flèche haut / bas : dans le sens et à contre-sens"""
    if k <= 0.01: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    o = 14 * math.sin(t * 8)
    for sg, col in ((-1, GREEN), (1, GOLD)):
        ctx.save(); ctx.translate(sg * 55, 0)
        ink_fill(ctx, lambda c: (c.move_to(-18, -sg * 80 + o * sg), c.line_to(18, -sg * 80 + o * sg), c.line_to(18, sg * 40 + o * sg),
                                 c.line_to(42, sg * 40 + o * sg), c.line_to(0, sg * 100 + o * sg), c.line_to(-42, sg * 40 + o * sg),
                                 c.line_to(-18, sg * 40 + o * sg), c.close_path()), col, lw=5)
        ctx.restore()
    ctx.restore()

def confetti(ctx, t, t0, n=40, seed=7):
    if t < t0 or t > t0 + 1.6: return
    rnd = random.Random(seed); u = t - t0
    for i in range(n):
        x = SAFE_CX + rnd.uniform(-420, 420) + 40 * math.sin(u * 4 + i)
        y = 300 + rnd.uniform(0, 200) + 700 * u * rnd.uniform(0.6, 1.2)
        ctx.save(); ctx.translate(x, y); ctx.rotate(u * 8 + i)
        ctx.set_source_rgb(*(GOLD, GREEN, REDL, WATER, LIME)[i % 5]); ctx.rectangle(-9, -5, 18, 10); ctx.fill(); ctx.restore()

def score_card(ctx, x, lab, col, k, t, i):
    if k <= 0.01: return
    ctx.save(); ctx.translate(x, 700 + 12 * math.sin(t * 4 + i)); ctx.scale(k, k)
    ctx.new_path(); rrect(ctx, -90 + 6, -90 + 8, 180, 180, 26); ctx.set_source_rgba(*INK, 0.5); ctx.fill()
    ink_fill(ctx, lambda c: rrect(c, -90, -90, 180, 180, 26), col, lw=6)
    text(ctx, lab, 0, 6, 86, fill=(1, 1, 1))
    ctx.restore()

def answer(ctx, t, t0, good):
    """tampon VRAI ! / FAUX ! + bonne réponse entourée"""
    col = GREEN if good == 'VRAI' else REDL
    stamp(ctx, good + ' !', SAFE_CX, 660, pop(t, t0, 0.22), col, rot=-0.1 if good == 'FAUX' else 0.08, size=150)

# ---------------------------------------------------------------- scènes
def draw_vf(ctx, t, sh):
    TL = sh.tl; T = TL.T
    s1, h1, s2, s3, h3, s4, s5, h4, s6, s7, s8, s9 = (T[c] for c, _ in ORDER)
    cap_y = 905
    ctx.save()
    if t < s2:                                     # Q1 : il rase d'aussi près qu'une lame classique ? Hamza : « Vrai ! »
        footage(ctx, 'r_rase', 0.3 + t * 0.9, 1.0, 1.1, s2, 540, 700)
        q_card(ctx, 1, "IL RASE D'AUSSI PRÈS QU'UNE LAME ?", pop(t, 0.0, 0.25), t)
        on = t >= h1
        buttons(ctx, t, lit='VRAI' if on else None, k=pop(t, 0.1, 0.25))
        timer(ctx, t, 0.3, h1)
        sarah(ctx, t, sh, eyes='happy' if t < 1.0 else 'open', arms=('hip', 'point_side'), jump=abs(math.sin(t * 6)) * 8 if t < 1.2 else 0)
        hamza(ctx, t, sh, eyes='half' if on else 'open', brows=-0.3 if on else 0.2, smile=1.0, score=0,
              arms=('hip', 'point_down') if on else ('hip', 'hip'), press=1.0 if h1 <= t < h1 + 0.3 else 0.0)
        if on: badge(ctx, 'ÉVIDEMMENT !', 760, 990 - 30 * ease_out((t - h1) / 0.3), 46, (1, 1, 1), fg=INK, scale=pop(t, h1), rot=0.05)
        if t < 0.15: ctx.set_source_rgba(1, 1, 1, 0.7 * (1 - t / 0.15)); ctx.paint()
    elif t < s3:                                   # FAUX ! ne rase pas d'aussi près, préserve la peau
        u = t - s2
        tp = s2 + wt('vf_s2', 'PRÉSERVE', 3.3)
        if t < tp: footage(ctx, 'r_rase2', 0.2 + u * 0.8, 1.04, 1.12, tp - s2, 540, 700)
        else: footage(ctx, 'r_lisse2', 0.3 + (t - tp), 1.0, 1.06, 2.0, 540, 760)
        q_card(ctx, 1, "IL RASE D'AUSSI PRÈS QU'UNE LAME ?", 1.0, t)
        buttons(ctx, t, lit='VRAI', good='FAUX' if u > 0.1 else None)
        if u < 1.2: answer(ctx, t, s2, 'FAUX')
        else:
            badge(ctx, "PAS D'AUSSI PRÈS…", SAFE_CX, 610, 70, (1, 1, 1), fg=INK, scale=pop(t, s2 + 1.2), rot=-0.03)
            badge(ctx, '… ET ÇA PRÉSERVE LA PEAU', SAFE_CX, 715, 64, LIME, fg=INK, scale=pop(t, tp - 0.1), rot=0.03)
        sarah(ctx, t, sh, eyes='wink' if u < 1.2 else 'open', smile=0.9, arms=('hip', 'point_side'))
        hamza(ctx, t, sh, eyes='tiny', brows=1.0, smile=0.0, score=0, arms=('face', 'face') if u < 1.5 else ('hip', 'hip'),
              sq=0.08 * ease_out(u / 0.4))
        if u > 0.2: sweat(ctx, 840, 1030, t, 0.9)
        if u < 0.5: shock_lines(ctx, 790, 1090, t, r=170)
        flash(ctx, u)
    elif t < s5:                                   # Q2 : il passe sous l'eau ? Hamza : « Faux ! » → VRAI, étanche
        u = t - s3
        footage(ctx, 'r_prise' if t < s4 else 'r_kit2', (u if t < s4 else t - s4) * 0.9 + 0.3, 1.0, 1.08, 2.0, 540, 900)
        q_card(ctx, 2, "IL PASSE SOUS L'EAU ?", pop(t, s3, 0.25), t)
        on = t >= h3
        good = 'VRAI' if t >= s4 else None
        buttons(ctx, t, lit='FAUX' if on else None, good=good)
        if t < s4: timer(ctx, t, s3, h3)
        if t >= s4:
            drops(ctx, t, s4)
            if t < s4 + 0.7: answer(ctx, t, s4, 'VRAI')
            else: badge(ctx, 'ÉTANCHE', SAFE_CX, 650, 110, WATER, fg=(1, 1, 1), scale=pop(t, s4 + 0.7), rot=-0.04)
        sarah(ctx, t, sh, eyes='half' if t < s4 else 'happy', arms=('hip', 'point_side'))
        hamza(ctx, t, sh, eyes=('half' if on else 'open') if t < s4 else 'wide', brows=-0.3 if t < s4 else 1.0,
              smile=1.0 if t < s4 else 0.0, score=0, arms=('point_down', 'hip') if on and t < s4 else ('hip', 'hip'),
              press=1.0 if h3 <= t < h3 + 0.3 else 0.0)
        if on and t < s4: badge(ctx, 'JAMAIS DE LA VIE !', 720, 990, 40, (1, 1, 1), fg=INK, scale=pop(t, h3), rot=0.05)
        if t >= s4: sweat(ctx, 840, 1030, t, 1.1); vein(ctx, 760, 1010, t, 0.8)
        flash(ctx, u if t < s4 else t - s4)
    elif t < s7:                                   # Q3 : il glisse même à contre-sens ? « Euh… vrai ? » → VRAI
        u = t - s5
        if t < s6: footage(ctx, 'r_rase', 1.0 + u * 0.9, 1.06, 1.14, 2.5, 540, 650)
        else: footage(ctx, 'r_rase2', 1.2 + (t - s6) * 0.8, 1.0, 1.08, 2.6, 540, 650)
        q_card(ctx, 3, 'IL GLISSE MÊME À CONTRE-SENS ?', pop(t, s5, 0.25), t)
        on = t >= h4 + wt('vf_h4', 'VRAI', 0.6)
        good = 'VRAI' if t >= s6 else None
        buttons(ctx, t, lit='VRAI' if on else None, good=good)
        if t < s6: timer(ctx, t, s5, h4 + 0.6)
        updown(ctx, 820, 690, t, pop(t, s5 + wt('vf_s5', 'CONTRE', 0.9)) * (0 if t >= s6 and t < s6 + 0.7 else 1))
        if t >= s6:
            confetti(ctx, t, s6)
            if t < s6 + 0.7: answer(ctx, t, s6, 'VRAI')
            else:
                badge(ctx, 'GLISSE EN DOUCEUR', SAFE_CX - 60, 605, 70, LIME, fg=INK, scale=pop(t, s6 + 0.7), rot=-0.03)
                badge(ctx, 'MÊME À CONTRE-SENS', SAFE_CX - 60, 705, 64, (1, 1, 1), fg=INK, scale=pop(t, s6 + wt('vf_s6', 'MÊME', 1.8) - 0.1), rot=0.03)
                text(ctx, 'selon Philips', SAFE_CX - 60, 775, 36, font='Patrick Hand', fill=(1, 1, 1), sw=5)
        sarah(ctx, t, sh, eyes='half' if t < s6 else 'happy', brows=0.9 if t < s6 else 0.4, smile=0.5 if t < s6 else 1.0,
              arms=('chin', 'hip') if t < s6 else ('cheer', 'hip'))
        hamza(ctx, t, sh, eyes=('wide' if t < h4 + 0.6 else 'half') if t < s6 else 'happy', brows=1.0 if t < s6 else 0.2,
              smile=0.2 if t < s6 else 1.0, score=1 if t >= s6 else 0,
              arms=('chin', 'hip') if t < s6 else ('cheer', 'cheer'), press=0.5 if on and t < s6 else 0.0,
              jump=abs(math.sin((t - s6) * 9)) * 16 if t >= s6 else 0)
        if h4 <= t < s6: sweat(ctx, 840, 1030, t, 1.0)
        flash(ctx, u if t < s6 else t - s6)
    elif t < s8:                                   # prix sur la fiche
        u = t - s7
        footage(ctx, 'r_kit2', 0.3 + u * 0.8, 1.0, 1.06, 2.0, 540, 900)
        badge(ctx, 'PHILIPS ONEBLADE 360', SAFE_CX, 430, 66, LIME, fg=INK, scale=pop(t, s7), rot=-0.03)
        badge(ctx, 'LE PRIX AVEC LES COUPONS', SAFE_CX, 560, 62, (1, 1, 1), fg=INK, scale=pop(t, s7 + 0.05), rot=-0.03)
        badge(ctx, 'EST SUR LA FICHE', SAFE_CX, 680, 92, GOLD, fg=INK, scale=pop(t, s7 + wt('vf_s7', 'EST', 1.0)), rot=0.03)
        coupon_note(ctx, y=800)
        hamza(ctx, t, sh, eyes='happy', smile=0.8, score=1, arms=('hip', 'wave'))
        flash(ctx, u)
        cap_y = 990
    elif t < s9:                                   # appel à l'action
        u = t - s8
        footage(ctx, 'r_kit', 0.5 + u * 0.5, 1.05, 1.1, 2.5, 540, 1000)
        badge(ctx, 'PHILIPS ONEBLADE 360', SAFE_CX, 430, 66, LIME, fg=INK, scale=pop(t, s8 + 0.05), rot=-0.03)
        coupon_note(ctx, y=560)
        sarah(ctx, t, sh, x=790, fy=1075, sc=0.34, eyes='happy', smile=1.0, arms=('wave', 'point_down'))
        ctx.restore(); L.banner(ctx, t, BAN, bg=GOLD, fg=INK)
        L.cta(ctx, t, s8 + 0.2); TL.captions(ctx, t, 900); flash(ctx, u); return
    else:                                          # et toi, combien sur trois ?
        u = t - s9
        footage(ctx, 'r_kit2', 1.0 + u * 0.4, 1.0, 1.04, 4.0, 540, 900)
        ctx.set_source_rgba(0.05, 0.08, 0.2, 0.45); ctx.paint()
        badge(ctx, 'ET TOI, TON SCORE ?', SAFE_CX, 450, 80, GOLD, fg=INK, scale=pop(t, s9), rot=-0.03)
        kc = s9 + wt('vf_s9', 'COMBIEN', 0.6)
        for i, (lab, col) in enumerate((('0/3', REDL), ('1/3', hexc('#f08a24')), ('2/3', BLUE), ('3/3', GREEN))):
            score_card(ctx, 165 + i * 210, lab, col, pop(t, kc + 0.12 * i), t, i)
        comment_bubble(ctx, 780, 880, 0.55 * pop(t, s9 + wt('vf_s9', 'DIS-LE', 1.9)), t)
        if t > kc + 0.4: text(ctx, '(HAMZA)', 375, 820, 40, font='Patrick Hand', fill=(1, 1, 1), sw=5)
        ctx.restore(); L.banner(ctx, t, BAN, bg=GOLD, fg=INK)
        L.cta(ctx, t, s8 + 0.2); TL.captions(ctx, t, 975, size=84); flash(ctx, u); return
    ctx.restore()
    L.banner(ctx, t, BAN, bg=GOLD, fg=INK)
    TL.captions(ctx, t, cap_y)

def build_vf():
    TL = L.Timeline(ORDER, PAUSE, WORDS, start=0.03, gap=0.02, tail=0.65); T = TL.T
    s1, h1, s2, s3, h3, s4, s5, h4, s6, s7, s8, s9 = (T[c] for c, _ in ORDER)
    sfx = [('whoosh', 0.0, 0.3), ('drumroll', 0.4, 0.25),
           ('buzz', h1 - 0.02, 0.35), ('stamp', s2, 0.7), ('wah', s2 + 0.35, 0.4),
           ('pop', s2 + 1.2, 0.4), ('ding', s2 + wt('vf_s2', 'PRÉSERVE', 3.3), 0.45),
           ('swipe', s3 - 0.03, 0.5), ('buzz', h3 - 0.02, 0.35), ('ding', s4, 0.7), ('pschht', s4 + 0.3, 0.35),
           ('swipe', s5 - 0.03, 0.5), ('drumroll', s5 + 0.2, 0.3), ('buzz', h4 + 0.6, 0.25),
           ('ding', s6, 0.7), ('bells', s6 + 0.05, 0.4), ('coins', s6 + 0.3, 0.3), ('pop', s6 + 0.7, 0.4),
           ('swipe', s7 - 0.03, 0.5), ('pop', s7 + 0.05, 0.4), ('ding', s7 + wt('vf_s7', 'FICHE', 1.4), 0.5),
           ('whoosh', s8 - 0.03, 0.5), ('ding', s8 + 0.25, 0.7),
           ('swipe', s9 - 0.03, 0.5), ('pop', s9 + wt('vf_s9', 'COMBIEN', 0.6), 0.4), ('bells', s9 + wt('vf_s9', 'DIS-LE', 1.9), 0.35)]
    sh = Shot('vrai_ou_faux', TL.dur, draw_vf, TL.voices(), sfx, []); sh.tl = TL
    return [sh], None
