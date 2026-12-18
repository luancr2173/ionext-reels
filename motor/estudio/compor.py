#!/usr/bin/env python3
"""Trilha original: eletrônica moderna e limpa, ~104 BPM, para Reel de tecnologia com voz.
Sub-baixo suave, pad quente com sidechain, pluck em arpejo com delay, kick macio, hats e clap leves."""
import numpy as np, wave, sys
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
D = float(sys.argv[1]) if len(sys.argv) > 1 else 52.8
BPM = 120.0
beat = 60 / BPM; bar = 4 * beat; s16 = beat / 4
N = int(D * SR)
rng = np.random.default_rng(1218)

def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def put(buf, y, t):
    i = int(t * SR)
    if i >= len(buf): return
    j = min(len(buf), i + len(y)); buf[i:j] += y[:j - i]
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def saw(f, n, ph=0.0):
    t = np.arange(n) / SR; return 2 * ((f * t + ph) % 1) - 1

# progressão (Lá menor): Am9 - Fmaj7 - C(add9) - G6 ; 1 compasso cada
PROG = [(57, [57, 60, 64, 67, 71]), (53, [53, 57, 60, 64, 67]), (48, [55, 60, 62, 64, 67]), (55, [55, 59, 62, 64, 66])]

pad = np.zeros(N); plk = np.zeros(N); bas = np.zeros(N); kick = np.zeros(N); hat = np.zeros(N); clap = np.zeros(N)
nbars = int(np.ceil(D / bar)) + 1

for b in range(nbars):
    t0 = b * bar
    root, ch = PROG[b % 4]
    # ---- pad: serras desafinadas, filtradas, ataque lento
    n = int(bar * SR * 1.05)
    env = np.minimum(1, np.arange(n) / (0.35 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.25 * SR))
    y = np.zeros(n)
    for m in ch[:4]:
        for det in (-0.08, 0.0, 0.08):
            y += saw(mtof(m + 12) * 2 ** (det / 12), n, rng.random())
    put(pad, lp(y, 2200) * env * 0.032, t0)
    # ---- sub-baixo: senoide com leve saturação
    for pos, dur in ((0.5, 0.4), (1.5, 0.4), (2.5, 0.4), (3.25, 0.2), (3.5, 0.4)):
        n = int(dur * beat * SR); t = np.arange(n) / SR
        f = mtof(root - 12)
        e = np.minimum(1, t / 0.008) * np.exp(-t * 1.2) * np.minimum(1, (n - np.arange(n)) / (0.03 * SR))
        y = np.tanh(1.6 * np.sin(2 * np.pi * f * t)) * e
        put(bas, y * 0.33, t0 + pos * beat)
    # ---- pluck: arpejo em semicolcheias (padrão com respiros)
    pat = [0, 2, 1, 3, None, 2, 4, 1, 0, None, 2, 3, 1, None, 4, 2]
    for k, idx in enumerate(pat):
        if idx is None: continue
        m = ch[idx] + 12
        n = int(0.32 * SR); t = np.arange(n) / SR
        y = saw(mtof(m), n) * 0.5 + np.sin(2 * np.pi * mtof(m) * t) * 0.6
        cut = 600 + 3800 * np.exp(-t * 22)  # filtro que fecha rápido
        y = lp(y, 4200) * np.exp(-t * 9)
        vel = 0.75 + 0.25 * ((k % 4) == 0)
        put(plk, y * 0.075 * vel, t0 + k * s16)
    # ---- kick macio no 1 e 3 (e no 3.5 a cada 2 compassos)
    hits = [0, 1, 2, 3]
    for pos in hits:
        n = int(0.38 * SR); t = np.arange(n) / SR
        f = 48 + 70 * np.exp(-t * 32)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
        y += lp(rng.standard_normal(n), 3000) * np.exp(-t * 120) * 0.08
        put(kick, y * 0.55, t0 + pos * beat)
    # ---- hats: colcheias fechadas + aberto no contratempo
    for k in range(16):
        n = int(0.05 * SR); t = np.arange(n) / SR
        y = hp(rng.standard_normal(n), 7500) * np.exp(-t * 80)
        put(hat, y * (0.05 if k % 4 == 2 else 0.026), t0 + k * s16 + (0.008 if k % 2 else 0))
    for k in (1, 3):
        n = int(0.22 * SR); t = np.arange(n) / SR
        y = hp(rng.standard_normal(n), 6000) * np.exp(-t * 14)
        put(hat, y * 0.022, t0 + (k + 0.5) * beat)
    # ---- clap/snap leve no 2 e 4
    for k in (1, 3):
        n = int(0.25 * SR); t = np.arange(n) / SR
        y = bp(rng.standard_normal(n), 900, 5000) * (np.exp(-t * 30) + 0.4 * np.exp(-np.maximum(0, t - 0.012) * 30) * (t > 0.012))
        put(clap, y * 0.11, t0 + k * beat)

# delay pontuado no pluck (3/16) e reverb no pad/pluck
dl = int(3 * s16 * SR)
plk_d = plk.copy()
for i, g in enumerate((0.33, 0.15, 0.07), 1):
    plk_d[i * dl:] += plk[:-i * dl] * g
ir_n = int(2.2 * SR); ir = rng.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / SR * 2.6); ir = lp(ir, 5000); ir /= np.abs(ir).sum() ** 0.5 * 40
rev = fftconvolve(pad * 0.6 + plk_d * 0.8, ir)[:N]

# sidechain: o pad e o reverb "respiram" com o kick
pump = np.ones(N)
for b in range(nbars):
    for pos in (0, 1, 2, 3):
        i = int((b * bar + pos * beat) * SR); n = int(0.35 * SR); t = np.arange(n) / SR
        seg = 1 - 0.55 * np.exp(-t * 9)
        j = min(N, i + n)
        if i < N: pump[i:j] = np.minimum(pump[i:j], seg[:j - i])

# arranjo: intro filtrada (2 compassos), corpo, respiro no meio, fecho
tt = np.arange(N) / SR
intro = np.clip(tt / (1 * bar), 0, 1)
drums_on = np.clip((tt - 1 * bar + 0.2) / 0.2, 0, 1)
breath = 1 - 0.35 * np.clip(1 - np.abs(tt - 26.0) / 1.6, 0, 1)  # suaviza na virada (agente IONEXT)
fade = np.clip((D - tt) / 3.0, 0, 1)
music = (pad * pump + rev * pump * 0.9 + plk_d * 0.9 + bas * (0.6 + 0.4 * intro))
music = lp(music, 900) * (1 - intro) + music * intro  # abre o filtro na intro
drums = (kick + hat + clap) * drums_on * breath
mix = (music + drums) * fade
mix = hp(mix, 30)
mix = np.tanh(mix * 1.4) / 1.4
mix /= np.abs(mix).max() / 0.8
# estéreo: hats e reverb um pouco abertos
L = mix + hp(rev * pump, 200) * 0.15 * fade + hat * drums_on * 0.15 * fade
R = mix - hp(rev * pump, 200) * 0.15 * fade - hat * drums_on * 0.15 * fade
st = np.stack([L, R], 1); st /= np.abs(st).max() / 0.8
x = (st * 32767).astype(np.int16)
with wave.open('trilha_original.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
print('ok', D, 's', BPM, 'BPM')
