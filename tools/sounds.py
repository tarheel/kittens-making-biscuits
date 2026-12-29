"""Makes the clips in snd/ and SOUNDS.md from CC0 recordings on freesound.org.
  pip install numpy scipy, and have ffmpeg.  python3 tools/sounds.py CACHE
CACHE holds <id>.mp3 for each recording and meta.json ({id: {"u": who, "t": title}}); Kitten Fort's tools/sounds/get.py fetches both.
Each recipe is a list of (recording, from second, to second, speed, seconds into the clip, loudness). A minus sign on the
recording means: leave its background noise in. All clips come out about equally loud; the game sets how loud each plays.
"""
import sys, os, json, subprocess, functools, numpy as np, scipy.signal as sg
SR = 44100; HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = sys.argv[1]
THINGS = {
 'rug': [(154397, 0, .78, 1, 0, 1)], 'bowl': [(496279, 1.0, 2.9, 1, 0, 1)], 'yarn': [(476731, 5.7, 7.5, 1.1, 0, 1)], 'post': [(446927, .1, 1.2, 1, 0, 1)],
 'pillow': [(728541, 0, .55, 1, 0, 1)], 'fort': [(66776, .02, 1.2, 1, 0, 1)], 'lights': [(439234, 0, 3, 1, 0, 1)], 'flag': [(391945, .05, .75, 1, 0, 1), (391945, .05, .75, 1.15, .5, .8)],
 'oven': [(-265012, 0, 2, 1, 0, 1)], 'fridge': [(432648, .9, 1.5, 1, 0, 1), (432648, 4.3, 5.2, 1, .9, 1)], 'jars': [(-135039, 0, .7, 1, 0, 1)], 'kettle': [(-234309, 8.0, 11, 1, 0, 1)],
 'mat': [(384403, 1, 2.8, 1.15, 0, 1)], 'cookies': [(-435000, 0, .5, 1, 0, .8), (334210, .62, 1.75, 1, .5, 1)],
 'pots': [(-329962, 0, .9, 1, 0, 1), (-329962, 0, .9, 1.25, .22, .8), (-329962, 0, 1.2, .85, .46, .9)], 'cake': [(275015, .1, .72, 1, 0, 1), (-172139, 0, .5, 1.2, .62, .9)],
 'bed': [(-540790, 0, 1, 1, 0, 1)], 'cloud': [(-714257, 0, .5, .8, 0, 1)], 'lamp': [(-253659, 0, .28, 1, 0, 1)], 'teddy': [(-468443, 0, .45, 1, 0, 1)],
 'stars': [(-639429, .15, 3, 1, 0, 1)], 'trunk': [(377552, 0, .92, .8, 0, 1)], 'fish': [(-882270, .8, 2.6, 1, 0, 1)], 'canopy': [(347237, .3, 1.5, 1, 0, 1)],
 'bees': [(466795, 1.0, 3.4, 1, 0, 1)], 'fence': [(788015, .2, 1.75, 1, 0, 1)], 'pond': [(398032, .05, 1.2, 1, 0, 1)], 'tree': [(-368453, 5.8, 7, 1, 0, .8), (149418, .22, .6, 1, 1.0, 1)],
 'wings': [(561009, 0, 1.6, 1.3, 0, 1)], 'barrow': [(389687, .5, 2.7, 1, 0, 1)], 'robin': [(683399, 0, 2.15, 1, 0, 1)], 'rainbow': [(-610703, 0, 2.6, 1, 0, 1)],
 'castle': [(364932, .82, 1.5, 1, 0, 1)], 'tiles': [(-188045, 0, 2.2, 1, 0, 1)], 'balloons': [(235535, .22, .95, 1, 0, 1)], 'train': [(196632, 0, 1.3, 1, 0, 1)],
 'horn': [(140095, 0, 1.25, 1, 0, 1)], 'rocker': [(547466, .15, 1.85, 1, 0, 1)], 'drum': [(-332390, 0, .5, 1, t, v) for t, v in ((0, .8), (.16, .6), (.32, .8), (.56, 1))],
 'dragon': [(571288, .02, 1.15, 1.6, 0, 1)],
 'owl': [(465697, .15, 1.4, 1, 0, .8), (465697, 2.05, 4.3, 1, 1.35, 1)], 'telescope': [(-637869, .8, 1.5, 1, 0, 1), (-637869, 2.65, 3.05, 1, .75, .8)], 'galaxy': [(-715784, 0, .87, 1, 0, 1)],
 'rocket': [(-521377, 0, 1.41, 1, 0, 1)], 'chest': [(363089, 4.15, 5.75, 1, 0, 1)], 'lanterns': [(411530, 1.9, 3.5, 1, 0, 1)], 'musicbox': [(-338986, 1.95, 7.95, 1, 0, 1)], 'crowns': [(-878609, 0, 2, 1, 0, 1)],
}
GAME = {
 'tap': [(-570459, 0, .13, 1, 0, 1)], 'word': [(-188040, 0, 1.15, 1, 0, 1)], 'bonus': [(321490, .18, 1.1, 1, 0, 1)], 'wrong': [(-664624, 0, .21, 1, 0, 1)], 'hint': [(-878614, 0, 1.6, 1, 0, 1)],
}
# Copied from Kitten Fort (tarheel/kitten-fort): name there, recordings, name here
FORT = [('purr-a', [64004], 'purr-a'), ('purr-b', [656500], 'purr-b'), ('purr-c', [540149], 'purr-c'), ('purr-d', [855008], 'purr-d'),
 ('tophat-a', [732520], 'tophat-a'), ('tophat-c', [51809], 'tophat-b'), ('tophat-d', [686775], 'tophat-c'), ('pompom-a', [448084], 'pompom-a'), ('pompom-b', [260179], 'pompom-b'), ('pompom-c', [618900], 'pompom-c'),
 ('win-a', [397353], 'win-a'), ('win-b', [850021], 'win-b'), ('win-d', [878610], 'win-c')]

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
