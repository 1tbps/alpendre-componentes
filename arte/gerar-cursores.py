#!/usr/bin/env python3
"""Gera os cursores do Alpendre: 3 estilos (Porta, Telhado e Arco), cada um em 3 cores (Clara, Latão e Noite).

Uso (na raiz do alpendre-componentes):
  python3 arte/gerar-cursores.py linux              refaz os temas em packages/alpendre-cursores
  python3 arte/gerar-cursores.py windows <pasta>    esquemas .cur/.ani e instalar.inf, para Windows 10 e 11
  python3 arte/gerar-cursores.py svg <pasta>        só os desenhos

Precisa de python3-pil e, para transformar os desenhos em imagem, de node com playwright (Chromium).
Os estilos combinam com os temas de pastas. Regra das cores: o cursor não pode sumir em cima das pastas
do mesmo tema. O Telhado usa só duas cores, com as telhas riscadas no traço.
"""
import base64
import math
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from PIL import Image, ImageChops

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONES = f"{R}/packages/alpendre-cursores/raiz/usr/share/icons"

# --- desenhos: grade de 64x64; "p" é a versão simplificada, para 24 pixels ---
SETA = ('M11 7V49L21.500 39.500L29 56L37 52.500L29.500 36.500H43Z', 3)
DUPLA = [('M16 32H48', 6), ('M18 20L6 32L18 44Z', 3), ('M46 20L58 32L46 44Z', 3)]
def dedos(alt):
    return [(f'M{x} {y}V42', 9) for x, y in zip((26, 35, 44, 52.5), alt)]
PALMA = ('M22 38H56V44Q55 54 48 55H32Q27 54 22 46Z', 2)
POLEGAR = ('M12.500 37L23 48', 9)

# corpo: [(caminho, espessura)], ponto: onde o cursor clica
C = {
 'seta':         dict(corpo=[SETA], ponto=(10, 6)),
 'mao':          dict(corpo=dedos((10, 26, 28, 31))+[POLEGAR, PALMA], punho=1, vincos=(30.5, 39.5, 48.5), ponto=(26, 6)),
 'trabalhando':  dict(corpo=[SETA], giro=(49, 18, 9), ponto=(10, 6)),
 'espera':       dict(corpo=[], giro=(32, 32, 19), ponto=(32, 32)),
 'texto':        dict(corpo=[('M32 14V50', 4.5), ('M23 11Q30 11 32 15Q34 11 41 11', 4.5), ('M23 53Q30 53 32 49Q34 53 41 53', 4.5)], ponto=(32, 32), fino=1),
 'mover':        dict(corpo=[('M32 14V50M14 32H50', 5), ('M25.500 13L32 6L38.500 13Z', 2.5), ('M25.500 51L32 58L38.500 51Z', 2.5), ('M13 25.500L6 32L13 38.500Z', 2.5), ('M51 25.500L58 32L51 38.500Z', 2.5)], pino=(32, 32), ponto=(32, 32)),
 'agarrar':      dict(corpo=dedos((17, 12, 14, 20))+[('M11.500 33L23 47', 9), PALMA], punho=1, vincos=(30.5, 39.5, 48.5), ponto=(35, 32)),
 'segurar':      dict(corpo=dedos((30, 27, 28, 31))+[('M17 42L24 47', 9), PALMA], punho=1, vincos=(30.5, 39.5, 48.5), ponto=(35, 36)),
 'largura':      dict(corpo=DUPLA, ponto=(32, 32)),
 'diagonal':     dict(corpo=DUPLA, gira=45, ponto=(32, 32)),
 'precisao':     dict(corpo=[('M32 8V25M32 39V56M8 32H25M39 32H56', 4.5)], pino=(32, 32), ponto=(32, 32), fino=1),
 'proibido':     dict(corpo=[], proibido=1, ponto=(32, 32)),
 'ajuda':        dict(corpo=[SETA], ajuda=1, ponto=(10, 6)),
 'altura':       dict(corpo=DUPLA, gira=90, ponto=(32, 32)),
 'diagonal-2':   dict(corpo=DUPLA, gira=-45, ponto=(32, 32)),
 'coluna':       dict(corpo=DUPLA+[('M32 12V52', 6)], ponto=(32, 32)),
 'linha':        dict(corpo=DUPLA+[('M32 12V52', 6)], gira=90, ponto=(32, 32)),
 'acima':        dict(corpo=[('M32 20V54', 9), ('M17 26L32 8L47 26Z', 3)], ponto=(32, 7)),
 'caneta':       dict(corpo=[('M10 54L14 40L43 11L53 21L24 50Z', 3)], caneta=1, ponto=(9, 55)),
 'texto-vertical': dict(corpo=[('M32 14V50', 4.5), ('M23 11Q30 11 32 15Q34 11 41 11', 4.5), ('M23 53Q30 53 32 49Q34 53 41 53', 4.5)], gira=90, ponto=(32, 32), fino=1),
 'celula':       dict(corpo=[('M32 12V52M12 32H52', 8)], ponto=(32, 32)),
 'copiar':       dict(corpo=[SETA], sinal=[('M50 9V27M41 18H59', 5)], ponto=(10, 6)),
 'atalho':       dict(corpo=[SETA], sinal=[('M43 27Q43 15 53 15', 5), ('M51 8L59 15L51 22Z', 2)], ponto=(10, 6)),
 'menu':         dict(corpo=[SETA], sinal=[('M42 9H58M42 18H58M42 27H58', 4.5)], ponto=(10, 6)),
 'nao-soltar':   dict(corpo=[SETA], proibido=(49, 18, .5), ponto=(10, 6)),
 'zoom-mais':    dict(corpo=[], lupa='M26 18V34M18 26H34', ponto=(26, 26)),
 'zoom-menos':   dict(corpo=[], lupa='M18 26H34', ponto=(26, 26)),
}
E = {
 'porta':   dict(a='#5bb8f8', b='#2673bb', borda='#132c44', halo='#ffffff', punho=('#c98d58', '#80512c'), acento='#ffd766', acentob='#4a3210', o=3, h=1.5),
 'telhado': dict(a='#fffaf0', b='#f3ddb6', borda='#8a351f', halo='#ffffff', punho=('#4aa0e6', '#2a72b5'), acento='#e07a4a', acentob='#8a351f', o=3, h=1.3),
 'arco':    dict(a='#62bbf7', b='#2272ba', borda='#ffffff', halo='#123c63', punho=('#1d5e9d', '#174c80'), acento='#f6cf6a', acentob='#ffffff', o=3, h=1.1),
}
# cores dos detalhes de cada estilo
for _e, _d in dict(
 porta=dict(tabua='#1b5287', luz='#b5e2ff', vinco='#132c44', fundo='#2f86cf', giro='#e0a93a', bola='#ffd766', bolab='#4a3210', macaneta='#ffd766', sinal='#ffd766', sinalb='#4a3210'),
 telhado=dict(telha='#d86f40', telhab='#8a351f', cauda='#3f97de', vinco='#8a351f', fundo='#fff3dc', giro='#d2622f', sinal='#3f97de', sinalb='#174c80'),
 arco=dict(luz='#ffffff', vinco='#174c80', fundo='#cfe6f8', giro='#2272ba', bola='#ffd766', bolab='#174c80', macaneta='#ffd766', sinal='#ffd766', sinalb='#174c80')).items():
    E[_e].update(_d)
# as 3 cores: só o que muda em relação à base do estilo
CLARA = dict(a='#ffffff', b='#e3eaf1', halo='#ffffff', h=1.5)
NOITE = dict(a='#33485e', b='#121d29', borda='#ffffff', halo='#0b131c', h=1.2, vinco='#ffffff')
CORES = {
 'clara': {
  'porta':   dict(CLARA, tabua='#9fb2c4', luz='#ffffff', fundo='#ffffff'),
  'telhado': dict(CLARA, borda='#123a63', telha='#3f97de', telhab='#123a63', cauda='#e07a4a', vinco='#123a63', punho=('#e07a4a', '#c4582c'), acento='#3f97de', acentob='#123a63', fundo='#ffffff', giro='#2f86cf'),
  'arco':    dict(CLARA, borda='#174c80', vinco='#174c80', luz='#ffffff', acentob='#174c80', fundo='#ffffff'),
 },
 'latao': {
  'porta':   dict(a='#ffe08a', b='#e09a1c', borda='#3a2508', tabua='#a86a12', luz='#fff6d2', vinco='#3a2508', macaneta='#3f97de', bola='#3f97de', bolab='#3a2508', fundo='#fff0c2', giro='#e0a93a', acento='#3f97de', acentob='#3a2508', sinal='#5bb8f8', sinalb='#132c44'),
  'telhado': dict(a='#ffdf80', b='#f0ac2c', borda='#4a2008', telha='#3f97de', telhab='#123a63', cauda='#3f97de', vinco='#4a2008', punho=('#4aa0e6', '#2a72b5'), acento='#3f97de', acentob='#4a2008', fundo='#fff0c2', giro='#e0951c'),
  'arco':    dict(a='#ffdc78', b='#f2ab2e', borda='#ffffff', halo='#4a3210', vinco='#8a5a0c', macaneta='#174c80', bola='#174c80', acento='#174c80', fundo='#ffefc4', giro='#f0a830'),
 },
 'noite': {
  'porta':   dict(NOITE, tabua='#0a1219', luz='#8fa9c2', fundo='#33485e'),
  'telhado': dict(NOITE, telha='#e07a4a', telhab='#121d29', cauda='#3f97de', punho=('#e07a4a', '#c4582c'), acento='#e07a4a', acentob='#ffffff', fundo='#33485e', giro='#f08a55'),
  'arco':    dict(NOITE, fundo='#33485e', giro='#62bbf7', luz='#8fa9c2'),
 },
}
# Telhado com só duas cores, sem o barrado na cauda
_T = dict(CLARA, cauda=None, fundo='#ffffff', acento='#ffffff')
CORES['clara']['telhado'] = dict(_T, borda='#6b2413', vinco='#6b2413', telha='#ffffff', telhab='#b4532f', ponta='#f3ddd0', punho=('#ffffff', '#e3eaf1'), acentob='#6b2413', giro='#c9602f', sinal='#ffffff', sinalb='#6b2413')
CORES['latao']['telhado'] = dict(CORES['latao']['telhado'], cauda=None, telha='#ffd163', telhab='#a8661a', ponta='#f7b93e', punho=('#ffdf80', '#f0ac2c'), acento='#ffdf80', sinal='#ffdf80', sinalb='#4a2008')
CORES['noite']['telhado'] = dict(CORES['noite']['telhado'], cauda=None, telha='#33485e', telhab='#a9bccd', ponta='#4b6279', punho=('#33485e', '#121d29'), acento='#33485e', giro='#a9bccd', sinal='#33485e', sinalb='#ffffff')
def tr(ps, cor, mais):
    return ''.join(f'<path d="{d}" fill="{cor if "Z" in d else "none"}" stroke="{cor}" stroke-width="{w+mais}" stroke-linecap="round" stroke-linejoin="round"/>' for d, w in ps)
def camadas(ps, e, cor, borda=None, o=None):
    o = o or e['o']
    return tr(ps, e['halo'], 2*(o+e['h'])) + tr(ps, borda or e['borda'], 2*o) + tr(ps, cor, 0)

def cursor(nome, est, p, quadro=0, cor=None):
    c, e = C[nome], dict(E[est])
    if cor: e.update(CORES[cor][est])
    if p: e['o'] += .5
    o = 2.4 if c.get('fino') else e['o']
    k = c['corpo']
    defs = f'<linearGradient id="a" gradientUnits="userSpaceOnUse" x1="0" y1="6" x2="0" y2="58"><stop offset="0" stop-color="{e["a"]}"/><stop offset="1" stop-color="{e["b"]}"/></linearGradient>'
    defs += f'<linearGradient id="u" gradientUnits="userSpaceOnUse" x1="0" y1="52" x2="0" y2="61"><stop offset="0" stop-color="{e["punho"][0]}"/><stop offset="1" stop-color="{e["punho"][1]}"/></linearGradient>'
    defs += f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="64" height="64">{tr(k, "#fff", 0)}</mask>'
    b = ''
    pun = [('M31 56.500H49', 5)] if c.get('punho') else []
    if k:
        todos = k + pun
        b += tr(todos, e['halo'], 2*(o+e['h'])) + tr(todos, e['borda'], 2*o) + tr(k, 'url(#a)', 0)
        d = ''
        seta = k == [SETA]
        if est == 'porta' and not p and not c.get('fino'):
            if seta: d += '<path d="M20 8V60M30 8V60" stroke="'+e['tabua']+'" stroke-width="1.700"/><path d="M13.500 14V42M23.500 24V37" stroke="'+e['luz']+'" stroke-width="2" stroke-linecap="round" opacity=".8"/>'
            elif pun: d += ''.join(f'<path d="M{x-2} {y}V{y+9}" stroke="{e["luz"]}" stroke-width="2" stroke-linecap="round" opacity=".8"/>' for x, y in [(26, 11)] if nome == 'mao')
        if est == 'telhado' and seta:
            # ponta de telha, corpo de parede clara e barrado azul na cauda
            if p: d += '<path d="M0 0H64V22H0Z" fill="'+e.get('ponta', e['telha'])+'"/>'
            else:
                for y in (25, 17):
                    for i in range(6):
                        x = 6+i*6+(3 if y == 17 else 0)
                        d += f'<path d="M{x} 0V{y-2}Q{x+3} {y+3} {x+6} {y-2}V0Z" fill="{e["telha"]}" stroke="{e["telhab"]}" stroke-width="1.300"/>'
            if e['cauda']: d += '<path d="M18 53L46 40V64H18Z" fill="'+e['cauda']+'"/>'
        if est == 'telhado' and not seta and not pun and not c.get('fino') and k[:3] == DUPLA or nome == 'mover' and est == 'telhado':
            if not c.get('pino'): d += '<path d="M0 0H20V64H0ZM44 0H64V64H44Z" fill="'+e['telha']+'"/>'
            else: d += '<path d="M0 0H15V64H0ZM49 0H64V64H49ZM0 0H64V15H0ZM0 49H64V64H0Z" fill="'+e['telha']+'"/>'
        if est == 'arco' and seta and not p:
            d += '<path d="M13 12V44" stroke="'+e['luz']+'" stroke-width="2" stroke-linecap="round" opacity=".45"/>'
        b += f'<g mask="url(#m)">{d}</g>'
        if pun:
            b += tr(pun, 'url(#u)', 0)
            v = ''.join(f'M{x} {34 if nome != "segurar" else 32}V43' for x in c['vincos'])
            b += f'<path d="{v}" stroke="{e["vinco"]}" stroke-width="{2.6 if p else 2}" stroke-linecap="round"/>'
            if est == 'porta': b += '<circle cx="40" cy="56.500" r="2" fill="#ffd766"/>'
        if seta and est != 'telhado':
            # maçaneta
            b += f'<circle cx="21" cy="31" r="{4.2 if p else 3.6}" fill="{e["macaneta"]}" stroke="{e["bolab"]}" stroke-width="{1.8 if est == "porta" else 0}"/>'
    if 'pino' in c:
        x, y = c['pino']; r = 2 if c.get('fino') else 4.5
        b += f'<circle cx="{x}" cy="{y}" r="{r}" fill="{e["acento"]}" stroke="{e["acentob"] if est != "arco" else "#174c80"}" stroke-width="1.600"/>'
    if 'giro' in c:
        x, y, r = c['giro']; g = r/19; w = 9*g+1
        anel = [(f'M{x-r} {y}A{r} {r} 0 1 1 {x+r} {y}A{r} {r} 0 1 1 {x-r} {y}', w)]
        ang = quadro*360/24-90
        oo = 3*g+1
        b += tr(anel, e['halo'], 2*(oo+e['h'])) + tr(anel, e['borda'], 2*oo)
        P = lambda t, q=r: (x+q*math.cos(math.radians(t)), y+q*math.sin(math.radians(t)))
        def arc(t0, t1):
            (x0, y0), (x1, y1) = P(t0), P(t1)
            return f'M{x0:.2f} {y0:.2f}A{r} {r} 0 {int(t1-t0 > 180)} 1 {x1:.2f} {y1:.2f}'
        if est == 'porta':      # argola de latão com a bolinha girando
            b += tr(anel, e['fundo'], 0) + tr([(arc(ang-130, ang), w)], e['giro'], 0)
            bx, by = P(ang)
            b += f'<circle cx="{bx:.2f}" cy="{by:.2f}" r="{7*g+1:.2f}" fill="{e["bola"]}" stroke="{e["bolab"]}" stroke-width="{2.5*g+.6:.2f}"/>'
        elif est == 'telhado':  # roda de telhas acendendo uma a uma
            b += tr(anel, e['fundo'], 0)
            n = 8
            for i in range(n):
                t = ang-i*360/n
                b += f'<path d="{arc(t-15, t+15)}" fill="none" stroke="{e["giro"]}" stroke-width="{w}" opacity="{max(.12, 1-i*.14):.2f}"/>'
        else:                   # arco com a maçaneta na frente
            b += tr(anel, e['fundo'], 0) + tr([(arc(ang-150, ang), w)], e['giro'], 0)
            bx, by = P(ang)
            b += f'<circle cx="{bx:.2f}" cy="{by:.2f}" r="{w*.36:.2f}" fill="{e["bola"]}"/>'
    if c.get('proibido'):
        s = [('M13 32A19 19 0 1 1 51 32A19 19 0 1 1 13 32', 7), ('M19 19L45 45', 7)]
        sinal = camadas(s, e, '#e5483b', '#5a1510' if est != 'arco' else None)
        if c['proibido'] != 1:
            x, y, t = c['proibido']
            sinal = f'<g transform="translate({x-32*t} {y-32*t}) scale({t})">{sinal}</g>'
        b += sinal
    if c.get('sinal'):
        b += camadas(c['sinal'], e, e['sinal'], e['sinalb'], 2.4)
    if c.get('caneta'):     # ponta e topo da caneta
        b += f'<path d="M10 54L12 47L17 52Z" fill="{e["borda"]}"/><path d="M38 16L48 26" stroke="{e["borda"]}" stroke-width="2.4"/>'
    if c.get('lupa'):
        lente = [('M10 26A16 16 0 1 1 42 26A16 16 0 1 1 10 26', 5), ('M39 39L53 53', 8)]
        b += camadas(lente, e, 'url(#a)') + '<circle cx="26" cy="26" r="11" fill="#fff" opacity=".85"/>'
        b += f'<path d="{c["lupa"]}" stroke="{e["borda"]}" stroke-width="4.5" stroke-linecap="round"/>'
    if c.get('ajuda'):
        s = [('M43 14.500Q43.500 8 50 8Q57 8 57 14.500Q57 19 50.500 21.500V25', 4.5), ('M50.500 33V33.100', 5.5)]
        b += camadas(s, e, e['sinal'], e['sinalb'], 2.4)
    if c.get('gira'): b = f'<g transform="rotate({c["gira"]} 32 32)">{b}</g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64"><defs>{defs}</defs>{b}</svg>\n'


QUADROS, PAUSA = 24, 50     # quadros por volta e milissegundos de cada um

# --- Windows ---
ROTULO = {'porta': 'Porta', 'telhado': 'Telhado', 'arco': 'Arco', 'clara': 'Clara', 'latao': 'Latão', 'noite': 'Noite'}
# ordem que o Windows espera: (nome no registro, nosso desenho)
PAPEIS = [('Arrow', 'seta'), ('Help', 'ajuda'), ('AppStarting', 'trabalhando'), ('Wait', 'espera'), ('Crosshair', 'precisao'),
          ('IBeam', 'texto'), ('NWPen', 'caneta'), ('No', 'proibido'), ('SizeNS', 'altura'), ('SizeWE', 'largura'),
          ('SizeNWSE', 'diagonal'), ('SizeNESW', 'diagonal-2'), ('SizeAll', 'mover'), ('UpArrow', 'acima'), ('Hand', 'mao')]
TAM_PARADO, TAM_ANIMADO = (32, 48, 64, 96, 128), (32, 48, 64)

def desenhar(itens, t, tmp):
    """Desenha todos os itens no tamanho t, numa folha só, e devolve os recortes."""
    col = 24
    h = f'<style>*{{margin:0;padding:0}}body{{width:{col*t}px;font-size:0;line-height:0}}img{{width:{t}px;height:{t}px;float:left}}</style>'
    h += ''.join(f'<img src="data:image/svg+xml;base64,{base64.b64encode(cursor(n, e, t <= 24, q, c).encode()).decode()}">' for e, c, n, q in itens)
    pag, png = f'{tmp}/f{t}.html', f'{tmp}/f{t}.png'
    open(pag, 'w').write(h)
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:%d,height:%d}});"
          "await p.goto('file://%s');await p.screenshot({path:'%s',omitBackground:true});await b.close()})()") % (col*t, -(-len(itens)//col)*t, pag, png)
    subprocess.run(['node', '-e', js], check=True)
    f = Image.open(png).convert('RGBA')
    return [f.crop((i % col*t, i//col*t, i % col*t+t, i//col*t+t)) for i in range(len(itens))]

def cur(imgs, ponto):
    """Arquivo .cur com uma imagem de 32 bits por tamanho."""
    dados, tab = b'', b''
    pos = 6+16*len(imgs)
    for im in imgs:
        t = im.width
        cor = im.transpose(Image.FLIP_TOP_BOTTOM).tobytes('raw', 'BGRA')
        larg = (t+31)//32*4
        masc = bytearray(larg*t)
        alfa = im.getchannel('A').transpose(Image.FLIP_TOP_BOTTOM).tobytes()
        for i, a in enumerate(alfa):
            if a == 0: masc[i//t*larg+i % t//8] |= 128 >> i % t % 8
        d = struct.pack('<IiiHHIIiiII', 40, t, 2*t, 1, 32, 0, len(cor)+len(masc), 0, 0, 0, 0)+cor+bytes(masc)
        x, y = (min(t-1, round(v*t/64)) for v in ponto)
        tab += struct.pack('<BBBBHHII', t, t, 0, 0, x, y, len(d), pos+len(dados))
        dados += d
    return struct.pack('<HHH', 0, 2, len(imgs))+tab+dados

def ani(quadros):
    """Arquivo .ani: os .cur em sequência, 3/60 de segundo cada."""
    bloco = lambda n, d: n+struct.pack('<I', len(d))+d+b'\0'*(len(d) % 2)
    n = len(quadros)
    corpo = b'ACON'+bloco(b'anih', struct.pack('<9I', 36, n, n, 0, 0, 0, 0, 3, 1))
    return bloco(b'RIFF', corpo+bloco(b'LIST', b'fram'+b''.join(bloco(b'icon', q) for q in quadros)))

def windows(saida):
    os.makedirs(saida, exist_ok=True)
    temas = [(e, c) for c in ('clara', 'latao', 'noite') for e in E]
    itens = [(e, c, n, q) for e, c in temas for _, n in PAPEIS for q in range(QUADROS if 'giro' in C[n] else 1)]
    fixos = [i for i in itens if 'giro' not in C[i[2]]]
    img = {}
    with tempfile.TemporaryDirectory() as tmp:
        for t in TAM_PARADO:
            lista = itens if t in TAM_ANIMADO else fixos
            for i, im in zip(lista, desenhar(lista, t, tmp)): img[i, t] = im
    arquivos, esquemas = [], []
    for e, c in temas:
        nomes = []
        for _, n in PAPEIS:
            gira = 'giro' in C[n]
            nome = f'alpendre-{e}-{c}-{n}.{"ani" if gira else "cur"}'
            if gira: d = ani([cur([img[(e, c, n, q), t] for t in TAM_ANIMADO], C[n]['ponto']) for q in range(QUADROS)])
            else: d = cur([img[(e, c, n, 0), t] for t in TAM_PARADO], C[n]['ponto'])
            open(f'{saida}/{nome}', 'wb').write(d); nomes.append(nome)
        arquivos += nomes
        esquemas.append(f'HKCU,"Control Panel\\Cursors\\Schemes","Alpendre {ROTULO[e]} {ROTULO[c]}",0x00020000,"'+','.join(f'%10%\\Cursors\\Alpendre\\{x}' for x in nomes)+'"')
    inf = ['; Cursores do Alpendre OS', '[Version]', 'Signature="$CHICAGO$"', '', '[DefaultInstall]', 'CopyFiles=Cursores', 'AddReg=Esquemas', '',
           '[DestinationDirs]', 'Cursores=10,"Cursors\\Alpendre"', '', '[SourceDisksNames]', '1="Cursores do Alpendre"', '',
           '[SourceDisksFiles]', *[f'{a}=1' for a in arquivos], '', '[Cursores]', *arquivos, '', '[Esquemas]', *esquemas, '']
    open(f'{saida}/instalar.inf', 'wb').write('\r\n'.join(inf).encode('utf-16'))

# --- Linux (formato Xcursor: KDE, COSMIC, Cinnamon e GNOME) ---
TAMANHOS = (24, 32, 48, 64, 96)
# nosso desenho: nomes que os programas procuram (o primeiro vira arquivo, os outros são atalhos)
NOMES = {
 'seta': 'default left_ptr arrow top_left_arrow dnd-none',
 'mao': 'pointer hand1 hand2 pointing_hand hand e29285e634086352946a0e7090d73106 9d800788f1b08800ae810202380a0822',
 'trabalhando': 'progress left_ptr_watch half-busy 00000000000000020006000e7e9ffc3f 08e8e1c95fe2fc01f976f1e063a24ccd 3ecb610c1bf2410f44200f48c40d3599',
 'espera': 'wait watch',
 'texto': 'text xterm ibeam',
 'texto-vertical': 'vertical-text',
 'mover': 'all-scroll fleur size_all',
 'agarrar': 'grab openhand 5aca4d189052212118709018842178c0',
 'segurar': 'grabbing closedhand move dnd-move 4498f0e0c1937ffe01fd06f973665830 9081237383d90e509aa00f00170e968f fcf21c00b30f7e3f83fe0dfd12e71cff',
 'largura': 'ew-resize e-resize w-resize size_hor sb_h_double_arrow h_double_arrow left_side right_side 028006030e0e7ebffc7f7070c0600140',
 'altura': 'ns-resize n-resize s-resize size_ver sb_v_double_arrow v_double_arrow double_arrow top_side bottom_side 00008160000006810000408080010102',
 'diagonal': 'nwse-resize nw-resize se-resize size_fdiag bd_double_arrow top_left_corner bottom_right_corner c7088f0f3e6c8088236ef8e1e3e70000',
 'diagonal-2': 'nesw-resize ne-resize sw-resize size_bdiag fd_double_arrow top_right_corner bottom_left_corner fcf1c3c7cd4491d801f1e1c78f100000',
 'coluna': 'col-resize split_h 14fef782d02440884392942c11205230',
 'linha': 'row-resize split_v 2870a09082c103050810ffdffffe0204',
 'acima': 'up-arrow up_arrow center_ptr sb_up_arrow',
 'caneta': 'pencil draft',
 'precisao': 'crosshair cross tcross cross_reverse diamond_cross',
 'celula': 'cell plus',
 'proibido': 'not-allowed crossed_circle forbidden circle pirate 03b6e0fcb3499374a867c041f52298f0',
 'nao-soltar': 'no-drop dnd-no-drop',
 'copiar': 'copy dnd-copy 1081e37283d90000800003c07f3ef6bf 6407b0e94181790501fd1e167b474872 b66166c04f8c3109214a4fbd64a50fc8',
 'atalho': 'alias link dnd-link 3085a0e285430894940527032f8b26df 640fb0e74195791501fd1ed57b41487f a2a266d0498c3104214a47bd64ab0fc8',
 'ajuda': 'help question_arrow whats_this left_ptr_help 5c6cd98b3f3ebcb1f9c7f1c204630408 d9ce0ab605698f320427677b458ad60b',
 'menu': 'context-menu',
 'zoom-mais': 'zoom-in',
 'zoom-menos': 'zoom-out',
}

def xcursor(quadros, ponto):
    """quadros: lista de {tamanho: imagem}."""
    pedacos = []
    for t in TAMANHOS:
        for q in quadros:
            r, g, b, a = q[t].split()
            r, g, b = (ImageChops.multiply(x, a) for x in (r, g, b))     # o formato pede cor já multiplicada pela transparência
            x, y = (min(t-1, round(v*t/64)) for v in ponto)
            cab = struct.pack('<9I', 36, 0xfffd0002, t, 1, t, t, x, y, PAUSA if len(quadros) > 1 else 0)
            pedacos.append((t, cab+Image.merge('RGBA', (b, g, r, a)).tobytes()))
    pos, tab = 16+12*len(pedacos), b''
    for t, d in pedacos:
        tab += struct.pack('<3I', 0xfffd0002, t, pos); pos += len(d)
    return struct.pack('<4s3I', b'Xcur', 16, 0x10000, len(pedacos))+tab+b''.join(d for _, d in pedacos)

def linux(saida):
    assert set(NOMES) == set(C)
    temas = [(e, c) for e in E for c in ('clara', 'latao', 'noite')]
    itens = [(e, c, n, q) for e, c in temas for n in NOMES for q in range(QUADROS if 'giro' in C[n] else 1)]
    img = {}
    with tempfile.TemporaryDirectory() as tmp:
        for t in TAMANHOS:
            for i, im in zip(itens, desenhar(itens, t, tmp)): img[i, t] = im
    for e, c in temas:
        nome = f'{ROTULO[e]} {ROTULO[c]}'
        pasta = f'{saida}/Alpendre-Cursores-{e.capitalize()}-{c.capitalize()}'
        shutil.rmtree(pasta, ignore_errors=True); os.makedirs(f'{pasta}/cursors')
        open(f'{pasta}/index.theme', 'w').write(f'[Icon Theme]\nName=Alpendre {nome}\nComment=Cursores do Alpendre OS, estilo {ROTULO[e]}, cor {ROTULO[c]}\nInherits=Adwaita\n')
        for n, nomes in NOMES.items():
            primeiro, *outros = nomes.split()
            quadros = [{t: img[(e, c, n, q), t] for t in TAMANHOS} for q in range(QUADROS if 'giro' in C[n] else 1)]
            open(f'{pasta}/cursors/{primeiro}', 'wb').write(xcursor(quadros, C[n]['ponto']))
            for o in outros: os.symlink(primeiro, f'{pasta}/cursors/{o}')

def svg(saida):
    for c in CORES:
        for est in E:
            q = f'{saida}/{c}/{est}'; os.makedirs(q, exist_ok=True)
            for n in C:
                for p in (0, 1):
                    open(f'{q}/{n}{"-p" if p else ""}.svg', 'w').write(cursor(n, est, p, 0, c))

if __name__ == '__main__':
    if sys.argv[1:] == ['linux']: linux(ICONES)
    elif len(sys.argv) == 3 and sys.argv[1] in ('windows', 'svg'): {'windows': windows, 'svg': svg}[sys.argv[1]](sys.argv[2])
    else: sys.exit(__doc__)
