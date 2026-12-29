"""
Takes steady background noise (hiss, hum, a room, rumble) out of a recording: what each frequency sounds like in the
recording's quietest moments is taken off everywhere.
"""
import numpy as np
import numpy.random, scipy.signal as sg


def clean(x, lo=90, q=0.15, k=3.6, floor=0.02, SR=44100):
    """`lo`: nothing below this (Hz). `q`: how much of the recording counts as quiet. `k`: how firmly the noise is taken off."""
    x = sg.sosfiltfilt(sg.butter(4, lo, 'high', fs=SR, output='sos'), x)
    N, over, box = 2048, 1536, np.ones((3, 5)) / 15
    X = sg.stft(x, SR, nperseg=N, noverlap=over)[2]; M = np.abs(X)
    e = np.sqrt((M ** 2).sum(0)); live = e > e.max() * 10 ** (-70 / 20)            # digital silence says nothing about the noise
    n = np.quantile(M[:, live], q, axis=1); n = np.maximum(n, sg.medfilt(n, 9))[:, None]
    smooth = lambda a: sg.convolve2d(a, box, mode='same', boundary='symm')         # over neighbors, or it leaves chirps behind
    G = np.clip(1 - (k * n) ** 2 / np.maximum(smooth(M ** 2), 1e-20), 0, 1) ** 0.8
    y = sg.istft(X * np.maximum(smooth(G), floor), SR, nperseg=N, noverlap=over)[1][:len(x)]
    return np.pad(y, (0, len(x) - len(y))).astype(np.float32)
