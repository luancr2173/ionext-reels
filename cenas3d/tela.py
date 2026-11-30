"""Gera a textura da tela do celular (tela de bloqueio com notificação de cliente)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys

W, H = 720, 1520
F = "/usr/share/fonts/opentype/inter/"
f_hora = ImageFont.truetype(F + "Inter-Light.otf", 210)
f_data = ImageFont.truetype(F + "Inter-Medium.otf", 40)
f_app = ImageFont.truetype(F + "Inter-SemiBold.otf", 30)
f_nome = ImageFont.truetype(F + "Inter-Bold.otf", 40)
f_msg = ImageFont.truetype(F + "Inter-Regular.otf", 38)

img = Image.new("RGB", (W, H))
d = ImageDraw.Draw(img)
# fundo: gradiente azul-marinho -> violeta (paleta IONEXT)
for y in range(H):
    t = y / H
    r = int(10 + 30 * t); g = int(14 + 10 * t); b = int(40 + 60 * t)
    d.line([(0, y), (W, y)], fill=(r, g, b))
# brilho suave
glow = Image.new("RGB", (W, H), (0, 0, 0))
ImageDraw.Draw(glow).ellipse([-200, 900, 900, 1900], fill=(70, 50, 140))
img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(160)), 0.35)
d = ImageDraw.Draw(img)

def centro(txt, y, font, fill):
    w = d.textlength(txt, font=font)
    d.text(((W - w) / 2, y), txt, font=font, fill=fill)

centro("segunda-feira, 30 de novembro", 170, f_data, (210, 215, 235))
centro("21:47", 210, f_hora, (245, 246, 252))

# cartão de notificação
x0, y0, x1, y1 = 40, 640, W - 40, 900
card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
cd = ImageDraw.Draw(card)
cd.rounded_rectangle([x0, y0, x1, y1], 42, fill=(235, 238, 248, 235))
img = Image.alpha_composite(img.convert("RGBA"), card).convert("RGB")
d = ImageDraw.Draw(img)
d.rounded_rectangle([x0 + 30, y0 + 30, x0 + 74, y0 + 74], 12, fill=(37, 99, 235))
d.text((x0 + 92, y0 + 34), "MENSAGENS", font=f_app, fill=(90, 96, 120))
d.text((x1 - 110, y0 + 34), "agora", font=f_app, fill=(90, 96, 120))
d.text((x0 + 30, y0 + 98), "Mariana", font=f_nome, fill=(20, 24, 40))
d.text((x0 + 30, y0 + 152), "Oi! Ainda dá pra marcar", font=f_msg, fill=(40, 44, 60))
d.text((x0 + 30, y0 + 198), "uma avaliação amanhã?", font=f_msg, fill=(40, 44, 60))

img.save(sys.argv[1] if len(sys.argv) > 1 else "tela.png")
