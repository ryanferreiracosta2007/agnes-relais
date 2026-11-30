# -*- coding: utf-8 -*-
"""Découpe des voix « Vrai ou faux ? » : Sarah (Aoede, animatrice de quiz) et Hamza (Fenrir, candidat), Philips OneBlade 360.
   Transcription faster-whisper juste du premier coup (« en dessous », « panier orange », « fiche », « contre-sens »)."""
import sklib, subprocess
RAW = {
 'vf_sarah': "Vrai@0.00 ou@0.50 faux_?@0.84 Cette@1.52 tondeuse@1.74 rase@2.24 d'aussi@2.50 près@2.84 qu'une@2.94 lame@3.14 classique_?@3.28 "
             "Faux_!@4.78 Le@5.92 Philips@6.22 OneBlade@6.66 360@7.30 ne@7.92 rase@8.28 pas@8.52 d'aussi@8.68 près@9.04 et@9.18 ça@9.54 préserve@9.82 la@10.14 peau.@10.30 "
             "Question@11.30 2.@11.44 Il@12.18 passe@12.36 sous@12.60 l'eau_?@12.72 Vrai.@13.64 Il@14.20 est@14.42 étanche.@14.58 "
             "Dernière@16.00 question.@16.30 Il@17.14 glisse@17.42 même@17.76 à@18.00 contre-sens_?@18.18 "
             "Vrai.@19.42 Sa@20.16 lame@20.36 glisse@20.52 en@20.86 douceur,@21.12 même@21.74 à@21.84 contre-sens.@22.04 "
             "Il@23.12 taille,@23.36 fait@24.00 les@24.14 contours@24.32 et@24.68 rase.@25.02 "
             "Le@25.92 prix,@26.16 avec@26.42 les@26.72 coupons,@26.90 est@27.14 sur@27.32 la@27.52 fiche.@27.70 "
             "Le@28.40 lien@28.62 est@28.84 juste@29.16 en@29.42 dessous,@29.60 sur@30.00 le@30.28 panier@30.52 orange.@30.76 "
             "Et@31.76 toi,@31.86 tu@32.32 as@32.32 eu@32.44 combien@32.58 de@32.80 bonnes@32.96 réponses@33.26 sur@33.42 trois_?@33.62 "
             "Dis-le@34.26 en@34.46 commentaire.@34.68",
 'vf_hamza': "Vrai_!@0.00 Évidemment_!@0.90 Ah…@3.20 bon.@4.00 Faux_!@5.74 Jamais@6.42 de@6.86 la@6.98 vie.@7.10 Euh…@9.72 vrai_?@10.48",
}
CUTS = {
 'vf_s1': ('vf_sarah', [(0.0, 4.62)], []),
 'vf_h1': ('vf_hamza', [(0.0, 0.62)], []),
 'vf_s2': ('vf_sarah', [(4.74, 5.42), (5.86, 10.98)], [0.12]),
 'vf_s3': ('vf_sarah', [(12.12, 13.58)], []),
 'vf_h3': ('vf_hamza', [(5.70, 6.38)], []),
 'vf_s4': ('vf_sarah', [(13.62, 15.34)], []),
 'vf_s5': ('vf_sarah', [(17.08, 18.95)], []),
 'vf_h4': ('vf_hamza', [(9.68, 10.95)], []),
 'vf_s6': ('vf_sarah', [(19.38, 22.62)], []),
 'vf_s7': ('vf_sarah', [(25.86, 28.05)], []),
 'vf_s8': ('vf_sarah', [(28.36, 31.15)], []),
 'vf_s9': ('vf_sarah', [(31.70, 35.15)], []),
}
PITCH = {'vf_sarah': 1.0, 'vf_hamza': 1.0}; SPEED = 1.25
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
