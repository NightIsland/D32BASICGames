#!/usr/bin/env python3
"""Make Brock's recorded sounds: BROCK1.WAV a boulder lands, BROCK2.WAV a puffball bursts,
BROCK3.WAV Brock grunts. 8 bits, mono, 8,000 samples a second, each less than 8K.

    python3 digger/make/sounds.py
"""
import os, wave
import numpy as np

GAME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RATE = 8000
rng = np.random.default_rng(4)


def low(x, k):
    """Take out the hiss: the mean of each k samples."""
    return np.convolve(x, np.ones(k) / k, 'same')


def time(seconds):
    return np.arange(int(RATE * seconds)) / RATE


def thud():
    t = time(.28)
    boom = np.sin(2 * np.pi * (95 * t - 90 * t * t)) * np.exp(-t * 17)
    grit = low(rng.normal(size=len(t)), 5) * np.exp(-t * 28)
    return boom + .9 * grit


def burst():
    t = time(.75)
    air = low(rng.normal(size=len(t)), 3) * np.exp(-t * 6)
    deep = low(rng.normal(size=len(t)), 24) * np.exp(-t * 4.5) * 3
    return air + deep + .8 * np.sin(2 * np.pi * (120 * t - 70 * t * t)) * np.exp(-t * 9)


def grunt():
    t = time(.42)
    f = 105 - 70 * t + 9 * np.sin(2 * np.pi * 21 * t)
    ph = np.cumsum(f) / RATE
    voice = sum(np.sin(2 * np.pi * k * ph) * a for k, a in ((1, .5), (2, .9), (3, 1), (4, .8), (6, .6), (8, .4), (11, .25)))
    return voice * np.minimum(1, t * 40) * np.minimum(1, (t[-1] - t) * 9) + .5 * low(rng.normal(size=len(t)), 4) * np.exp(-t * 9)


for n, x in enumerate((thud(), burst(), grunt()), 1):
    x = np.tanh(1.8 * x / abs(x).max())
    x[-60:] *= np.linspace(1, 0, 60)
    data = np.round(128 + 118 * x / abs(x).max()).astype(np.uint8)
    with wave.open(os.path.join(GAME, 'BROCK%d.WAV' % n), 'wb') as w:
        w.setparams((1, 1, RATE, 0, 'NONE', ''))
        w.writeframes(data.tobytes())
    print('BROCK%d.WAV %d bytes' % (n, len(data) + 44))
