"""Makes CLOCH.WAV, the bell: 4 seconds, 8 bits, mono, 8,000 a second. python3 adventure/make/cloch.py

A bell is a handful of plain tones, not quite in tune with each other, and the high ones die away first.
Each tone here is really two, very close together, which gives the slow beat of a big bell.
"""
import os, wave
import numpy as np

RATE, NOTE = 8000, 196.0                                            # the G that the tunes are in
#        times NOTE, how loud, and how many seconds until it has faded to a third
TONES = ((.5, .55, 2.6), (1, 1, 1.9), (1.2, .7, 1.3), (1.5, .35, .9), (2, .9, 1.0), (2.52, .3, .5), (3.01, .4, .45), (4.1, .3, .28), (5.4, .22, .16), (6.8, .16, .1), (9.2, .1, .05))
t = np.arange(4 * RATE) / RATE
y = sum(v * np.exp(-t / s) * (np.sin(2 * np.pi * NOTE * k * t) + .5 * np.sin(2 * np.pi * (NOTE * k + .9) * t)) for k, v, s in TONES)
y += np.random.default_rng(1).normal(0, .8, len(t)) * np.exp(-t / .008)     # the clapper strikes
y = np.tanh(1.3 * y / abs(y).max())
y[:16] *= np.linspace(0, 1, 16); y[-1600:] *= np.linspace(1, 0, 1600)
with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'CLOCH.WAV'), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(1); w.setframerate(RATE)
    w.writeframes(np.round(128 + 122 * y / abs(y).max()).astype('uint8').tobytes())
