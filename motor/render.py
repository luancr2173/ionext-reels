#!/usr/bin/env python3
"""Motor de Reels da IONEXT — monta um Reel 9:16 (1080x1920, 30 fps) a partir de um spec JSON.

Uso:
  python3 render.py spec.json [--voz voz.mp3] [--out reel.mp4] [--stills pasta]

Roda com python3 + Pillow + numpy + ffmpeg (scipy é opcional). Não precisa de internet.
Formato do spec: ver README.md.
"""
import argparse, json, os, re, subprocess, sys, math, shutil, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import musica

W, H, FPS = 1080, 1920, 30
SAFE_TOP, SAFE_BOT = 300, 1520          # área segura do Reels (interface cobre o resto)
MX = 90                                  # margem lateral
TRANS = 0.24                             # duração da transição entre cenas (s)


def fonte(nome, tam):
    p = os.path.join(AQUI, "fontes", nome)
    try:
        return ImageFont.truetype(p, tam)
    except OSError:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", tam)


F_TIT = "InterDisplay-Bold.otf"; F_SEMI = "InterDisplay-SemiBold.otf"
F_MED = "Inter-Medium.otf"; F_REG = "Inter-Regular.otf"; F_SB = "Inter-SemiBold.otf"
F_SERIF_IT = "Gelasio-Italic.ttf"

# ---------------------------------------------------------------- temas
TEMAS = {
    "noite":  dict(bg=((4, 6, 14), (12, 20, 52)), glow=(60, 70, 190), txt=(246, 247, 252), sub=(170, 178, 205),
                   acc=(41, 151, 255), hl="cor", surf=(20, 24, 36), surf_txt=(235, 238, 248), logo="branco", btn_txt=(255, 255, 255)),
    "preto":  dict(bg=((0, 0, 0), (8, 8, 12)), glow=(20, 60, 140), txt=(255, 255, 255), sub=(160, 160, 170),
                   acc=(41, 151, 255), hl="cor", surf=(20, 20, 22), surf_txt=(240, 240, 244), logo="branco", btn_txt=(255, 255, 255)),
    "azul":   dict(bg=((16, 92, 214), (41, 151, 255)), glow=(120, 200, 255), txt=(255, 255, 255), sub=(225, 236, 255),
                   acc=(11, 11, 12), hl="cor", surf=(255, 255, 255), surf_txt=(20, 24, 40), logo="branco", btn_txt=(255, 255, 255)),
    "papel":  dict(bg=((243, 238, 228), (236, 229, 216)), glow=(255, 250, 240), txt=(23, 23, 26), sub=(95, 92, 88),
                   acc=(0, 102, 204), hl="serif", surf=(255, 255, 255), surf_txt=(23, 23, 26), logo="escuro", btn_txt=(255, 255, 255)),
    "branco": dict(bg=((250, 250, 251), (240, 242, 246)), glow=(220, 232, 255), txt=(17, 17, 20), sub=(90, 94, 104),
                   acc=(0, 102, 204), hl="marca", surf=(255, 255, 255), surf_txt=(17, 17, 20), logo="escuro", btn_txt=(255, 255, 255)),
}


def ease(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def fundo(tema):
    a, b = np.array(tema["bg"][0], float), np.array(tema["bg"][1], float)
    y = np.linspace(0, 1, H)[:, None, None]
    arr = (a + (b - a) * y) * np.ones((1, W, 1))
    # brilho suave
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.exp(-(((xx - W * 0.75) / 700) ** 2 + ((yy - H * 0.28) / 600) ** 2))
    arr = arr * (1 - 0.35 * d[..., None]) + np.array(tema["glow"], float) * 0.35 * d[..., None]
    # grão fixo bem leve
    rng = np.random.default_rng(3)
    arr += rng.normal(0, 2.2, (H, W, 1))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


# ---------------------------------------------------------------- texto
def tokens(txt):
    """'Ninguém **respondeu**' -> [(palavra, destaque)]"""
    out = []
    for i, parte in enumerate(re.split(r"\*\*", txt or "")):
        ws = parte.split()
        if ws and out and parte[:1] not in (" ", "") and i % 2 == 0:
            w0, hl0, suf0 = out[-1]          # pontuação colada no destaque: "**avaliação**."
            out[-1] = (w0, hl0, suf0 + ws.pop(0))
        for w in ws:
            out.append((w, i % 2 == 1, ""))
    return out


def layout(toks, f, f_hl, maxw):
    linhas, linha, x = [], [], 0
    esp = f.getlength(" ")
    for w, hl, suf in toks:
        ff = f_hl if hl else f
        ww = ff.getlength(w) + f.getlength(suf)
        if linha and x + ww > maxw:
            linhas.append(linha); linha, x = [], 0
        linha.append([w, hl, x, ww, suf]); x += ww + esp
    if linha:
        linhas.append(linha)
    return linhas


def ajusta(toks, nome, tam, maxw, max_linhas, tema, minimo=54):
    while True:
        f = fonte(nome, tam)
        f_hl = fonte(F_SERIF_IT, int(tam * 1.04)) if tema["hl"] == "serif" else f
        ls = layout(toks, f, f_hl, maxw)
        if len(ls) <= max_linhas or tam <= minimo:
            return f, f_hl, ls, tam
        tam -= 4


class Texto:
    """Bloco de texto com revelação palavra a palavra."""

    def __init__(self, txt, tema, nome=F_TIT, tam=92, maxw=W - 2 * MX, max_linhas=4, cor=None,
                 align="left", entrelinha=1.12, minimo=54):
        self.toks = tokens(txt); self.tema = tema; self.align = align
        self.f, self.f_hl, self.linhas, self.tam = ajusta(self.toks, nome, tam, maxw, max_linhas, tema, minimo)
        self.lh = int(self.tam * entrelinha); self.cor = cor or tema["txt"]; self.maxw = maxw
        self.altura = self.lh * len(self.linhas)

    def desenha(self, lay, x0, y0, t, inicio=0.0, passo=0.055, dur=0.34, alpha=1.0):
        d = ImageDraw.Draw(lay); i = 0
        for li, linha in enumerate(self.linhas):
            larg = linha[-1][2] + linha[-1][3]
            dx = (self.maxw - larg) / 2 if self.align == "center" else 0
            for w, hl, x, ww, suf in linha:
                p = ease((t - inicio - i * passo) / dur); i += 1
                if p <= 0:
                    continue
                a = int(255 * p * alpha); dy = (1 - p) * 34
                px, py = x0 + dx + x, y0 + li * self.lh + dy
                if hl and self.tema["hl"] == "marca":
                    d.rounded_rectangle([px - 8, py + self.tam * 0.18, px + ww + 8, py + self.tam * 1.08], 10,
                                        fill=(191, 220, 255, int(a * 0.95)))
                cor = self.tema["acc"] if hl and self.tema["hl"] in ("cor", "serif") else self.cor
                ff = self.f_hl if hl else self.f
                d.text((px, py), w, font=ff, fill=(*cor, a))
                if suf:
                    d.text((px + ff.getlength(w), py), suf, font=self.f, fill=(*self.cor, a))


def kicker(lay, txt, tema, x, y, t, inicio=0.0, cor=None):
    if not txt:
        return 0
    p = ease((t - inicio) / 0.35)
    if p <= 0:
        return 52
    f = fonte(F_SB, 34); d = ImageDraw.Draw(lay)
    cor = cor or tema["acc"]
    d.rounded_rectangle([x, y + 15, x + 46 * p, y + 21], 3, fill=(*cor, int(255 * p)))
    s = txt.upper(); cx = x + 62
    for ch in s:  # espaçamento entre letras
        d.text((cx, y), ch, font=f, fill=(*cor, int(255 * p)))
        cx += f.getlength(ch) + 3
    return 52


def gradiente(img, de_cima=False, forca=0.82, altura=0.6):
    g = np.zeros((H, 1), np.float32)
    n = int(H * altura); rampa = np.linspace(0, 1, n) ** 1.4
    if de_cima:
        g[:n, 0] = rampa[::-1]
    else:
        g[H - n:, 0] = rampa
    arr = np.asarray(img).astype(np.float32) * (1 - forca * g[..., None])
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))


def cobrir(img, w=W, h=H):
    r = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * r + 1), int(img.height * r + 1)), Image.LANCZOS)
    x = (img.width - w) // 2; y = (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


# ---------------------------------------------------------------- cenas
class Cena:
    def __init__(self, c, tema, base, pasta_spec):
        self.c = c; self.tema = tema; self.base = base; self.pasta = pasta_spec
        self.dur = float(c.get("dur") or self.dur_padrao())
        self.eventos = []

    def path(self, p):
        if not p:
            return None
        for cand in (p, os.path.join(self.pasta, p), os.path.join(AQUI, p), os.path.join(AQUI, "..", p)):
            if os.path.exists(cand):
                return cand
        raise FileNotFoundError(p)

    def dur_padrao(self):
        fala = self.c.get("line") or ""
        return max(2.4, len(fala.split()) / 2.5 + 0.7)

    def fechar(self):
        pass


class CenaTexto(Cena):
    """hook / statement: kicker + título (**destaque**) + corpo, com ou sem foto."""

    def __init__(self, *a):
        super().__init__(*a)
        c = self.c; foto = self.path(c.get("photo"))
        self.foto = cobrir(Image.open(foto).convert("RGB"), int(W * 1.1), int(H * 1.1)) if foto else None
        self.pos = c.get("pos") or ("bottom" if self.foto else "center")
        cor = (255, 255, 255) if self.foto else None
        tam = 104 if c.get("type") == "hook" else (100 if not self.foto else 92)
        if c.get("big") and self.pos == "center":
            self.pos = "bottom"
        self.tit = Texto(c.get("title", ""), self.tema, tam=tam, cor=cor)
        self.body = Texto(c.get("body", ""), self.tema, nome=F_REG, tam=44, max_linhas=4,
                          cor=(225, 228, 238) if self.foto else self.tema["sub"], entrelinha=1.3) if c.get("body") else None

    def frame(self, t):
        if self.foto:
            z = 1.0 + 0.06 * (t / self.dur)
            fw, fh = self.foto.size; cw, ch = int(W * 1.1 / z), int(H * 1.1 / z)
            x, y = (fw - cw) // 2, (fh - ch) // 2
            img = self.foto.crop((x, y, x + cw, y + ch)).resize((W, H), Image.BILINEAR)
            img = gradiente(img, de_cima=(self.pos == "top"), forca=0.85, altura=0.62)
        else:
            img = self.base.copy()
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if self.c.get("big"):
            fb = fonte(F_TIT, 300); bg = str(self.c["big"]); pb = ease(t / 0.6)
            while fb.getlength(bg) > W - 60 and fb.size > 120:
                fb = fonte(F_TIT, fb.size - 20)
            ImageDraw.Draw(lay).text(((W - fb.getlength(bg)) / 2, SAFE_TOP + 60 - (1 - pb) * 40), bg, font=fb,
                                     fill=(*self.tema["acc"], int(60 * pb)))
        alt = 52 * bool(self.c.get("kicker")) + self.tit.altura + (30 + self.body.altura if self.body else 0)
        if self.pos == "top":
            y = SAFE_TOP + 40
        elif self.pos == "bottom":
            y = SAFE_BOT - alt - 20
        else:
            y = (SAFE_TOP + SAFE_BOT) / 2 - alt / 2 - 40
        y += kicker(lay, self.c.get("kicker"), self.tema, MX, y, t, 0.05,
                    cor=(120, 190, 255) if self.foto and self.tema["hl"] != "cor" else None)
        self.tit.desenha(lay, MX, y, t, 0.15)
        if self.body:
            fim_tit = 0.15 + len(self.tit.toks) * 0.055 + 0.15
            self.body.desenha(lay, MX, y + self.tit.altura + 30, t, fim_tit, passo=0.02)
        return Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")


class CenaFrase(Cena):
    """frase: uma frase curta em tela cheia, grande, centralizada (ex.: o que o dono manda todo dia)."""

    def __init__(self, *a):
        super().__init__(*a)
        self.tit = Texto(self.c.get("text") or self.c.get("title", ""), self.tema, tam=128, align="center",
                         max_linhas=4, minimo=80)
        self.sub = Texto(self.c.get("body", ""), self.tema, nome=F_MED, tam=44, align="center",
                         cor=self.tema["sub"]) if self.c.get("body") else None

    def frame(self, t):
        img = self.base.copy(); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        q = fonte(F_SERIF_IT, 420); p = ease(t / 0.5)
        d.text((MX - 20, SAFE_TOP + 40), "“", font=q, fill=(*self.tema["acc"], int(70 * p)))
        alt = self.tit.altura + (40 + self.sub.altura if self.sub else 0)
        y = (SAFE_TOP + SAFE_BOT) / 2 - alt / 2
        if self.c.get("kicker"):
            kk = self.c["kicker"].upper(); f = fonte(F_SB, 34)
            d.text(((W - f.getlength(kk)) / 2, y - 90), kk, font=f, fill=(*self.tema["acc"], int(255 * p)))
        self.tit.desenha(lay, MX, y, t, 0.1, passo=0.08, dur=0.4)
        if self.sub:
            self.sub.desenha(lay, MX, y + self.tit.altura + 40, t, 0.4 + len(self.tit.toks) * 0.08, passo=0.03)
        return Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")


class CenaVideo(Cena):
    """video: um clipe (ex.: cena 3D do Blender) como fundo, com texto opcional por cima."""

    def __init__(self, *a):
        super().__init__(*a)
        self.clip = self.path(self.c["clip"])
        self.inicio = float(self.c.get("from", 0))
        self.proc = None; self.ultimo = None; self.n = 0
        self.tit = Texto(self.c.get("title", ""), self.tema, tam=96, cor=(255, 255, 255)) if self.c.get("title") else None
        self.pos = self.c.get("pos", "top")
        if self.c.get("ding_at") is not None:
            self.eventos.append((float(self.c["ding_at"]), "ding"))

    def dur_padrao(self):
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                              self.path(self.c["clip"])], capture_output=True, text=True).stdout
        return float(out.strip()) - float(self.c.get("from", 0))

    def _abre(self):
        self.proc = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(self.inicio), "-i", self.clip, "-vf",
                                      f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}",
                                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)

    def frame(self, t):
        if self.proc is None:
            self._abre()
        alvo = int(t * FPS)
        while self.n <= alvo:
            buf = self.proc.stdout.read(W * H * 3)
            if len(buf) < W * H * 3:
                break  # clipe acabou: segura o último quadro
            self.ultimo = Image.frombuffer("RGB", (W, H), buf); self.n += 1
        img = self.ultimo.copy()
        if not self.tit:
            return img
        img = gradiente(img, de_cima=(self.pos == "top"), forca=0.75, altura=0.45)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        y = SAFE_TOP + 30 if self.pos == "top" else SAFE_BOT - self.tit.altura - 70
        y += kicker(lay, self.c.get("kicker"), self.tema, MX, y, t, 0.1, cor=(120, 190, 255))
        self.tit.desenha(lay, MX, y, t, float(self.c.get("text_at", 0.2)))
        return Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")

    def fechar(self):
        if self.proc:
            self.proc.kill()


class CenaChat(Cena):
    """chat: conversa estilo app de mensagens, mensagens entrando no tempo `at`."""

    def __init__(self, *a):
        super().__init__(*a)
        self.msgs = self.c.get("messages", [])
        for i, m in enumerate(self.msgs):
            m.setdefault("at", 0.6 + i * 1.4)
            self.eventos.append((float(m["at"]), "pop"))
        self.tit = Texto(self.c.get("title", ""), self.tema, tam=72, max_linhas=2) if self.c.get("title") else None
        self.f_msg = fonte(F_REG, 42); self.f_hora = fonte(F_REG, 26); self.f_nome = fonte(F_SB, 40)

    def dur_padrao(self):
        ats = [float(m.get("at", 0.6 + i * 1.4)) for i, m in enumerate(self.c.get("messages", []))]
        return max(super().dur_padrao(), (max(ats) if ats else 0) + 1.6)

    def _altura_final(self):
        tot = 0
        for m in self.msgs:
            n = len(self._quebra(m["text"], 640)); tot += 42 * 1.28 * n + 70 + 22
        return max(tot, 300)

    def _quebra(self, txt, maxw):
        linhas, cur = [], ""
        for w in txt.split():
            tst = (cur + " " + w).strip()
            if self.f_msg.getlength(tst) > maxw and cur:
                linhas.append(cur); cur = w
            else:
                cur = tst
        return linhas + [cur]

    def frame(self, t):
        T = self.tema; img = self.base.copy(); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        y = SAFE_TOP + 10
        if self.c.get("kicker") or self.tit:
            y += kicker(lay, self.c.get("kicker"), T, MX, y, t, 0.0)
            if self.tit:
                self.tit.desenha(lay, MX, y, t, 0.1); y += self.tit.altura + 30
        # painel
        px0, px1, py0 = 60, W - 60, max(y + 10, 520)
        py1 = min(SAFE_BOT + 40, py0 + 170 + self._altura_final() + 30)
        escuro = sum(T["bg"][0]) < 300
        painel = (18, 20, 28) if escuro else (255, 255, 255)
        d.rounded_rectangle([px0, py0, px1, py1], 44, fill=(*painel, 245),
                            outline=None if escuro else (225, 228, 235, 255), width=2)
        # cabeçalho
        nome = self.c.get("contact", "Cliente")
        d.ellipse([px0 + 36, py0 + 30, px0 + 116, py0 + 110], fill=(*T["acc"], 255) if T["acc"] != (11, 11, 12) else (41, 151, 255, 255))
        ini = nome[:1].upper(); fi = fonte(F_SB, 40)
        d.text((px0 + 76 - fi.getlength(ini) / 2, py0 + 46), ini, font=fi, fill=(255, 255, 255, 255))
        cor_t = (240, 242, 248) if escuro else (20, 22, 30)
        d.text((px0 + 140, py0 + 34), nome, font=self.f_nome, fill=(*cor_t, 255))
        d.text((px0 + 140, py0 + 82), self.c.get("status", "online"), font=self.f_hora, fill=(130, 200, 140, 255))
        d.line([px0 + 30, py0 + 140, px1 - 30, py0 + 140], fill=(*((60, 64, 76) if escuro else (232, 234, 240)), 255), width=2)
        # mensagens (as mais recentes empurram as antigas para cima)
        maxw = 640; blocos = []
        for i, m in enumerate(self.msgs):
            at = float(m["at"])
            digitando = m.get("from") == "agente" and t < at and t > at - 0.9 and (i == 0 or t > float(self.msgs[i - 1]["at"]) + 0.3)
            if t < at and not digitando:
                continue
            linhas = self._quebra(m["text"], maxw) if not digitando else []
            bw = max(self.f_msg.getlength(l) for l in linhas) + 56 if linhas else 140
            bh = 42 * 1.28 * len(linhas) + 70 if linhas else 84
            blocos.append((m, linhas, bw, bh, at, digitando))
        altura_tot = sum(b[3] + 22 for b in blocos)
        espaco = py1 - 40 - (py0 + 170)
        if altura_tot > espaco:               # passou do painel: rola para cima
            ini = 0; acc = altura_tot
            while acc > espaco and ini < len(blocos) - 1:
                acc -= blocos[ini][3] + 22; ini += 1
            blocos = blocos[ini:]
        yb = py0 + 170
        for m, linhas, bw, bh, at, digitando in blocos:
            p = 1.0 if digitando else ease((t - at) / 0.22)
            s = 0.88 + 0.12 * p
            agente = m.get("from") == "agente"
            x0 = px1 - 40 - bw if agente else px0 + 40
            cor_b = (41, 151, 255) if agente else ((38, 42, 54) if escuro else (238, 240, 245))
            cor_tx = (255, 255, 255) if agente else cor_t
            cx, cy = x0 + bw / 2, yb + bh / 2
            bx0, by0 = cx - bw * s / 2, cy - bh * s / 2
            a = int(255 * p)
            d.rounded_rectangle([bx0, by0, bx0 + bw * s, by0 + bh * s], 30, fill=(*cor_b, a))
            if digitando:
                for k in range(3):
                    fase = (t * 3 + k * 0.3) % 1
                    r = 9 + 4 * math.sin(fase * math.pi)
                    xx = bx0 + 40 + k * 30; yy = by0 + bh / 2
                    d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, 200))
            else:
                for li, l in enumerate(linhas):
                    d.text((bx0 + 28, by0 + 22 + li * 42 * 1.28), l, font=self.f_msg, fill=(*cor_tx, a))
                hora = m.get("time", "")
                if hora:
                    d.text((bx0 + bw * s - 28 - self.f_hora.getlength(hora), by0 + bh * s - 40), hora, font=self.f_hora,
                           fill=(*((220, 235, 255) if agente else (140, 145, 160)), a))
            yb += bh + 22
        return Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")


class CenaLista(Cena):
    def __init__(self, *a):
        super().__init__(*a)
        self.tit = Texto(self.c.get("title", ""), self.tema, tam=84, max_linhas=3)
        self.items = [Texto(i, self.tema, nome=F_SEMI, tam=56, maxw=W - 2 * MX - 110, max_linhas=2) for i in self.c.get("items", [])[:4]]
        for k in range(len(self.items)):
            self.eventos.append((0.7 + k * 0.5, "tick"))

    def frame(self, t):
        img = self.base.copy(); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        alt = 52 + self.tit.altura + 60 + sum(i.altura + 40 for i in self.items)
        y = (SAFE_TOP + SAFE_BOT) / 2 - alt / 2
        y += kicker(lay, self.c.get("kicker"), self.tema, MX, y, t, 0.0)
        self.tit.desenha(lay, MX, y, t, 0.1); y += self.tit.altura + 60
        for k, it in enumerate(self.items):
            p = ease((t - 0.7 - k * 0.5) / 0.3)
            if p > 0:
                cx, cy = MX + 34, y + it.tam * 0.62
                d.ellipse([cx - 32 * p, cy - 32 * p, cx + 32 * p, cy + 32 * p], fill=(*self.tema["acc"], int(255 * p)))
                if p > 0.6:
                    cor = (255, 255, 255) if self.tema["acc"] != (11, 11, 12) else (255, 255, 255)
                    d.line([(cx - 13, cy + 1), (cx - 3, cy + 11), (cx + 15, cy - 10)], fill=(*cor, 255), width=7)
            it.desenha(lay, MX + 100, y, t, 0.75 + k * 0.5, passo=0.03)
            y += it.altura + 40
        return Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")


class CenaCTA(Cena):
    def __init__(self, *a):
        super().__init__(*a)
        lg = "logo_branco.png" if self.tema["logo"] == "branco" else "logo_escuro.png"
        self.logo = Image.open(os.path.join(AQUI, "assets", lg)).convert("RGBA")
        self.tit = Texto(self.c.get("title", ""), self.tema, tam=80, align="center", max_linhas=3)
        self.body = Texto(self.c.get("body", ""), self.tema, nome=F_REG, tam=44, align="center",
                          cor=self.tema["sub"], entrelinha=1.3) if self.c.get("body") else None
        self.fb = fonte(F_SB, 46); self.ff = fonte(F_MED, 36)
        self.eventos.append((0.15, "ding"))

    def dur_padrao(self):
        return max(super().dur_padrao(), 3.0)

    def frame(self, t):
        T = self.tema; img = self.base.copy(); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        p = ease(t / 0.5); tam = int(230 * (0.8 + 0.2 * p))
        lg = self.logo.resize((tam, int(tam * self.logo.height / self.logo.width)), Image.LANCZOS)
        a = np.asarray(lg).copy(); a[..., 3] = (a[..., 3] * p).astype(np.uint8); lg = Image.fromarray(a)
        lay.alpha_composite(lg, (int((W - lg.width) / 2), int(560 - lg.height / 2)))
        fw = fonte(F_TIT, 52); marca = "IONEXT"
        d.text(((W - fw.getlength(marca)) / 2, 700), marca, font=fw, fill=(*T["txt"], int(255 * p)))
        y = 840
        self.tit.desenha(lay, MX, y, t, 0.3); y += self.tit.altura + 30
        if self.body:
            self.body.desenha(lay, MX, y, t, 0.6, passo=0.02); y += self.body.altura + 30
        pb = ease((t - 0.8) / 0.35)
        if pb > 0:
            bt = self.c.get("button", "Entre em contato conosco"); bw = self.fb.getlength(bt) + 120
            pulso = 1 + 0.025 * math.sin(max(0, t - 1.2) * 4) * (t > 1.2)
            bw2, bh2 = bw * pulso, 116 * pulso; cx = W / 2; cy = y + 90
            cor = T["acc"] if T["acc"] != (11, 11, 12) else (11, 11, 12)
            d.rounded_rectangle([cx - bw2 / 2, cy - bh2 / 2, cx + bw2 / 2, cy + bh2 / 2], 58, fill=(*cor, int(255 * pb)))
            d.text((cx - self.fb.getlength(bt) / 2, cy - 30), bt, font=self.fb, fill=(*T["btn_txt"], int(255 * pb)))
            if self.c.get("footer"):
                ft = self.c["footer"]
                d.text(((W - self.ff.getlength(ft)) / 2, cy + 100), ft, font=self.ff, fill=(*T["sub"], int(255 * pb)))
        return Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")


TIPOS = {"hook": CenaTexto, "statement": CenaTexto, "texto": CenaTexto, "frase": CenaFrase, "video": CenaVideo,
         "chat": CenaChat, "list": CenaLista, "lista": CenaLista, "cta": CenaCTA}


# ---------------------------------------------------------------- áudio
def dur_audio(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                         capture_output=True, text=True).stdout
    return float(out.strip())


def wav(path, st):
    import wave
    x = (np.clip(st, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(musica.SR); w.writeframes(x.tobytes())


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True)


def medir(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "loudnorm=I=-16:TP=-2:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(r[r.rfind("{"):r.rfind("}") + 1])
    return float(j["input_i"]), float(j["input_tp"])


# ---------------------------------------------------------------- principal
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec"); ap.add_argument("--voz"); ap.add_argument("--out", default="reel.mp4")
    ap.add_argument("--stills", help="pasta para salvar um quadro do meio de cada cena (conferência)")
    ap.add_argument("--voz-inicio", type=float, default=0.25)
    a = ap.parse_args()
    spec = json.load(open(a.spec)); pasta = os.path.dirname(os.path.abspath(a.spec))
    tema = TEMAS.get(spec.get("tema") or spec.get("theme") or "noite", TEMAS["noite"])
    base = fundo(tema)
    cenas = [TIPOS[c.get("type", "statement")](c, tema, base, pasta) for c in spec["scenes"]]

    # com voz: estica as cenas para caber a fala inteira + respiro no CTA
    if a.voz:
        dv = dur_audio(a.voz) + a.voz_inicio + 1.3
        total = sum(c.dur for c in cenas)
        if dv > total:
            extra = dv - total; flex = [c for c in cenas if not isinstance(c, CenaVideo)] or cenas
            for c in flex:
                c.dur += extra / len(flex)
    total = sum(c.dur for c in cenas); nfr = int(round(total * FPS))

    tmp = tempfile.mkdtemp(prefix="reel_")
    video_mudo = os.path.join(tmp, "v.mp4")
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                            "-pix_fmt", "yuv420p", video_mudo], stdin=subprocess.PIPE)
    eventos, inicio, anterior = [], 0.0, None
    if a.stills:
        os.makedirs(a.stills, exist_ok=True)
    fr = 0
    for k, c in enumerate(cenas):
        n = int(round((inicio + c.dur) * FPS)) - fr
        if k > 0:
            eventos.append((inicio, "whoosh"))
        eventos += [(inicio + t, tp) for t, tp in c.eventos]
        for i in range(n):
            t = i / FPS
            img = c.frame(t)
            if anterior is not None and t < TRANS:  # transição: entra subindo + funde
                p = ease(t / TRANS)
                desloc = int((1 - p) * 90)
                novo = Image.new("RGB", (W, H)); novo.paste(img, (0, desloc))
                img = Image.blend(anterior, novo, p)
            if a.stills and i == n // 2:
                img.save(os.path.join(a.stills, f"cena_{k + 1:02d}.jpg"), quality=85)
            enc.stdin.write(img.tobytes()); fr += 1
            ultimo = img
        anterior = ultimo; c.fechar(); inicio += c.dur
    enc.stdin.close(); enc.wait()

    # áudio
    mus = spec.get("music", {}) or {}
    estilo = mus.get("style", "lofi"); seed = int(mus.get("seed", 1))
    trilha, bpm = musica.trilha(estilo, seed, total)
    sfx = musica.efeitos(eventos, total)
    print(f"[musica] estilo={estilo} bpm={bpm:.0f}")
    wav(os.path.join(tmp, "trilha.wav"), trilha); wav(os.path.join(tmp, "sfx.wav"), sfx)
    aud = os.path.join(tmp, "mix.wav")
    D = f"{total:.3f}"
    if a.voz:
        ms = int(a.voz_inicio * 1000)
        ff("-i", a.voz, "-af", f"loudnorm=I=-16:TP=-3,aresample=48000,adelay={ms}|{ms},apad=whole_dur={D},atrim=0:{D}",
           "-ac", "2", os.path.join(tmp, "voz.wav"))
        ff("-i", os.path.join(tmp, "trilha.wav"), "-i", os.path.join(tmp, "voz.wav"), "-i", os.path.join(tmp, "sfx.wav"),
           "-filter_complex",
           "[0]volume=0.9[m];[1]asplit[v1][v2];[m][v1]sidechaincompress=threshold=0.05:ratio=3:attack=20:release=300[md];"
           f"[md][v2][2]amix=inputs=3:normalize=0:weights=0.55 1 0.8,atrim=0:{D}",
           os.path.join(tmp, "pre.wav"))
    else:
        ff("-i", os.path.join(tmp, "trilha.wav"), "-i", os.path.join(tmp, "sfx.wav"), "-filter_complex",
           f"[0][1]amix=inputs=2:normalize=0:weights=1 0.8,atrim=0:{D}", os.path.join(tmp, "pre.wav"))
    ff("-i", os.path.join(tmp, "pre.wav"), "-af", f"alimiter=limit=0.8:level=false,loudnorm=I=-16:TP=-2:LRA=20,apad=whole_dur={D},atrim=0:{D}",
       "-ar", "48000", aud)
    ff("-i", video_mudo, "-i", aud, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out)
    lufs, tp = medir(a.out)
    vs = dur_audio(a.out)
    print(json.dumps({"out": a.out, "video_seconds": round(total, 2), "file_seconds": round(vs, 2),
                      "lufs": round(lufs, 1), "true_peak": round(tp, 1), "cenas": len(cenas),
                      "voz": bool(a.voz)}, ensure_ascii=False))
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
