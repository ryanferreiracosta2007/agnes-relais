# -*- coding: utf-8 -*-
"""Découpe des voix « L'échange de cadeaux à 5 € » : mini Inès (Leda), mini Hamza (Fenrir), dentifrice Miswak."""
import sklib, subprocess
RAW = {
 'ec_ines': "Tu@0.00 connais@0.34 l'échange@0.56 de@0.88 cadeaux@1.08 à@1.28 cinq@1.44 euros_?@1.58 "
            "Chacun@3.14 apporte@3.46 le@3.80 même@4.02 petit@4.18 cadeau@4.44 pour@4.66 tout@4.86 le@4.98 monde.@5.16 "
            "Hamza,@6.74 tu@7.26 as@7.32 apporté@7.42 quoi_?@7.70 Un@8.82 dentifrice_?!@9.06 "
            "Bon...@12.26 en@12.80 vrai,@13.06 on@13.44 s'en@13.54 sert@13.70 tous@13.80 les@13.96 jours.@14.08 "
            "Et@15.28 toi,@15.44 tu@15.90 apporterais@15.98 quoi_?@16.32 Dis-le@16.88 en@17.10 commentaire.@17.24",
 'ec_hamza': "Un@0.00 dentifrice@0.44 pour@1.08 chacun_!@1.48 Le@2.94 Miswak@3.10 de@3.70 Dabur_:@4.00 aux@5.34 plantes,@5.52 "
             "avec@6.38 de@6.50 l'extrait@6.64 pur@7.06 d'Al-Arak.@7.42 Sur@9.06 la@9.22 boîte,@9.32 c'est@9.60 écrit_:@9.90 "
             "dents@10.24 fortes,@10.60 gencives@11.62 saines,@11.90 haleine@12.82 fraîche.@13.04 Et@14.30 il@14.32 coûte@14.48 "
             "moins@14.74 de@14.94 cinq@15.24 euros.@15.44 Le@16.58 lien@16.66 est@16.80 juste@16.92 en@17.14 dessous,@17.32 "
             "sur@17.80 le@17.96 panier@18.12 orange.@18.30",
}
CUTS = {
 'ei_1': ('ec_ines', [(0.0, 2.02)], []),
 'ei_2': ('ec_ines', [(3.06, 6.02)], []),
 'ei_3': ('ec_ines', [(6.66, 7.98)], []),
 'eh_1': ('ec_hamza', [(0.0, 2.02)], []),
 'ei_4': ('ec_ines', [(8.76, 10.05)], []),
 'eh_2': ('ec_hamza', [(2.88, 4.86), (5.28, 8.52)], [0.12]),
 'eh_3': ('ec_hamza', [(8.98, 11.0), (11.56, 12.2), (12.76, 14.02)], [0.15, 0.15]),
 'ei_5': ('ec_ines', [(12.18, 14.42)], []),
 'ei_6': ('ec_ines', [(15.20, 17.82)], []),
 'eh_4': ('ec_hamza', [(14.24, 15.90)], []),
 'eh_5': ('ec_hamza', [(16.50, 18.72)], []),
}
PITCH = {'ec_ines': 1.03, 'ec_hamza': 1.02}; SPEED = {'ec_ines': 1.2, 'ec_hamza': 1.22}
SPEED_C = {'ei_4': 1.1, 'eh_5': 1.12}   # le cri et l'appel à l'action restent bien compréhensibles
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
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'clips/{c}_raw.wav', '-af', af,
                        '-ar', '24000', '-ac', '1', f'clips/{c}.wav'], check=True)
    import scenes
    tot = 0
    for c in CUTS:
        L = scenes.clip_len(c); tot += L; print(c, round(L, 2), [w for w, _ in words_for(c)])
    print('total voix', round(tot, 2))
