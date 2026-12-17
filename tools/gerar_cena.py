"""Gera cena.png (pixel art 240x135) usada como fundo da página.

Uso: python3 tools/gerar_cena.py
Requer Pillow. Determinístico (seed fixa): rodar de novo gera o mesmo arquivo.
"""
import math
import random
from pathlib import Path

from PIL import Image

W, H = 240, 135
HORIZONTE = 80
SOL = (194, 68, 21)  # cx, cy, raio

# Estrelas que piscam: não entram no PNG, são desenhadas no SVG por cima (index.html).
ESTRELAS_ANIMADAS = [(20, 8), (64, 14), (101, 5), (183, 10), (226, 20), (132, 22)]

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]

CEU = ['#1a1033', '#22154a', '#2e1958', '#421d66', '#5e236f', '#7f2b73',
       '#a33670', '#c6476b', '#e05f62', '#f2805a', '#f9a259', '#fdc36a']
MAR = ['#3e57a3', '#35498f', '#2c3c7b', '#243168', '#1d2858']
AREIA = ['#f6cd86', '#efbd73', '#e5ab62', '#d89a56']

rng = random.Random(1812)
img = Image.new('RGB', (W, H))
px = img.load()


def hexrgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def put(x, y, cor):
    if 0 <= x < W and 0 <= y < H:
        px[x, y] = hexrgb(cor) if isinstance(cor, str) else cor


def gradiente(x, y, t, cores):
    """t em [0,1] -> cor da paleta com dithering ordenado entre vizinhas."""
    pos = t * (len(cores) - 1)
    i = min(int(pos), len(cores) - 2)
    frac = pos - i
    limiar = (BAYER[y % 4][x % 4] + 0.5) / 16
    return cores[i + 1] if frac > limiar else cores[i]


def ellipse(cx, cy, rx, ry, cor, so_acima=None):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                if so_acima is None or y < so_acima:
                    put(x, y, cor)


# --- céu ---
for y in range(HORIZONTE):
    for x in range(W):
        put(x, y, gradiente(x, y, y / (HORIZONTE - 1), CEU))

# estrelas fixas (só na parte escura)
for _ in range(70):
    x, y = rng.randrange(W), rng.randrange(34)
    if (x, y) not in ESTRELAS_ANIMADAS:
        put(x, y, '#fff5e1' if rng.random() < 0.35 else '#9d86d0')
for x, y in [(44, 6), (160, 12), (205, 4)]:  # estrelas em cruz
    for dx, dy in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]:
        put(x + dx, y + dy, '#fff5e1' if (dx, dy) == (0, 0) else '#c9b8f0')

# --- sol: halo pontilhado, disco em degradê e cortes horizontais estilo retrô ---
cx, cy, r = SOL
for y in range(cy - r - 6, HORIZONTE):
    for x in range(cx - r - 6, cx + r + 7):
        d = math.hypot(x - cx, y - cy)
        if r < d <= r + 3 and (x + y) % 2 == 0:
            put(x, y, '#fbb45f')
        elif r + 3 < d <= r + 6 and (x % 2 == 0 and y % 2 == 0):
            put(x, y, '#f9a259')
cortes = {cy + 3: 1, cy + 7: 1, cy + 10: 2}
pulados = set()
for y0, alt in cortes.items():
    pulados.update(range(y0, y0 + alt))
for y in range(cy - r, HORIZONTE):
    if y in pulados:
        continue
    t = (y - (cy - r)) / (2 * r)
    cor = gradiente(0, y, min(1, t * 1.4), ['#fff3a8', '#ffe07a', '#ffc35e', '#ff9e4a'])
    for x in range(cx - r, cx + r + 1):
        if math.hypot(x - cx, y - cy) <= r:
            put(x, y, cor)


# --- nuvens (base, luz em cima, sombra embaixo) ---
def nuvem(x0, y0, larg, alt, base, luz, sombra):
    bolhas = [(x0 + i * larg / 5, y0 - rng.uniform(0, alt * 0.6), larg / 4.5, alt * 0.7)
              for i in range(6)]
    pontos = set()
    for bx, by, rx, ry in bolhas:
        for y in range(int(by - ry), int(y0 + 2)):
            for x in range(int(bx - rx), int(bx + rx) + 1):
                if ((x - bx) / rx) ** 2 + ((y - by) / ry) ** 2 <= 1 or (y >= y0 and x0 - 2 <= x <= x0 + larg + 2):
                    pontos.add((x, y))
    for x, y in pontos:
        acima = (x, y - 1) not in pontos
        abaixo = (x, y + 2) not in pontos
        put(x, y, luz if acima else sombra if abaixo else base)


nuvem(18, 30, 44, 7, '#a3456f', '#d9708a', '#7d3170')
nuvem(88, 44, 34, 5, '#c8586e', '#f08a84', '#9b3e6e')
nuvem(186, 36, 40, 6, '#b04d70', '#e57e87', '#863571')
# faixas finas cruzando o sol
for x0, y0, comp in [(162, 60, 30), (204, 64, 24), (170, 72, 40)]:
    for x in range(x0, x0 + comp):
        put(x, y0, '#e8736a')
        if x0 + 2 < x < x0 + comp - 3:
            put(x, y0 + 1, '#c9566a')

# pássaros
for bx, by in [(62, 40), (70, 36), (76, 42), (150, 50)]:
    for dx, dy in [(-2, -1), (-1, 0), (0, 0), (1, 0), (2, -1)]:
        put(bx + dx, by + dy, '#2a1640')

# --- ilha distante à esquerda ---
for x in range(0, 70):
    h = int(6 + 4 * math.sin(x / 9) + 2 * math.sin(x / 3.3))
    h = max(0, h - max(0, x - 50) // 2)
    for y in range(HORIZONTE - h, HORIZONTE):
        put(x, y, '#4a2258' if y > HORIZONTE - h + 1 else '#6b2d66')
for tx in (14, 30):  # coqueirinhos silhueta
    for y in range(HORIZONTE - 16, HORIZONTE - 8):
        put(tx, y, '#4a2258')
    for dx, dy in [(-3, 1), (-2, 0), (-1, 0), (1, 0), (2, 0), (3, 1), (-4, 2), (4, 2), (0, -1)]:
        put(tx + dx, HORIZONTE - 16 + dy, '#4a2258')

# --- mar ---
FUNDO_MAR = 112
for y in range(HORIZONTE, FUNDO_MAR):
    for x in range(W):
        put(x, y, gradiente(x, y, (y - HORIZONTE) / (FUNDO_MAR - HORIZONTE), MAR))
put_linha = lambda x, y, n, cor: [put(x + i, y, cor) for i in range(n)]
put_linha(0, HORIZONTE, W, '#6a74c4')
for _ in range(140):  # ondinhas
    y = rng.randrange(HORIZONTE + 2, FUNDO_MAR)
    x = rng.randrange(W)
    n = rng.randint(2, 3 + (y - HORIZONTE) // 5)
    put_linha(x, y, n, '#5d6fc0' if rng.random() < 0.6 else '#16204a')
# reflexo do sol
for y in range(HORIZONTE + 1, FUNDO_MAR):
    k = (y - HORIZONTE) / (FUNDO_MAR - HORIZONTE)
    meia = int(r * (1 - k * 0.55))
    x = cx - meia
    while x < cx + meia:
        n = rng.randint(2, 7)
        if rng.random() < 0.62 - k * 0.3:
            put_linha(x, y, min(n, cx + meia - x), '#ffd27a' if k < 0.35 else '#ff9e5a' if k < 0.7 else '#e0675e')
        x += n + rng.randint(1, 3)

# veleiro
vx, vy = 130, HORIZONTE - 1
for i in range(10):
    put(vx - 5 + i, vy, '#2a1640')
for i in range(8):
    put(vx - 4 + i, vy - 1, '#2a1640')
for i in range(9):
    for j in range(i // 2 + 1):
        put(vx - j, vy - 3 - (8 - i), '#ffe9d6' if j < i // 2 else '#f2b5a5')
for i in range(9):
    put(vx + 1, vy - 2 - i, '#2a1640')

# --- areia e espuma ---
def linha_costa(x):
    return int(FUNDO_MAR - 1 + 2.5 * math.sin(x / 13) + 1.5 * math.sin(x / 5.7 + 1))


for x in range(W):
    c = linha_costa(x)
    for y in range(c, H):
        t = (y - c) / max(1, H - c)
        put(x, y, gradiente(x, y, t, AREIA))
    put(x, c - 1, '#e8f0ff')
    if (x // 3) % 2 == 0:
        put(x, c - 2, '#b9c8f0')
    put(x, c, '#c58d58')
    put(x, c + 1, '#d39d62' if x % 2 else '#c58d58')
for _ in range(220):  # textura
    x, y = rng.randrange(W), rng.randrange(FUNDO_MAR + 4, H)
    if y > linha_costa(x) + 2:
        put(x, y, '#c98b4f' if rng.random() < 0.6 else '#fff0c8')
for sx, sy in [(84, 128), (178, 124), (222, 131)]:  # conchas
    for dx, dy, cor in [(0, 0, '#ffe3e0'), (1, 0, '#ffb8b0'), (-1, 0, '#ffb8b0'), (0, -1, '#ffe3e0'), (0, 1, '#d9887e')]:
        put(sx + dx, sy + dy, cor)

# --- guarda-sol e toalha ---
ux, uy = 112, 103
ellipse(ux + 6, 127, 18, 3, '#d39d62')  # sombra
for y in range(uy, 128):
    put(ux, y, '#fff5e1')
    put(ux + 1, y, '#c9b8a0')
for y in range(uy - 14, uy + 1):
    for x in range(ux - 18, ux + 19):
        dx, dy = x - ux, uy - y
        if dx * dx / 18 ** 2 + dy * dy / 14 ** 2 <= 1:
            ang = math.atan2(dy, dx)
            faixa = int((ang / math.pi) * 6) % 2
            cor = '#ff5a5a' if faixa else '#fff5e1'
            if dy <= 1:
                cor = '#c53b4f' if faixa else '#e0d2bd'
            put(x, y, cor)
put(ux, uy - 15, '#fff5e1')
for y in range(118, 126):  # toalha
    for x in range(124, 146):
        put(x, y, '#3fb6c9' if (x // 3) % 2 else '#fff5e1')
for x in range(124, 146):
    put(x, 126, '#c58d58')

# --- coqueiro ---
base, topo = (34, 133), (56, 58)
ctrl = (24, 90)
pts = []
for i in range(80):
    t = i / 79
    x = (1 - t) ** 2 * base[0] + 2 * (1 - t) * t * ctrl[0] + t ** 2 * topo[0]
    y = (1 - t) ** 2 * base[1] + 2 * (1 - t) * t * ctrl[1] + t ** 2 * topo[1]
    pts.append((x, y, t))
for x, y, t in pts:
    larg = int(round(4 - 1.5 * t))
    for i in range(-larg, larg + 1):
        cor = '#a06a3c' if i == -larg else '#5a331c' if i == larg else '#7a4a2a'
        if int(y) % 5 == 0:
            cor = '#5a331c'
        put(int(x) + i, int(y), cor)
tx, ty = topo


def folha(ang, comp, curva):
    for i in range(comp):
        t = i / comp
        x = tx + math.cos(ang) * i
        y = ty - math.sin(ang) * i + curva * (t ** 2) * comp
        esp = max(1, int(3 * (1 - t)))
        for e in range(-esp, esp + 1):
            put(int(x), int(y) + e, '#3a9a58' if e < 0 else '#1f5e3a')
        if i % 3 == 0 and i > 2:  # folíolos
            for k in range(1, int(4 * (1 - t)) + 2):
                put(int(x) + (1 if math.cos(ang) > 0 else -1) * k // 2, int(y) + esp + k, '#1f5e3a')


for ang, comp, curva in [(0.25, 30, 0.55), (-0.1, 26, 0.5), (0.9, 22, 0.35), (2.95, 30, 0.55),
                         (3.3, 24, 0.5), (2.2, 22, 0.35), (1.55, 14, 0.3)]:
    folha(ang, comp, curva)
for dx, dy in [(-3, 3), (2, 4), (-1, 5)]:  # cocos
    ellipse(tx + dx, ty + dy, 2, 2, '#4a2a16')
    put(tx + dx - 1, ty + dy - 1, '#7a4a2a')

out = Path(__file__).resolve().parent.parent / 'assets' / 'img' / 'cena.png'
img.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(out, optimize=True)
print(out, out.stat().st_size, 'bytes')
