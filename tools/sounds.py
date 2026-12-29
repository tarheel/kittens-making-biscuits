"""Makes the clips in snd/ and SOUNDS.md from CC0 recordings on freesound.org.
  pip install numpy scipy, and have ffmpeg.  python3 tools/sounds.py CACHE
CACHE holds <id>.mp3 for each recording and meta.json ({id: {"u": who, "t": title}}); Kitten Fort's tools/sounds/get.py fetches both.
Each recipe is a list of (recording, from second, to second, speed, seconds into the clip, loudness). A minus sign on the
recording means: leave its background noise in. All clips come out about equally loud; the game sets how loud each plays.
"""
import sys, os, json, subprocess, functools, numpy as np, scipy.signal as sg
SR = 44100; HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = sys.argv[1]
# A letter after the name: the game plays one of that name's clips at random.
THINGS = {
 'rug-a': [(154397, 0, 0.78, 1, 0, 1)],
 'rug-d': [(768130, 1.08, 1.6, 1, 0, 1)],
 'bowl-g': [(-170237, 0, 1.8, 1, 0, 1)],
 'bowl-i': [(-150454, 0, 2.4, 1, 0, 1)],
 'bowl-j': [(-38542, 0.21, 0.9, 1, 0, 1)],
 'yarn-a': [(476731, 5.7, 7.5, 1.1, 0, 1)],
 'yarn-b': [(850104, 0.12, 0.95, 1, 0, 1)],
 'yarn-c': [(415107, 0.06, 0.84, 1.15, 0, 1)],
 'post': [(461845, 4.7, 6.3, 1, 0, 1)],
 'pillow': [(640869, 0, 0.4, 1, 0, 1)],
 'fort-a': [(66776, 0.02, 1.2, 1, 0, 1)],
 'fort-b': [(637534, 1.15, 2.4, 1, 0, 1)],
 'fort-c': [(428336, 0.05, 0.58, 1, 0, 1)],
 'fort-d': [(320144, 0.1, 1, 1, 0, 1)],
 'lights-a': [(439234, 0, 3, 1, 0, 1)],
 'lights-d': [(879797, 0, 1.8, 1, 0, 1)],
 'flag': [(870601, 4, 5.8, 1, 0, 1)],
 'oven-a': [(-265012, 0, 2, 1, 0, 1)],
 'oven-b': [(-11587, 1.55, 2.9, 1, 0, 1)],
 'oven-c': [(-376807, 0, 1.1, 1, 0, 1)],
 'fridge-a': [(432648, 0.9, 1.5, 1, 0, 1), (432648, 4.3, 5.2, 1, 0.9, 1)],
 'fridge-b': [(643537, 0.15, 1.75, 1, 0, 1)],
 'jars-a': [(-135039, 0, 0.7, 1, 0, 1)],
 'jars-b': [(344607, 0.95, 1.4, 1, 0, 1)],
 'jars-d': [(767043, 1.25, 1.8, 1, 0, 1)],
 'kettle-b': [(-265017, 13, 16, 1, 0, 1)],
 'kettle-c': [(-181718, 9.3, 12.3, 1, 0, 1)],
 'kettle-d': [(-659281, 8.5, 11.5, 1, 0, 1)],
 'mat-h': [(389170, 0.12, 0.5, 1, 0, 1)],
 'mat-i': [(163164, 0, 1.35, 1, 0, 1)],
 'cookies-a': [(-435000, 0, 0.5, 1, 0, 0.8), (334210, 0.62, 1.75, 1, 0.5, 1)],
 'cookies-c': [(362024, 0.15, 1.1, 1, 0, 1)],
 'cookies-d': [(886008, 0.2, 0.62, 1, 0, 1)],
 'pots-a': [(-329962, 0, 0.9, 1, 0, 1), (-329962, 0, 0.9, 1.25, 0.22, 0.8), (-329962, 0, 1.2, 0.85, 0.46, 0.9)],
 'pots-b': [(-209002, 1.3, 3, 1, 0, 1)],
 'pots-c': [(-135830, 0.42, 2, 1, 0, 1)],
 'pots-d': [(-202016, 0.25, 0.85, 1, 0, 1)],
 'cake-b': [(531245, 0.1, 0.6, 1, 0, 1)],
 'cake-c': [(816237, 0, 0.4, 1, 0, 1)],
 'cake-d': [(353067, 0, 0.24, 1, 0, 1)],
 'bed-a': [(-540790, 0, 1, 1, 0, 1)],
 'bed-b': [(-537060, 0, 1.95, 1, 0, 1)],
 'cloud': [(816261, 0.05, 0.42, 1, 0, 1)],
 'lamp-a': [(-253659, 0, 0.28, 1, 0, 1)],
 'lamp-b': [(426378, 0.08, 0.3, 1, 0, 1)],
 'lamp-c': [(119924, 0.45, 0.95, 1, 0, 1)],
 'lamp-d': [(440499, 0.1, 0.3, 1, 0, 1)],
 'teddy-a': [(-468443, 0, 0.45, 1, 0, 1)],
 'teddy-c': [(-483922, 0.04, 0.7, 1, 0, 1)],
 'stars-c': [(-787357, 3.3, 5.6, 1, 0, 1)],
 'stars-d': [(-620672, 0.1, 2.6, 1, 0, 1)],
 'trunk-a': [(377552, 0, 0.92, 0.8, 0, 1)],
 'trunk-b': [(573654, 0.15, 1.6, 1, 0, 1)],
 'fish-a': [(-882270, 0.8, 2.6, 1, 0, 1)],
 'fish-b': [(395914, 0.2, 2, 1, 0, 1)],
 'canopy-a': [(347237, 0.3, 1.5, 1, 0, 1)],
 'canopy-b': [(344363, 0.5, 2.2, 1, 0, 1)],
 'bees-a': [(466795, 1, 3.4, 1, 0, 1)],
 'bees-b': [(134813, 0.1, 2.2, 1, 0, 1)],
 'fence': [(788015, 0.2, 1.75, 1, 0, 1)],
 'pond-a': [(398032, 0.05, 1.2, 1, 0, 1)],
 'pond-b': [(321490, 0.1, 1.3, 1, 0, 1)],
 'pond-d': [(178735, 0.5, 1.7, 1, 0, 1)],
 'tree-c': [(540278, 0, 0.95, 1, 0, 1)],
 'tree-d': [(464693, 0.1, 1.6, 1, 0, 1)],
 'wings': [(467294, 0.4, 2.2, 1, 0, 1)],
 'barrow-a': [(389687, 0.5, 2.7, 1, 0, 1)],
 'barrow-b': [(787859, 4, 6, 1, 0, 1)],
 'barrow-d': [(559470, 1.2, 3.2, 1, 0, 1)],
 'robin-a': [(683399, 0, 2.15, 1, 0, 1)],
 'robin-b': [(-522188, 0, 2.2, 1, 0, 1)],
 'robin-d': [(511094, 0.4, 1.9, 1, 0, 1)],
 'rainbow-a': [(-610703, 0, 2.6, 1, 0, 1)],
 'rainbow-b': [(-580694, 1.35, 2.7, 1, 0, 1)],
 'rainbow-c': [(-578782, 0, 2.5, 1, 0, 1)],
 'rainbow-d': [(-246253, 0.2, 4.5, 1, 0, 1)],
 'castle': [(364932, 0.82, 1.5, 1, 0, 1)],
 'tiles-a': [(-188045, 0, 2.2, 1, 0, 1)],
 'tiles-b': [(-148846, 1.05, 3, 1, 0, 1)],
 'tiles-c': [(-188040, 0, 1.15, 1, 0, 1)],
 'tiles-d': [(-185833, 0, 0.8, 1, 0, 1)],
 'balloons-a': [(235535, 0.22, 0.95, 1, 0, 1)],
 'balloons-b': [(321620, 0.6, 1.9, 1, 0, 1)],
 'balloons-c': [(362198, 0.4, 1.55, 1, 0, 1)],
 'train': [(196632, 0, 1.3, 1, 0, 1)],
 'horn-a': [(140095, 0, 1.25, 1, 0, 1)],
 'horn-b': [(-170583, 0, 1, 1, 0, 1)],
 'horn-d': [(-626950, 0.05, 1.6, 1, 0, 1)],
 'rocker-a': [(547466, 0.15, 1.85, 1, 0, 1)],
 'rocker-d': [(377552, 0, 0.92, 1, 0, 1)],
 'drum': [(-332390, 0, 0.5, 1, 0, 0.8), (-332390, 0, 0.5, 1, 0.16, 0.6), (-332390, 0, 0.5, 1, 0.32, 0.8), (-332390, 0, 0.5, 1, 0.56, 1)],
 'dragon': [(571288, 0.02, 1.15, 1.6, 0, 1)],
 'owl-a': [(465697, 0.15, 1.4, 1, 0, 0.8), (465697, 2.05, 4.3, 1, 1.35, 1)],
 'owl-b': [(398734, 1.05, 3.45, 1, 0, 1)],
 'owl-c': [(558396, 0.7, 2.75, 1, 0, 1)],
 'owl-d': [(-655380, 0.15, 1.6, 1, 0, 1)],
 'telescope-a': [(-637869, 0.8, 1.5, 1, 0, 1), (-637869, 2.65, 3.05, 1, 0.75, 0.8)],
 'telescope-d': [(-637869, 0, 1.6, 1, 0, 1)],
 'galaxy-a': [(-715784, 0, 0.87, 1, 0, 1)],
 'galaxy-b': [(-876167, 0, 1.2, 1, 0, 1)],
 'galaxy-c': [(-880769, 0.6, 3.4, 1, 0, 1)],
 'rocket-a': [(-521377, 0, 1.41, 1, 0, 1)],
 'rocket-c': [(-587173, 0.3, 2.2, 1, 0, 1)],
 'rocket-d': [(186956, 0.2, 1.2, 1, 0, 1)],
 'chest-a': [(363089, 4.15, 5.75, 1, 0, 1)],
 'chest-b': [(-161315, 0.45, 2.3, 1, 0, 1)],
 'chest-d': [(-817813, 0, 1.3, 1, 0, 1)],
 'lanterns-a': [(411530, 1.9, 3.5, 1, 0, 1)],
 'lanterns-c': [(370362, 0, 1.25, 1, 0, 1)],
 'lanterns-d': [(524306, 0.05, 1.4, 1, 0, 1)],
 'musicbox-a': [(-338986, 1.95, 7.95, 1, 0, 1)],
 'musicbox-b': [(-369148, 0.15, 6.5, 1, 0, 1)],
 'musicbox-c': [(-95614, 2.2, 8.4, 1, 0, 1)],
 'crowns-a': [(-878609, 0, 2, 1, 0, 1)],
 'crowns-c': [(-456966, 0, 3.2, 1, 0, 1)],
 'crowns-d': [(-350428, 4.4, 6.9, 1, 0, 1)],
}
GAME = {
 'tap': [(-570459, 0, 0.13, 1, 0, 1)],
 'word-a': [(-188040, 0, 1.15, 1, 0, 1)],
 'word-b': [(-878601, 0, 1.5, 1, 0, 1)],
 'bonus': [(-817813, 0, 1, 1, 0, 1)],
 'wrong': [(-664624, 0, 0.21, 1, 0, 1)],
 'hint': [(-878614, 0, 1.6, 1, 0, 1)],
}
# Copied from Kitten Fort (tarheel/kitten-fort): name there, recordings, name here
FORT = [
 ('pompom-a', [448084], 'pompom-a'),
 ('pompom-b', [260179], 'pompom-b'),
 ('pompom-c', [618900], 'pompom-c'),
 ('tophat-a', [732520], 'tophat-a'),
 ('tophat-c', [51809], 'tophat-b'),
 ('tophat-d', [686775], 'tophat-c'),
 ('tophat-b', [51809], 'tophat-d'),
 ('tophat-e', [362953], 'tophat-e'),
 ('purr-a', [64004], 'purr-a'),
 ('purr-b', [656500], 'purr-b'),
 ('purr-c', [540149], 'purr-c'),
 ('purr-d', [855008], 'purr-d'),
 ('purr-e', [707237], 'purr-e'),
 ('loudpurr-a', [220949], 'purr-f'),
 ('win-a', [397353], 'win-a'),
 ('win-b', [850021], 'win-b'),
 ('win-d', [878610], 'win-c'),
 ('win-c', [521640], 'win-d'),
]

if __name__ == '__main__':
    from clean import clean
    @functools.lru_cache(200)
    def raw(i): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'quiet', '-i', f'{CACHE}/{i}.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
    def loud(y):
        z = sg.sosfilt(sg.butter(2, 200, 'high', fs=SR, output='sos'), y); w = min(len(z), int(.3 * SR)); c = np.cumsum(np.concatenate([[0], z ** 2]))
        return np.sqrt((c[w:] - c[:-w]).max() / w + 1e-12) * min(1, (len(z) / (.3 * SR)) ** .5)
    def cut(i, a, b, r):
        x = raw(abs(i)); x = clean(np.pad(x, (0, 4096)), k=2.2)[:len(x)] if i > 0 else x
        y = x[int(a * SR):int(b * SR)].copy(); n, o = min(len(y) // 4, int(.004 * SR)), min(len(y) // 3, int(.25 * SR))
        y[:n] *= np.linspace(0, 1, n); y[-o:] *= np.linspace(1, 0, o)
        return y if r == 1 else sg.resample_poly(y, 100, round(100 * r))
    for name, parts in {**THINGS, **GAME}.items():
        ys = [(cut(i, a, b, r), t, v) for i, a, b, r, t, v in parts]; out = np.zeros(max(int(t * SR) + len(y) for y, t, _ in ys))
        for y, t, v in ys: j = int(t * SR); out[j:j + len(y)] += y * v / max(loud(y), 1e-6)
        out *= .17 / loud(out); p = np.abs(out).max(); out = np.tanh(out / p * min(p, 2)) if p > .95 else out; out *= min(1, .95 / np.abs(out).max())
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '80k', f'{HERE}/../snd/{name}.mp3'], input=out.astype(np.float32).tobytes(), check=True)
        print(f'{name} {len(out) / SR:.1f}s peak {np.abs(out).max():.2f} loud {loud(out):.3f}', end=' | ')
    M = json.load(open(f'{CACHE}/meta.json')) if os.path.exists(f'{CACHE}/meta.json') else json.load(open(f'{CACHE}/../meta.json'))
    row = lambda n, ids: f'| `{n}` | ' + ', '.join(f"[{M[str(i)]['t'].split(' - ', 1)[-1] if ' - ' in M[str(i)]['t'] and M[str(i)]['t'].startswith('Freesound') else M[str(i)]['t']}](https://freesound.org/s/{i}/)" for i in ids) + ' |'
    L = [row(n, dict.fromkeys(abs(p[0]) for p in ps)) for n, ps in {**THINGS, **GAME}.items()] + [row(n, ids) for _, ids, n in FORT]
    open(f'{HERE}/../SOUNDS.md', 'w').write('# Sounds\n\nEvery clip in `snd/` is cut from a recording on freesound.org that its maker released under [CC0](https://creativecommons.org/publicdomain/zero/1.0/), so anyone may use it for anything. `tools/sounds.py` shows how each was cut.\n\n| Clip | Made from |\n|---|---|\n' + '\n'.join(L) + '\n')
