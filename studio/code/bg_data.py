# -*- coding: utf-8 -*-
"""Découpe des voix « Le test du bisou sous le gui » : Inès (Leda) et Hamza (Fenrir), Philips OneBlade 360.
   Transcription faster-whisper juste du premier coup (« en dessous », « panier orange », « fiche »)."""
import sklib, subprocess
RAW = {
 'bg_ines': "Tu@0.00 veux@0.22 un@0.40 bisou@0.62 sous@0.98 le@1.18 gui,@1.38 avec@1.86 cette@2.04 barbe_?@2.24 "
            "Ça@3.34 pique@3.64 comme@3.88 un@4.12 hérisson_!@4.36 Refusé.@5.32 "
            "Le@7.38 Philips@7.64 OneBlade@8.14 360@8.78 taille,@9.72 fait@10.54 les@10.60 contours@10.80 et@11.12 rase.@11.38 "
            "Il@12.06 est@12.16 conçu@12.36 pour@12.56 couper@12.72 les@12.98 poils,@13.26 et@13.62 non@13.80 la@13.90 peau.@14.06 "
            "Bon…@15.14 d'accord.@16.42 Ça@16.76 passe.@16.90 "
            "Le@18.22 prix,@18.42 avec@18.88 les@18.98 coupons,@19.14 est@19.48 sur@19.58 la@19.74 fiche.@19.88 "
            "Le@20.64 lien@20.80 est@21.00 juste@21.20 en@21.38 dessous,@21.54 sur@21.74 le@21.84 panier@21.98 orange.@22.18 "
            "Et@23.16 toi,@23.36 une@23.72 barbe@23.90 sous@24.18 le@24.34 gui_:@24.50 ça@24.74 passe@24.90 ou@25.02 ça@25.10 pique_?@25.30 "
            "Dis-le@25.84 en@26.02 commentaire.@26.18",
 'bg_hamza': "Bah@0.00 oui_!@0.28 C'est@0.66 Noël_!@0.82 Attends,@2.22 attends_!@2.46 J'ai@3.28 une@3.48 solution_!@3.62 "
             "Alors_?@5.44 Ça@6.32 passe_?@6.50",
}
CUTS = {
 'bg_i1': ('bg_ines', [(0.0, 2.75)], []),
 'bg_h1': ('bg_hamza', [(0.0, 1.30)], []),
 'bg_i2': ('bg_ines', [(3.25, 6.35)], []),
 'bg_h2': ('bg_hamza', [(1.95, 2.56), (3.15, 4.06)], [0.12]),
 'bg_i3': ('bg_ines', [(7.30, 11.62)], []),
 'bg_i4': ('bg_ines', [(11.95, 14.32)], []),
 'bg_h3': ('bg_hamza', [(5.22, 5.66), (6.26, 6.78)], [0.18]),
 'bg_i5': ('bg_ines', [(15.06, 15.46), (16.30, 17.22)], [0.3]),
 'bg_i6': ('bg_ines', [(18.10, 20.14)], []),
 'bg_i7': ('bg_ines', [(20.55, 22.46)], []),
 'bg_i8': ('bg_ines', [(23.10, 26.58)], []),
}
PITCH = {'bg_ines': 1.02, 'bg_hamza': 1.0}; SPEED = 1.15
def parse(s):
    return [(w.replace('_', ' ').upper(), float(t)) for w, t in (tok.rsplit('@', 1) for tok in s.split())]
def words_for(c):
    src, segs, gaps = CUTS[c]
    return [(w, t / SPEED) for w, t in sklib.map_words(parse(RAW[src]), segs, gaps)]
if __name__ == '__main__':
    for c, (src, segs, gaps) in CUTS.items():
        sklib.cut_clip(src, segs, gaps, c + '_raw'); r = PITCH[src]
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'clips/{c}_raw.wav', '-af',
                        f'asetrate=24000*{r},aresample=24000,atempo={SPEED / r:.4f},highpass=f=110',
                        '-ar', '24000', '-ac', '1', f'clips/{c}.wav'], check=True)
    import scenes
    tot = 0
    for c in CUTS:
        L = scenes.clip_len(c); tot += L; print(c, round(L, 2), [w for w, _ in words_for(c)])
    print('total voix', round(tot, 2))
