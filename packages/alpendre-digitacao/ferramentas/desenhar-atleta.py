#!/usr/bin/env python3
"""Desenha os quadros do atleta da Corrida (data/atleta) a partir do boneco do Fernando.

A cabeça é recortada do desenho dele (ferramentas/atleta-folha.jpg); o corpo é redesenhado aqui, no mesmo
traço e nas mesmas cores, com articulações (quadril, joelho, tornozelo, ombro, cotovelo). Os
ângulos seguem a corrida humana comum, em curvas contínuas e periódicas: qualquer número de quadros
fica uniforme e o laço não dá tranco. Nenhum quadro usa imagem de terceiros.

    python3 ferramentas/desenhar-atleta.py data/atleta [quadros]     (padrão: 60)

correndo-N.png é o quadro; roupa-N.png, só as partes vermelhas em cinza, que o app pinta com a cor de
destaque do KDE. Precisa de numpy, scipy e Pillow (só para quem desenvolve; o app não usa).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.interpolate import CubicSpline, PchipInterpolator

AQUI = os.path.dirname(os.path.abspath(__file__))
FOLHA = os.path.join(AQUI, "atleta-folha.jpg")
S = 4                      # desenha 4x maior e reduz (bordas suaves)
E = 0.5                    # pixels por unidade (a cabeça fica no tamanho original da folha)
LARG, ALT = 380, 412       # tamanho do quadro
OX, CHAO = 335, 806        # x do quadril e y do chão, em unidades
K = E * S
TRACO = 5.2
PRETO = (14, 12, 14)
PELE, PELE_S, PELE_B = (246, 170, 92), (196, 107, 66), (255, 214, 160)
CALCAO, CALCAO_S, CALCAO_B = (52, 53, 55), (36, 37, 41), (84, 87, 92)
LADO, LADO_S = (92, 106, 114), (72, 84, 92)
TENIS, TENIS_S, SOLA = (50, 50, 53), (34, 34, 38), (236, 236, 238)
LONGE = 0.80               # braço e perna do outro lado: mais escuros


def curva(pontos):
    t, v = np.array(pontos, float).T
    return CubicSpline(np.r_[t, 1.0], np.r_[v, v[0]], bc_type="periodic")


# fase 0 = o pé toca o chão; 0,38 = o pé sai do chão. Graus; + = para a frente.
COXA = curva([(0, 36), (.12, 23), (.26, -5), (.38, -29), (.47, -25), (.62, 14), (.76, 54), (.86, 62), (.94, 49)])
JOELHO = curva([(0, 17), (.12, 36), (.25, 30), (.38, 20), (.50, 64), (.62, 108), (.72, 110), (.84, 72), (.94, 26)])
# inclinação do pé em relação ao chão; + = ponta para baixo
PE = PchipInterpolator(*np.array([(-.12, 6), (-.04, -9), (.0, -9), (.07, 0), (.20, 0), (.29, 20), (.38, 52), (.50, 84), (.62, 86),
                                  (.75, 48), (.88, 6), (.96, -9), (1.0, -9), (1.07, 0)], float).T)
COXA_L, CANELA_L = 172, 170


def dir_(g):
    """direção de um osso: 0 = para baixo, + = para a frente (y cresce para baixo)"""
    r = np.radians(g)
    return np.array([np.sin(r), np.cos(r)])


def perna(f, quadril):
    f %= 1.0
    c = float(COXA(f)); j = float(JOELHO(f))
    joelho = quadril + dir_(c) * COXA_L
    torn = joelho + dir_(c - j) * CANELA_L
    return joelho, torn, float(PE(f))


# pé no desenho: tornozelo na origem, x para a ponta, y para baixo
PE_SOLA = np.array([(-40, 47), (-20, 50), (40, 50), (92, 47), (104, 38)], float)


def gira(p, g):
    r = np.radians(g); c, s = np.cos(r), np.sin(r)
    return np.asarray(p, float) @ np.array([[c, s], [-s, c]])


def fundo_do_pe(f):
    _, torn, g = perna(f, np.zeros(2))
    return (torn + gira(PE_SOLA, g))[:, 1].max()


def altura_do_quadril():
    """No apoio, o pé mais baixo encosta no chão; no voo, a curva continua sozinha."""
    fs, hs = [], []
    for k in range(2):
        for f in np.linspace(0.03, 0.35, 9):
            fs.append(((f + k * .5) % 1.0)); hs.append(fundo_do_pe(f))
    o = np.argsort(fs); fs, hs = np.array(fs)[o], np.array(hs)[o]
    sp = CubicSpline(np.r_[fs, fs[0] + 1], np.r_[hs, hs[0]], bc_type="periodic")
    # suaviza (1ª e 2ª harmônicas do passo): o corpo sobe e desce sem solavanco
    t = np.arange(256) / 256
    c = np.fft.rfft(sp(t)); c[7:] = 0
    s = np.fft.irfft(c, 256)
    return lambda f: float(np.interp(f % 1.0, np.r_[t, 1], np.r_[s, s[0]]))


ALTURA = altura_do_quadril()


class Tela:
    """Desenha ao mesmo tempo o quadro e a camada da roupa (só o que está visível)."""

    def __init__(self):
        self.a = Image.new("RGBA", (LARG * S, ALT * S), (0, 0, 0, 0))
        self.r = Image.new("RGBA", (LARG * S, ALT * S), (0, 0, 0, 0))
        self.da, self.dr = ImageDraw.Draw(self.a), ImageDraw.Draw(self.r)

    def cor(self, cor, roupa):
        return tuple(int(v) for v in cor) + (255,), ((roupa,) * 3 + (255,) if roupa else (0, 0, 0, 0))

    def poli(self, p, cor, roupa=None):
        q = [tuple(v) for v in np.asarray(p) * K]
        a, r = self.cor(cor, roupa)
        self.da.polygon(q, fill=a); self.dr.polygon(q, fill=r)

    def linha(self, p, larg, cor, roupa=None):
        q = np.asarray(p) * K; w = larg * K / 2
        a, r = self.cor(cor, roupa)
        for d, c in ((self.da, a), (self.dr, r)):
            d.line([tuple(v) for v in q], fill=c, width=max(1, round(2 * w)), joint="curve")
            for v in (q[0], q[-1]):
                d.ellipse([v[0] - w, v[1] - w, v[0] + w, v[1] + w], fill=c)

    def bola(self, c, raio, cor, roupa=None):
        c = np.asarray(c) * K; w = raio * K
        a, r = self.cor(cor, roupa)
        for d, k in ((self.da, a), (self.dr, r)):
            d.ellipse([c[0] - w, c[1] - w, c[0] + w, c[1] + w], fill=k)

    def forma(self, p, cor, roupa=None):
        """polígono fechado com contorno"""
        p = np.asarray(p)
        self.linha(np.r_[p, p[:2]], 2 * TRACO, PRETO)
        self.poli(p, cor, roupa)

    def colar(self, im, x, y):
        self.a.alpha_composite(im, (x, y))
        apaga = Image.new("RGBA", im.size, (0, 0, 0, 0))
        self.r.paste(apaga, (x, y), im.getchannel("A").point(lambda v: 255 if v > 127 else 0))

    def pronto(self):
        saida = []
        for im in (self.a, self.r):
            v = np.asarray(im).astype(float)
            v[..., :3] *= v[..., 3:] / 255
            v = v.reshape(ALT, S, LARG, S, 4).mean((1, 3))
            al = v[..., 3:]
            v[..., :3] = np.where(al > 0, v[..., :3] * 255 / np.maximum(al, 1e-6), 0)
            saida.append(Image.fromarray(np.clip(v + .5, 0, 255).astype(np.uint8)))
        return saida


def suave(p, n=10, fechado=True):
    """curva suave que passa pelos pontos"""
    p = np.asarray(p, float)
    if fechado:
        p = np.r_[p, p[:1]]
    t = np.r_[0, np.cumsum(np.sqrt(np.hypot(*np.diff(p, axis=0).T)))]
    c = CubicSpline(t, p, bc_type="periodic" if fechado else "natural")
    return c(np.linspace(0, t[-1], n * (len(p) - 1), endpoint=not fechado))


def osso(a, b, frente, tras, t0=0.0, t1=1.0, n=24):
    """contorno de um membro: larguras (t, medida) à frente e atrás do osso a-b"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.hypot(*(b - a)); nrm = np.array([d[1], -d[0]])   # normal para a frente
    t = np.linspace(t0, t1, n)
    wf = PchipInterpolator(*np.array(frente, float).T)(t)
    wt = PchipInterpolator(*np.array(tras, float).T)(t)
    eixo = a + np.outer(t, b - a)
    return np.r_[eixo + nrm * wf[:, None], (eixo - nrm * wt[:, None])[::-1]]


def membro(tela, partes, juntas, tom, luz=0.30):
    """partes: (a, b, frente, tras); juntas: (ponto, raio). Contorno em volta do conjunto."""
    pele, som, bri = [tuple(np.array(c) * tom) for c in (PELE, PELE_S, PELE_B)]
    polis = [osso(*p) for p in partes]
    for p in polis:
        tela.linha(np.r_[p, p[:2]], 2 * TRACO, PRETO)
    for c, r in juntas:
        tela.bola(c, r + TRACO, PRETO)
    for p in polis:
        tela.poli(p, som)
    for c, r in juntas:
        tela.bola(c, r, som)
    for (a, b, f, t), p in zip(partes, polis):   # luz: a faixa da frente
        tela.poli(osso(a, b, f, [(x, w * -luz if x in (0, 1) else w * luz) for x, w in t]), pele)
    for c, r in juntas:
        tela.bola(np.array(c) + (r * .16, -r * .16), r * .80, pele)
    return pele, som, bri


def desenha_perna(tela, quadril, f, tom):
    joelho, torn, g = perna(f, quadril)
    coxa = (quadril, joelho, [(0, 24), (.12, 36), (.35, 44), (.8, 31), (1, 27)], [(0, 24), (.12, 36), (.3, 43), (.75, 31), (1, 25)])
    canela = (joelho, torn, [(0, 26), (.12, 27), (.4, 22), (.8, 14), (1, 14)], [(0, 24), (.12, 27), (.34, 37), (.7, 19), (1, 15)])
    _, som, bri = membro(tela, [coxa, canela], [(joelho, 26), (torn, 15)], tom)
    d = (joelho - quadril) / COXA_L; n = np.array([d[1], -d[0]])
    tela.linha(suave([joelho + n * 15 - d * 16, joelho + n * 19 - d * 6, joelho + n * 18 + d * 3], 6, False), 6, bri)
    e = (torn - joelho) / CANELA_L; m = np.array([e[1], -e[0]])
    tela.linha(suave([joelho + m * 17 + e * 34, joelho + m * 16 + e * 58, joelho + m * 11 + e * 86], 6, False), 5, bri)
    tenis(tela, torn, g, tom)
    # calção
    fr, tr = [(0, 34), (.12, 48), (.35, 53), (.62, 46), (1, 40)], [(0, 34), (.12, 50), (.3, 52), (.62, 45), (1, 40)]
    c0, c1, c2 = [tuple(np.array(c) * (tom if tom == 1 else .72)) for c in (CALCAO, CALCAO_S, CALCAO_B)]
    p = osso(quadril, joelho, fr, tr, 0, .62)
    tela.linha(np.r_[p, p[:2]], 2 * TRACO, PRETO)
    tela.bola(quadril, 32 + TRACO, PRETO); tela.poli(p, c1); tela.bola(quadril, 32, c1)
    tela.poli(osso(quadril, joelho, fr, [(0, 6), (1, 12)], 0, .62), c0)
    if tom == 1:
        eixo = lambda t, w: quadril + (joelho - quadril) * t + n * w
        faixa = suave([eixo(-.10, 4), eixo(.12, 5), eixo(.36, 3), eixo(.605, 1)], 8, False)
        tela.linha(faixa, 17, PRETO); tela.linha(faixa, 10.5, (214, 44, 44), 214)
        tela.linha(suave([eixo(.16, 41), eixo(.36, 41), eixo(.54, 37)], 6, False), 6, c2)
    return faixa if tom == 1 else None


def tenis(tela, torn, g, tom):
    def pt(p):
        return torn + gira(p, g)
    c0, c1, so = [tuple(np.array(c) * tom) for c in (TENIS, TENIS_S, SOLA)]
    verm = tuple(np.array((214, 44, 44)) * tom); rv = int(214 * tom)
    corpo = suave([(-22, -12), (-33, 8), (-40, 34), (-34, 44), (30, 46), (92, 44), (103, 34), (92, 20), (62, 10), (38, -4), (24, -17), (0, -12)], 8)
    sola = suave([(-43, 32), (-43, 48), (-10, 51), (40, 51), (90, 48), (107, 34), (96, 37), (60, 40), (20, 39), (-20, 37)], 8)
    tela.linha(pt(np.r_[sola, sola[:2]]), 2 * TRACO, PRETO)
    tela.forma(pt(corpo), c0)
    tela.poli(pt(suave([(-34, 30), (-20, 24), (30, 32), (96, 34), (90, 42), (20, 44), (-34, 42)], 8)), c1)
    tela.poli(pt(suave([(-29, 2), (-37, 32), (-12, 34), (-18, 14)], 8)), verm, rv)      # calcanhar
    tela.linha(pt(suave([(-24, -2), (-15, 16), (-9, 34)], 6, False)), 4, PRETO)
    for x, y in ((28, 1), (41, 9), (54, 15)):                                           # cadarço
        tela.linha(pt([(x, y), (x - 14, y + 13)]), 8, verm, rv)
    tela.poli(pt(sola), so)
    tela.linha(pt(suave([(-43, 32), (-20, 37), (20, 39), (60, 40), (104, 35)], 8, False)), 4.2, PRETO)


BRACO_L, ANTE_L = 118, 104


def desenha_braco(tela, ombro, balanco, cot, tom):
    cotovelo = ombro + dir_(balanco) * BRACO_L
    pulso = cotovelo + dir_(balanco + cot) * ANTE_L
    d = dir_(balanco + cot); n = np.array([d[1], -d[0]])
    mao = pulso + d * 21
    # punho fechado
    dedos = [mao + d * a + n * b for a, b in ((-20, -20), (-24, 6), (-10, 24), (12, 27), (26, 14), (27, -8), (14, -24), (-6, -26))]
    braco = (ombro, cotovelo, [(0, 36), (.25, 37), (.6, 29), (1, 22)], [(0, 36), (.25, 36), (.6, 28), (1, 23)])
    ante = (cotovelo, pulso, [(0, 23), (.25, 27), (.7, 18), (1, 15)], [(0, 22), (.25, 25), (.7, 18), (1, 15)])
    p = suave(dedos, 8)
    tela.linha(np.r_[p, p[:2]], 2 * TRACO, PRETO)
    pele, som, bri = membro(tela, [braco, ante], [(ombro, 36), (cotovelo, 22), (pulso, 15)], tom)
    tela.poli(p, som)
    tela.poli(suave([mao + d * a + n * b for a, b in ((-20, -6), (-20, 8), (-8, 22), (11, 24), (23, 12), (22, -4), (4, -10))], 8), pele)
    tela.poli([pulso + n * 15 - d * 6, pulso - n * 2 - d * 6, mao - n * 6 - d * 12, mao + n * 14 - d * 12], pele)
    for b in (15, 3, -9):                              # dedos dobrados
        tela.linha([mao + d * 7 + n * b, mao + d * 25 + n * (b - 2)], 3.4, PRETO)
    tela.linha(suave([mao - d * 12 + n * 4, mao + d * 3 + n * 9, mao + d * 7 + n * 21], 6, False), 3.4, PRETO)
    u = dir_(balanco); m = np.array([u[1], -u[0]])
    tela.linha(suave([ombro + m * 22 - u * 14, ombro + m * 27 + u * 4, ombro + m * 26 + u * 26], 6, False), 7, bri)
    tela.linha(suave([cotovelo + n * 15 + d * 14, cotovelo + n * 18 + d * 32, cotovelo + n * 13 + d * 54], 6, False), 5, bri)


def cabeca():
    """recorta a cabeça do 2º quadro da folha (fundo transparente)"""
    im = Image.open(FOLHA).convert("RGB")
    x0, y0, x1, y1 = 480, 45, 595, 145
    r = np.asarray(im.crop((x0, y0, x1, y1))).astype(float)
    # polígono por fora do contorno do queixo e da nuca (o pescoço é desenhado)
    q = [(484, 52), (560, 48), (560, 118), (545, 141), (534, 142), (523, 136), (511.5, 124), (509, 117), (503.5, 117), (497, 118.5), (484, 105)]
    m = Image.new("L", (r.shape[1] * 4, r.shape[0] * 4), 0)
    ImageDraw.Draw(m).polygon([((x - x0) * 4, (y - y0) * 4) for x, y in q], fill=255)
    m = np.asarray(m.resize((r.shape[1], r.shape[0]), Image.BOX)) / 255
    claro = r.min(2)
    lab, _ = nd.label(claro > 150)
    fora = nd.binary_dilation(lab == lab[0, 0], iterations=2)
    al = np.where(fora, np.clip((235 - claro) / 215, 0, 1), 1.0) * m
    rgb = np.where(fora[..., None], np.array(PRETO, float), r)   # borda: traço preto puro, sem halo branco
    im = np.dstack([rgb, al * 255]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(im), (510 - x0, 128 - y0)              # articulação: base da nuca


CABECA, PIVO = cabeca()


def quadro(f):
    """f = fase do ciclo (0 a 1; dois passos)"""
    tela = Tela()
    w = 2 * np.pi
    inclina = 11 + 1.6 * np.cos(2 * w * (f - .10))
    quadril = np.array([OX, CHAO - ALTURA(f)])
    torce = np.cos(w * (f - .86))                       # + = quadril de cá à frente e ombro de cá atrás

    def tr(p):                                          # do tronco para o quadro
        p = np.atleast_2d(np.asarray(p, float)) * (1, -1)
        return quadril + gira(p, inclina)
    ombro_c = tr((2 - 11 * torce, 196))[0]
    ombro_l = tr((52 + 11 * torce, 200))[0]
    q_c, q_l = quadril + (7 * torce, 0), quadril + (16 - 7 * torce, 2)
    bal = lambda t: -14 - 44 * t                        # braço contrário à perna do mesmo lado
    cot = lambda t: 92 - 15 * t
    desenha_braco(tela, ombro_l, bal(-torce) + inclina * .5, cot(-torce), LONGE)
    desenha_perna(tela, q_l, f + .5, LONGE)
    # pescoço
    pesc = tr([(22, 205), (30, 262), (74, 272), (92, 232), (88, 195)])
    tela.forma(pesc, PELE)
    tela.poli(tr([(58, 268), (80, 262), (92, 232), (88, 196), (74, 205)]), PELE_S)
    # camiseta
    b = 3.0 * torce
    corpo = suave([(-40, 26), (-37, 80), (-42 - b, 140), (-34 - b, 196), (-6 - b, 232), (28, 250), (40, 228), (58, 206), (78, 200), (92, 212),
                   (98, 238), (112 + b, 214), (121 + b, 176), (116, 128), (98, 76), (84, 26), (20, 20)], 8)
    tela.forma(tr(corpo), (222, 44, 46), 222)
    tela.poli(tr(suave([(-39, 28), (-36, 80), (-40 - b, 138), (-20, 160), (18, 158), (22, 110), (12, 60), (16, 24)], 8)), LADO)
    tela.poli(tr(suave([(-39, 28), (-36, 80), (-40 - b, 138), (-22, 150), (-12, 100), (-14, 28)], 8)), LADO_S)
    tela.linha(tr(suave([(18, 158), (23, 110), (13, 60), (16, 25)], 8, False)), 5, PRETO)
    tela.poli(tr(suave([(24, 150), (28, 118), (66, 104), (42, 124)], 8)), (176, 28, 34), 172)
    tela.poli(tr(suave([(17, 66), (18, 48), (52, 38), (32, 50)], 8)), (176, 28, 34), 172)
    tela.linha(tr(suave([(110 + b, 200), (113 + b, 172), (108, 134)], 8, False)), 5, (250, 150, 150), 255)
    # quadril (calção) e perna de cá
    cintura = suave([(-45, 33), (20, 26), (87, 31)], 8, False)
    baixo = suave([(87, 31), (88, -4), (62, -40), (0, -52), (-44, -38), (-58, -4), (-45, 33)], 8, False)
    tela.forma(tr(np.r_[cintura, baixo[1:-1]]), CALCAO)
    faixa = desenha_perna(tela, q_c, f, 1)
    dentro = suave([(83, 28), (80, 0), (48, -26), (0, -30), (-38, -22), (-52, 0), (-42, 30)], 8, False)
    tela.poli(tr(np.r_[cintura - (0, 2), dentro[1:-1]]), CALCAO)
    alto = suave([tr((0, 23))[0], faixa[3], faixa[8]], 8, False)
    tela.linha(alto, 17, PRETO); tela.linha(alto, 10.5, (214, 44, 44), 214); tela.linha(faixa, 10.5, (214, 44, 44), 214)
    tela.linha(tr(cintura), 6, PRETO)
    # cabeça: quase não inclina com o tronco (o olhar fica firme)
    g = inclina * .35 + 1.0
    im = CABECA.resize((CABECA.width * S, CABECA.height * S), Image.BICUBIC)
    lado = Image.new("RGBA", (im.width * 2, im.height * 2), (0, 0, 0, 0))
    c = (im.width, im.height)
    lado.paste(im, (c[0] - PIVO[0] * S, c[1] - PIVO[1] * S))
    lado = lado.rotate(-g, Image.BICUBIC, center=c)
    base = tr((38, 262))[0] * K
    x, y = round(base[0] - c[0]), round(base[1] - c[1])
    corte = lado.crop((max(0, -x), max(0, -y), min(lado.width, LARG * S - x), min(lado.height, ALT * S - y)))
    tela.colar(corte, max(0, x), max(0, y))
    desenha_braco(tela, ombro_c, bal(torce) + inclina * .5, cot(torce), 1)
    return tela.pronto()


def main():
    dst = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    os.makedirs(dst, exist_ok=True)
    for v in os.listdir(dst):
        if v == "ancora" or v.startswith(("correndo-", "roupa-")):
            os.remove(os.path.join(dst, v))
    topo = []
    for i in range(n):
        for nome, im in zip(("correndo", "roupa"), quadro(i / n)):
            # 128 cores com transparência: um quarto do tamanho, sem diferença visível
            im.quantize(128 if nome == "correndo" else 32, Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(
                os.path.join(dst, f"{nome}-{i + 1}.png"), optimize=True)
            if nome == "correndo":
                a = np.asarray(im)[..., 3] > 127
                y = np.nonzero(a)[0].min(); topo.append(np.nonzero(a[y:y + 30].any(0))[0].mean())
    with open(os.path.join(dst, "ancora"), "w") as arq:
        arq.write(f"cabeca_x={np.mean(topo):.1f}\nchao_y={CHAO * E + TRACO * E:.0f}\npassos=2\n")
    print(n, "quadros")


if __name__ == "__main__":
    main()
