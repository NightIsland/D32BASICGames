#!/usr/bin/env python3
"""Make what the androids say in Talking Android Attack: android/SAY1.WAV to SAY8.WAV.

    python3 tools/makespeech.py

eSpeak NG (https://github.com/espeak-ng/espeak-ng) speaks each phrase on one
note, and the rest here makes a machine of it: a short echo, as if from inside a
tin, and a buzz. The files are 8 bits, mono, 8,000 samples a second. Needs the
programs espeak-ng and ffmpeg, and numpy for Python.
"""
import os, subprocess, wave
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RATE = 8000
SAY = ['Intruder alert!', 'Get the intruder!', 'The intruder must not escape!',
       'Got the intruder!', 'Coward!', 'Crown stolen!', 'Danger!', 'Room clear!']


def speak(text):
    ssml = '<speak><prosody range="0">%s</prosody></speak>' % text
    wav = subprocess.run(['espeak-ng', '-m', '-v', 'en-gb', '-p', '22', '-s', '150', '--stdout', ssml],
                         check=True, capture_output=True).stdout
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', '-', '-af', 'highpass=f=180,lowpass=f=3700',
                          '-ac', '1', '-ar', str(RATE), '-f', 's16le', '-'],
                         input=wav, check=True, capture_output=True).stdout
    return np.frombuffer(raw, '<i2') / 32768


def machine(x):
    t = np.arange(len(x)) / RATE
    x = x * (.7 + .3 * np.sign(np.sin(2 * np.pi * 55 * t)))     # the buzz
    y = np.concatenate([x, np.zeros(RATE // 20)])
    d = RATE * 9 // 1000                                        # the tin
    for i in range(d, len(y), d):
        n = min(d, len(y) - i)
        y[i:i + n] += .45 * y[i - d:i - d + n]
    y /= abs(y).max()
    y = np.tanh(2.2 * y)                                        # louder, and rougher
    loud = np.flatnonzero(abs(y) > .03)
    y = y[loud[0]:loud[-1] + 1]
    fade = np.linspace(0, 1, 40)
    y[:40] *= fade
    y[-40:] *= fade[::-1]
    return np.round(128 + 120 * y / abs(y).max()).astype(np.uint8)


if __name__ == '__main__':
    for n, text in enumerate(SAY, 1):
        data = machine(speak(text))
        with wave.open(os.path.join(HERE, 'android', 'SAY%d.WAV' % n), 'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(1)
            w.setframerate(RATE)
            w.writeframes(data.tobytes())
        print('SAY%d.WAV  %.2f seconds  %s' % (n, len(data) / RATE, text))
