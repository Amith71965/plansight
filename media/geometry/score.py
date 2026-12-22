"""Synthesize the original 14-second geometry cue. No sampled audio."""
from array import array
from math import exp, sin, tau, tanh
from pathlib import Path
from random import Random
import sys
import wave

RATE = 48000
samples = array("d", [0]) * (14 * RATE)


def note(start, duration, frequency, gain, decay, glide=0, air=0):
    first = round(start * RATE)
    phase = noise = 0
    rng = Random(first)
    for i in range(min(round(duration * RATE), len(samples) - first)):
        t = i / RATE
        envelope = min(1, t * 65, (duration - t) * 6) * exp(-t * decay)
        phase += tau * (frequency + glide * exp(-t * 16)) / RATE
        noise = .95 * noise + .05 * rng.uniform(-1, 1)
        samples[first + i] += gain * envelope * (sin(phase) + air * noise)


for start, pitch in [(0, 73.416), (3.8, 55), (8.6, 65.406), (10.52, 73.416)]:
    for factor, strength in [(1, .19), (2, .09), (3.003, .06), (4, .035)]:
        note(start, 6, pitch * factor, strength, .52)
    note(start, 1.2, 44, .28, 4, 118)
for i, pitch in enumerate([293.66, 440, 587.33, 659.26, 880, 1174.66]):
    at = 4.23 + .49 * i
    note(at, 2.3, pitch, .13, 3.4)
    note(at, .26, pitch * 2, .07, 19, 420, 4)
    note(at + .27, 1.6, pitch, .035, 3)
for at in (1.5, 3.25, 8.41, 10.38):
    note(at, 1.85, 92, .13, 2.8, 66, 2.6)
for pitch in (293.66, 440, 659.26, 880):
    note(10.55, 3.4, pitch, .08, 1.1)

pcm = array("h", (int(30000 * tanh(v) * min(1, (len(samples)-i) / RATE))
                  for i, v in enumerate(samples)))
if sys.byteorder != "little":
    pcm.byteswap()
with wave.open(str(Path(__file__).with_suffix(".wav")), "wb") as wav:
    wav.setparams((1, 2, RATE, 0, "NONE", ""))
    wav.writeframes(pcm.tobytes())
