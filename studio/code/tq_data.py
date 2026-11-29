# -*- coding: utf-8 -*-
"""Découpe des voix « Elle : tu penses à quoi ? Moi : à rien. » : mini Sarah (Aoede), mini David (Puck),
   pensée rêveuse de David (Puck, voix intérieure), dentifrice Miswak."""
import sklib, subprocess
RAW = {
 'tq_sarah': "Tu@0.00 penses@0.16 à@0.46 quoi,@0.58 là_?@0.84 Attends...@2.76 tu@3.56 penses@3.66 à@3.94 un@4.04 dentifrice_?!@4.28 "
             "Et@9.24 toi,@9.64 quand@9.98 tu@10.12 réponds@10.28 «_à@10.70 rien_»,@11.02 tu@11.76 penses@11.82 à@12.06 quoi_?@12.14 "
             "Dis-le@12.90 en@13.10 commentaire.@13.24",
 'tq_david': "À@0.02 rien.@0.20 Euh...@0.95 non.@2.00 Enfin...@2.90 oui.@3.20 Il@4.92 coûte@5.00 moins@5.22 de@5.38 cinq@5.60 euros.@5.76 "
             "Le@7.38 lien@7.44 est@7.60 juste@7.92 en@8.12 dessous,@8.22 sur@8.68 le@8.70 panier@8.80 orange.@8.94",
 'tq_reve': "Un@0.00 dentifrice@0.38 aux@1.14 plantes...@1.48 avec@2.62 de@2.88 l'extrait@3.06 pur@3.58 d'Al-Arak...@3.94 "
            "Sur@6.20 la@6.38 boîte,@6.58 c'est@7.00 écrit_:@7.38 des@8.50 dents@8.76 fortes,@9.22 des@10.40 gencives@10.56 saines,@11.26 "
            "et@12.42 une@12.56 haleine@12.74 fraîche.@13.16",
}
CUTS = {
 'ts_1': ('tq_sarah', [(0.0, 0.96)], []),
 'td_1': ('tq_david', [(0.0, 0.50)], []),
 'tr_1': ('tq_reve', [(0.0, 4.82)], []),
 'tr_2': ('tq_reve', [(6.10, 7.82), (8.45, 13.62)], [0.25]),
 'ts_2': ('tq_sarah', [(2.70, 3.22), (3.48, 5.06)], [0.18]),
 'td_2': ('tq_david', [(0.88, 2.34), (2.84, 3.48)], [0.22]),
 'ts_3': ('tq_sarah', [(9.18, 13.82)], []),
 'td_3': ('tq_david', [(4.86, 5.96), (7.26, 9.26)], [0.30]),
}
PITCH = {'tq_sarah': 1.04, 'tq_david': 1.03, 'tq_reve': 1.0}; SPEED = {'tq_sarah': 1.2, 'tq_david': 1.2, 'tq_reve': 1.16}
SPEED_C = {'td_1': 1.0, 'ts_1': 1.1}  # « À rien » très court : pas accéléré pour rester compréhensible
def sp(c): return SPEED_C.get(c, SPEED[CUTS[c][0]])
def parse(s):
    return [(w.replace('_', ' ').upper(), float(t)) for w, t in (tok.rsplit('@', 1) for tok in s.split(' '))]
def words_for(c):
    src, segs, gaps = CUTS[c]
    return [(w, t / sp(c)) for w, t in sklib.map_words(parse(RAW[src]), segs, gaps)]
if __name__ == '__main__':
    for c, (src, segs, gaps) in CUTS.items():
        sklib.cut_clip(src, segs, gaps, c + '_raw'); r = PITCH[src]
        af = f'asetrate=24000*{r},aresample=24000,atempo={sp(c) / r:.4f},highpass=f=110'
        if src == 'tq_reve': af += ',aecho=0.8:0.5:60:0.18'   # léger écho « rêve »
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'clips/{c}_raw.wav', '-af', af,
                        '-ar', '24000', '-ac', '1', f'clips/{c}.wav'], check=True)
    import scenes
    tot = 0
    for c in CUTS:
        L = scenes.clip_len(c); tot += L; print(c, round(L, 2), [w for w, _ in words_for(c)])
    print('total voix', round(tot, 2))
