# -*- coding: utf-8 -*-
"""Découpe des voix « Ta phrase de chaque Noël » (parfum Lattafa, 01/12/2026) : mini Sarah (Aoede) et mini David (Puck).
   Transcription de contrôle faster-whisper OK (« en dessous », « panier orange »). « de la Taffa » = Lattafa (son correct)."""
import sklib, subprocess
RAW = {
 'pn_sarah': "Allez,@0.00 David,@0.64 dis@1.30 ta@1.40 phrase@1.64 de@1.84 chaque@2.22 Noël.@2.42 "
             "Tu@6.38 dis@6.84 ça@7.04 chaque@7.28 année_!@7.52 "
             "Et@8.70 chaque@9.02 année,@9.24 le@9.70 24@9.82 décembre,@10.10 tu@10.64 cours@10.72 partout.@10.88 "
             "Attends...@12.28 t'as@13.34 vraiment@13.58 déjà@13.84 le@14.04 cadeau_?!@14.16 "
             "Bon...@15.50 pour@16.28 une@16.38 fois,@16.56 bravo.@17.10 "
             "Et@18.46 toi,@18.66 ta@19.12 phrase@19.20 de@19.38 chaque@19.60 Noël,@19.70 c'est@19.98 quoi_?@20.10 "
             "Dis-le@20.80 en@21.04 commentaire.@21.22",
 'pn_david': "Cette@0.00 année,@0.38 j'achète@1.20 les@1.64 cadeaux@1.92 en@2.54 avance_!@2.82 "
             "Pas@5.68 cette@5.84 fois_!@6.06 Regarde_:@6.52 c'est@7.24 déjà@7.46 fait_!@7.66 "
             "Le@8.58 Confidential@8.98 Private@9.78 Gold,@10.36 de@10.70 Lattafa.@10.94 tout@12.04 doré,@12.26 et@12.82 il@13.16 "
             "coûte@13.32 moins@13.64 de@13.88 25@14.18 euros.@14.52 "
             "Le@15.74 lien@15.84 est@15.96 juste@16.12 en@16.26 dessous,@16.38 sur@16.82 le@16.84 panier@16.96 orange.@17.14",
}
CUTS = {
 'ps_1': ('pn_sarah', [(0.0, 3.16)], []),
 'pd_1': ('pn_david', [(0.0, 3.30)], []),
 'ps_2': ('pn_sarah', [(6.30, 8.10)], []),
 'ps_3': ('pn_sarah', [(8.62, 11.40)], []),
 'pd_2': ('pn_david', [(5.58, 8.20)], []),
 'ps_4': ('pn_sarah', [(12.20, 12.80), (13.30, 14.70)], [0.12]),
 'pd_3': ('pn_david', [(8.52, 11.90), (11.98, 15.00)], [0.06]),
 'ps_5': ('pn_sarah', [(15.45, 15.95), (16.22, 17.55)], [0.15]),
 'ps_6': ('pn_sarah', [(18.40, 21.70)], []),
 'pd_4': ('pn_david', [(15.66, 17.50)], []),
}
PITCH = {'pn_sarah': 1.03, 'pn_david': 1.02}; SPEED = {'pn_sarah': 1.27, 'pn_david': 1.26}
SPEED_C = {'pd_3': 1.19, 'pd_4': 1.14}   # nom du parfum, prix et appel à l'action bien compréhensibles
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
