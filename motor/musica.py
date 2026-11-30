"""Trilha e efeitos sintetizados (sem músicas de terceiros). Só numpy.

trilha(estilo, seed, dur) -> np.ndarray estéreo float32 (48 kHz)
efeitos(eventos, dur)     -> whoosh nos cortes, pop nas mensagens, ding de notificação
"""
import numpy as np

SR = 48000
ESTILOS = ["lofi", "pop", "piano", "groove", "ambient", "tropical"]
# (bpm min, bpm max)
BPM = {"lofi": (76, 88), "pop": (104, 116), "piano": (68, 84), "groove": (94, 104),
       "ambient": (60, 72), "tropical": (100, 112)}
PROGS = [[0, 5, 3, 4], [0, 4, 5, 3], [5, 3, 0, 4], [0, 3, 5, 4], [3, 4, 0, 5]]
ESCALA = [0, 2, 4, 5, 7, 9, 11]


def _hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


try:
    from scipy.signal import lfilter as _lfilter
except Exception:  # sem scipy: versão em blocos só com numpy
    _lfilter = None


def _lp(x, a):
    """passa-baixa de 1 polo (a pequeno = mais abafado)."""
    if _lfilter is not None:
        return _lfilter([a], [1, -(1 - a)], x).astype(np.float32)
    y = np.empty_like(x); acc = 0.0
    for i in range(0, len(x), 4096):
        blk = x[i:i + 4096]
        # filtro IIR via recursão exata em bloco
        n = len(blk); k = (1 - a) ** np.arange(1, n + 1)
        conv = np.convolve(blk * a, (1 - a) ** np.arange(n))[:n]
        y[i:i + n] = conv + acc * k
        acc = y[i + n - 1]
    return y


def _env(n, atk, dec, sus=0.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(atk, 1e-4))
    return e * (sus + (1 - sus) * np.exp(-t / max(dec, 1e-4)))


def _tone(f, dur, kind="sine", atk=0.005, dec=0.4, sus=0.0, rng=None):
    n = int(dur * SR); t = np.arange(n) / SR
    if kind == "sine":
        s = np.sin(2 * np.pi * f * t)
    elif kind == "rhodes":
        s = np.sin(2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 3))
        s *= 1 + 0.15 * np.sin(2 * np.pi * 4.5 * t)
    elif kind == "piano":
        s = sum(np.sin(2 * np.pi * f * h * t) * a * np.exp(-t * h * 0.8) for h, a in [(1, 1), (2, .5), (3, .25), (4, .12)])
    elif kind == "pad":
        s = sum(((2 * ((f * d * t) % 1) - 1)) for d in (0.995, 1.0, 1.006)) / 3
    elif kind == "pluck":
        s = sum(np.sin(2 * np.pi * f * h * t) * a for h, a in [(1, 1), (2, .4), (3, .2)])
    elif kind == "marimba":
        s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 30)
    elif kind == "bass":
        s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t)
    return (s * _env(n, atk, dec, sus)).astype(np.float32)


def _noise(n, rng):
    return rng.standard_normal(n).astype(np.float32)


def _kick(rng):
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 50 + 90 * np.exp(-t * 30)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)).astype(np.float32)


def _snare(rng, soft=1.0):
    n = int(0.25 * SR); t = np.arange(n) / SR
    s = _lp(_noise(n, rng), 0.5) * np.exp(-t * 18) * 0.6 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25) * 0.4
    return (s * soft).astype(np.float32)


def _hat(rng):
    n = int(0.06 * SR); t = np.arange(n) / SR
    x = _noise(n, rng); x = x - _lp(x, 0.3)
    return (x * np.exp(-t * 70) * 0.35).astype(np.float32)


def _shaker(rng):
    n = int(0.09 * SR); t = np.arange(n) / SR
    x = _noise(n, rng); x = x - _lp(x, 0.25)
    return (x * np.minimum(1, t / 0.02) * np.exp(-t * 40) * 0.25).astype(np.float32)


def _put(buf, x, start, gain=1.0):
    i = int(start * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(x))
    buf[i:j] += x[:j - i] * gain


def trilha(estilo="lofi", seed=1, dur=25.0):
    rng = np.random.default_rng(seed)
    if estilo not in ESTILOS:
        estilo = ESTILOS[seed % len(ESTILOS)]
    bpm = rng.uniform(*BPM[estilo]); beat = 60 / bpm; bar = beat * 4
    root = 48 + int(rng.integers(0, 12))  # tom do dia
    prog = PROGS[int(rng.integers(0, len(PROGS)))]
    n = int((dur + 1) * SR)
    L = np.zeros(n, np.float32); R = np.zeros(n, np.float32)

    def acorde(grau):
        notas = [ESCALA[(grau + k) % 7] + 12 * ((grau + k) // 7) for k in (0, 2, 4)]
        return [root + x for x in notas]

    nbars = int(dur / bar) + 2
    for b in range(nbars):
        t0 = b * bar
        ch = acorde(prog[b % 4])
        if estilo in ("lofi",):
            for i, m in enumerate(ch + [ch[0] + 12]):
                s = _tone(_hz(m + 12), bar * 0.98, "rhodes", 0.01, 1.2, 0.2) * 0.10
                _put(L, s, t0 + i * 0.02); _put(R, s, t0 + i * 0.025)
            _put(L, _tone(_hz(ch[0] - 12), bar, "bass", 0.01, 1.0, 0.3) * 0.18, t0)
        elif estilo == "piano":
            pat = [0, 1, 2, 3, 2, 1, 0, 2]
            arp = ch + [ch[0] + 12]
            for k in range(8):
                s = _tone(_hz(arp[pat[k] % 4] + 12), beat * 2, "piano", 0.003, 0.9) * 0.12
                _put(L, s, t0 + k * beat / 2, 1.0); _put(R, s, t0 + k * beat / 2 + 0.004, 0.9)
            _put(L, _tone(_hz(ch[0]), bar, "piano", 0.003, 2.0) * 0.12, t0)
            _put(R, _tone(_hz(ch[0]), bar, "piano", 0.003, 2.0) * 0.12, t0)
        elif estilo == "ambient":
            for m in ch:
                s = _tone(_hz(m + 12), bar * 1.3, "pad", 0.8, 3.0, 0.6) * 0.05
                _put(L, s, t0); _put(R, s, t0 + 0.03)
            if b % 2 == 0:
                s = _tone(_hz(ch[2] + 24), bar, "sine", 0.4, 1.5) * 0.04
                _put(L, s, t0 + beat * 2); _put(R, s, t0 + beat * 2.1)
        elif estilo in ("pop", "tropical", "groove"):
            kind = {"pop": "pluck", "tropical": "marimba", "groove": "rhodes"}[estilo]
            arp = ch + [ch[1] + 12]
            for k in range(8):
                if estilo == "groove" and k % 2:
                    continue
                s = _tone(_hz(arp[(k * 3) % 4] + 12), beat * 0.6, kind, 0.003, 0.25) * 0.10
                (_put(L, s, t0 + k * beat / 2) if k % 2 else _put(R, s, t0 + k * beat / 2))
                _put(L if k % 2 else R, s * 0.5, t0 + k * beat / 2)
            # baixo
            for k in range(4):
                nota = ch[0] - 12 + (7 if (estilo == "groove" and k == 3) else 0)
                _put(L, _tone(_hz(nota), beat * 0.9, "bass", 0.005, 0.35, 0.2) * 0.16, t0 + k * beat)
            for m in ch:  # cama
                s = _tone(_hz(m + 12), bar, "pad", 0.3, 2.0, 0.4) * 0.025
                _put(L, s, t0); _put(R, s, t0)

    # bateria
    if estilo in ("lofi", "pop", "groove", "tropical"):
        nb = int(dur / beat) + 4
        for k in range(nb):
            tb = k * beat
            swing = beat * 0.08 if estilo == "lofi" and k % 2 else 0
            if estilo == "pop" or (estilo == "groove" and k % 2 == 0) or (estilo in ("lofi", "tropical") and k % 4 in (0, 2) and not (k % 4 == 2 and estilo == "tropical")):
                kk = _kick(rng) * (0.45 if estilo != "lofi" else 0.38); _put(L, kk, tb); _put(R, kk, tb)
            if k % 4 in (1, 3):
                sn = _snare(rng, 0.5 if estilo == "lofi" else 0.7) * 0.5; _put(L, sn, tb + swing); _put(R, sn, tb + swing)
            hh = _shaker(rng) if estilo == "tropical" else _hat(rng)
            for h in (0, 0.5):
                _put(R, hh, tb + h * beat + swing); _put(L, hh * 0.6, tb + h * beat + swing)
    if estilo == "lofi":  # chiado de vinil
        hiss = _lp(_noise(n, rng), 0.2) * 0.006
        L += hiss; R += hiss
        L = _lp(L, 0.35); R = _lp(R, 0.35)

    st = np.stack([L, R], 1)[: int(dur * SR)]
    # fade in/out
    f_in = int(0.4 * SR); f_out = int(1.2 * SR)
    st[:f_in] *= np.linspace(0, 1, f_in)[:, None]
    st[-f_out:] *= np.linspace(1, 0, f_out)[:, None]
    pk = np.abs(st).max() or 1
    return (st / pk * 0.8).astype(np.float32), bpm


def efeitos(eventos, dur, seed=7):
    """eventos: lista de (tempo, tipo) com tipo em whoosh|pop|ding|tick."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR); L = np.zeros(n, np.float32); R = np.zeros(n, np.float32)
    for t, tipo in eventos:
        if tipo == "whoosh":
            m = int(0.45 * SR); tt = np.arange(m) / SR
            x = _noise(m, rng)
            env = np.sin(np.pi * np.minimum(1, tt / 0.45)) ** 2
            a = np.linspace(0.05, 0.35, m)
            y = np.empty(m, np.float32); acc = 0.0
            for i in range(m):  # varredura do filtro
                acc += a[i] * (x[i] - acc); y[i] = acc
            y *= env * 0.35
            _put(L, y, t - 0.25); _put(R, y[::-1] * 0.0 + y, t - 0.24)
        elif tipo == "pop":
            m = int(0.08 * SR); tt = np.arange(m) / SR
            y = np.sin(2 * np.pi * (900 - 4000 * tt) * tt) * np.exp(-tt * 60) * 0.25
            _put(L, y.astype(np.float32), t); _put(R, y.astype(np.float32), t)
        elif tipo == "ding":
            y = (_tone(1318.5, 1.2, "sine", 0.002, 0.5) + 0.5 * _tone(1975.5, 1.2, "sine", 0.002, 0.3)) * 0.22
            _put(L, y, t); _put(R, y, t + 0.01)
        elif tipo == "tick":
            m = int(0.02 * SR); y = _noise(m, rng) * np.exp(-np.arange(m) / SR * 300) * 0.15
            _put(L, y, t); _put(R, y, t)
    return np.stack([L, R], 1)
