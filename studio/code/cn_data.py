# -*- coding: utf-8 -*-
"""Découpe des voix « Chargement : soirée de Noël » (parfum Lattafa) : Léa (Zephyr, voix de chargement) et Hamza (Fenrir).
   Transcription de contrôle faster-whisper OK (« en dessous », « panier orange »). « de l'ATFA » = Lattafa (son correct)."""
import sklib, subprocess
RAW = {
 'cn_lea': "Tu@0.00 te@0.22 prépares@0.42 pour@0.62 la@0.82 soirée@0.96 de@1.16 Noël_?@1.28 Chargement…@2.10 0_%.@3.32 25_%@4.94 :_la@5.88 douche.@6.12 50_%@7.24 :_le@8.22 pull@8.50 de@8.64 Noël.@8.86 99_%…@10.14 Bloqué_?!@11.95 100_%.@13.22 Prêt@14.18 pour@14.38 la@14.54 soirée_!@14.72 Et@15.80 toi,@15.98 ton@16.54 dernier@16.62 geste@16.96 avant@17.26 de@17.38 sortir,@17.52 c'est@18.08 quoi_?@18.20 Dis-le@18.94 en@19.18 commentaire.@19.36 Le@20.54 lien@20.72 est@20.94 juste@21.22 en@21.44 dessous,@21.62 sur@21.98 le@22.14 panier@22.30 orange.@22.50",
 'cn_hamza': "Attends,@0.05 attends_!@0.75 Il@1.18 manque@1.26 le@1.40 parfum_!@1.60 Le@2.80 Confidential@3.32 Private@4.06 Gold,@4.42 de@4.70 Lattafa.@4.96 Et@7.10 il@7.20 coûte@7.32 moins@7.54 de@7.66 vingt-cinq@7.80 euros_!@8.08",
}
CUTS = {
 'cn_s1': ('cn_lea', [(0.0, 1.62)], []),
 'cn_s2': ('cn_lea', [(1.98, 2.80), (3.24, 4.16)], [0.12]),
 'cn_s3': ('cn_lea', [(4.86, 6.52)], []),
 'cn_s4': ('cn_lea', [(7.14, 9.20)], []),
 'cn_s5': ('cn_lea', [(10.04, 11.32), (11.88, 12.52)], [0.28]),
 'cn_h1': ('cn_hamza', [(0.0, 2.02)], []),
 'cn_s6': ('cn_lea', [(13.12, 15.02)], []),
 'cn_h2': ('cn_hamza', [(2.66, 5.46)], []),
 'cn_s7': ('cn_lea', [(15.70, 19.76)], []),
 'cn_h3': ('cn_hamza', [(6.98, 8.48)], []),
 'cn_s8': ('cn_lea', [(20.44, 22.88)], []),
}
PITCH = {'cn_lea': 1.03, 'cn_hamza': 1.0}; SPEED = 1.1
def parse(s):
    return [(w.replace('_', ' ').upper(), float(t)) for w, t in (tok.rsplit('@', 1) for tok in s.split(' '))]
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
