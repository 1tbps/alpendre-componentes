#!/usr/bin/env python3
# Avatares do Alpendre (contas do KDE): pessoas, esportes, lugares e objetos. Desenhos próprios.
#   python3 arte/gerar-avatares.py <pasta>   gera os SVG; os PNG de 256 px vão em
#   packages/alpendre-kde-tema/raiz/usr/share/plasma/avatars/alpendre/ (manter os nomes: a conta sorteada aponta para o arquivo)
import sys, math
OUT = sys.argv[1]
def lg(i, *cores): 
    n = len(cores) - 1
    return f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">' + ''.join(f'<stop offset="{k/n:.2f}" stop-color="{c}"/>' for k, c in enumerate(cores)) + '</linearGradient>'
def rg(i, a, b, cx=.38, cy=.32, r=.75): return f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></radialGradient>'
def p(d, f, x=''): return f'<path d="{d}" fill="{f}" {x}/>'
def tr(d, cor, w, x=''): return f'<path d="{d}" fill="none" stroke="{cor}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {x}/>'
def c(x, y, r, f, e=''): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" {e}/>'
def el(x, y, a, b, f, e=''): return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{f}" {e}/>'
def rt(x, y, w, h, f, r=0, e=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" {e}/>'
def esp(s): return s + f'<g transform="translate(512 0) scale(-1 1)">{s}</g>'
def g(s, t): return f'<g transform="{t}">{s}</g>'
def salvar(nome, fundo, corpo, defs=''):
    f = rg('fundo', *fundo, .5, .4, .7) if len(fundo) == 2 else lg('fundo', *fundo)
    open(f'{OUT}/{nome}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512"><defs>{f}{defs}</defs>{rt(0, 0, 512, 512, "url(#fundo)")}{corpo}</svg>')

# ---------- PESSOAS: caricatura de olhos grandes ----------
PELE = {'clara': ('#ffd9bd', '#f2ae8a', '#d9835f'), 'media': ('#f0bd8e', '#d9935f', '#b56d40'), 'morena': ('#c98a5c', '#a5663c', '#7f4827'), 'negra': ('#94603f', '#6d4029', '#4b2a1a')}
ROSTO = {
  'oval': 'M256 132C330 132 366 184 364 252C362 330 316 398 256 398S150 330 148 252C146 184 182 132 256 132Z',
  'fino': 'M256 124C322 124 352 176 350 246C350 300 334 340 312 376Q290 412 256 412T200 376C178 340 162 300 162 246C160 176 190 124 256 124Z',
  'largo': 'M256 136C332 136 370 182 368 244C368 296 366 332 344 362Q318 398 256 398T168 362C146 332 144 296 144 244C142 182 180 136 256 136Z',
  'redondo': 'M256 138C336 138 376 192 376 264C376 342 326 396 256 396S136 342 136 264C136 192 176 138 256 138Z'}
def olhos(iris, dx=0, r=33, palp=None, pele=''):
    s = ''
    for x, k in ((208, 1), (304, -1)):
        s += el(x, 246, r, r + 5, '#fff') + c(x + 6 * k + dx, 250, 15, iris) + c(x + 6 * k + dx, 250, 8, '#1f1715') + c(x + 6 * k + dx + 5, 244, 4, '#fff')
        if palp: s += p(f'M{x-r-2} {246-palp}Q{x} {246-palp-8} {x+r+2} {246-palp}V200H{x-r-2}Z', pele)
    return s
BOCA = {
  'riso': lambda: p('M196 318Q256 336 316 318Q310 378 256 378T196 318Z', '#7a1f28') + p('M203 320Q256 337 309 320L305 336Q256 350 207 336Z', '#fff') + p('M222 366Q256 344 290 366Q274 378 256 378T222 366Z', '#ee6a6a'),
  'sorriso': lambda: p('M200 324Q256 344 312 324Q302 364 256 364T200 324Z', '#fff', 'stroke="#8c3a35" stroke-width="5" stroke-linejoin="round"') + tr('M256 337V362M228 334V356M284 334V356', '#e3d6d2', 2.5),
  'calmo': lambda: tr('M212 330Q258 362 304 326', '#8c3a35', 8),
  'torto': lambda: p('M222 332Q272 342 314 314Q312 358 272 360Q236 360 222 332Z', '#7a1f28') + p('M228 334Q272 343 311 319L308 331Q270 350 235 343Z', '#fff'),
  'batom': lambda: p('M198 322Q256 340 314 322Q304 374 256 374T198 322Z', '#7a1f28', 'stroke="#d63f52" stroke-width="9" stroke-linejoin="round"') + p('M208 327Q256 342 304 327L299 340Q256 353 213 340Z', '#fff')}
def nariz(t, som, luz):
    if t == 'bola': return el(256, 290, 22, 17, som) + el(254, 285, 18, 13, luz) 
    if t == 'longo': return p('M246 244Q234 288 230 298Q238 316 256 314T282 298Q278 288 266 244Z', som) + p('M248 246Q238 286 236 296Q242 308 256 307T274 296Q268 280 262 246Z', luz)
    return tr('M242 290Q256 304 270 290', som, 8)
def pessoa(nome, fundo, pele, rosto, iris, tras, frente, sob, boca, nar, roupa, extra='', sobw=11, cil=False, palp=None, bochecha=True, barba=''):
    a, b, s = PELE[pele]
    corpo = tras + p('M218 370H294V440H218Z', b) + p('M218 396Q256 424 294 392V376H218Z', s, 'opacity=".55"') + roupa
    cab = esp(el(146, 262, 25, 33, b) + el(149, 264, 13, 20, s, 'opacity=".55"')) + p(ROSTO[rosto], 'url(#pele)')
    if bochecha: cab += esp(el(182, 304, 25, 16, '#f0665a', 'opacity=".28"'))
    cab += barba
    f = olhos(iris, palp=palp, pele=a)
    if cil: f += esp(tr('M176 232L160 222M181 220L168 207M192 211L184 196', '#2a1c1a', 6))
    f += sob if sob.startswith('<') else esp(tr(sob, SOB, sobw))
    salvar('pessoa-' + nome, fundo, corpo + cab + BOCA[boca]() + nariz(nar, s if nar == 'botao' else b, a) + f + extra + frente, lg('pele', a, b))
def camisa(cor, som, gola='redonda', x=''):
    s = p('M92 512C100 446 160 424 214 414Q256 446 298 414C352 424 412 446 420 512Z', cor)
    if gola == 'redonda': s += tr('M212 414Q256 450 300 414', som, 11)
    if gola == 'v': s += p('M212 412L256 478L300 412L318 418L256 506L194 418Z', som)
    if gola == 'social': s += p('M210 408L256 452L222 480L190 420ZM302 408L256 452L290 480L322 420Z', '#fff') + p('M246 452H266L274 512H238Z', som)
    return s + x
oculos = lambda cor: esp(f'<rect x="166" y="206" width="80" height="78" rx="30" fill="#fff" fill-opacity=".12" stroke="{cor}" stroke-width="9"/>' + tr('M166 234L142 228', cor, 9)) + tr('M246 236Q256 228 266 236', cor, 9)

SOB = '#8f3d17'
pessoa('ruiva', ('#bfe8e2', '#6fbfc0'), 'clara', 'oval', '#3f9a6b',
  p('M256 78C150 78 104 160 112 270C116 340 96 380 84 414Q136 432 176 404H336Q376 432 428 414C416 380 396 340 400 270C408 160 362 78 256 78Z', '#d9571e'),
  p('M140 252C132 150 190 92 262 92C340 92 384 160 372 254Q366 198 322 160Q250 214 168 196Q146 214 140 252Z', '#f07a2c') + tr('M190 132Q240 104 300 120', '#ffa75e', 9, 'opacity=".8"'),
  'M178 196Q204 178 234 192', 'riso', 'botao', camisa('#3f7fc4', '#2c5f9a'), esp(c(172, 300, 3, '#c96a45') + c(186, 310, 3, '#c96a45') + c(198, 298, 3, '#c96a45')), cil=True)
SOB = '#1d1614'
pessoa('barbudo', ('#ffe1a6', '#f2ab4e'), 'media', 'largo', '#5a3a22', '',
  p('M140 238Q126 120 210 100Q300 66 362 108Q392 152 372 238Q364 196 344 176Q270 190 196 164Q152 190 140 238Z', '#2b2220') + tr('M200 128Q260 100 330 122', '#54443e', 8),
  'M172 196Q206 172 240 194', 'sorriso', 'longo', camisa('#4c8a5b', '#356644'), sobw=17, bochecha=False,
  barba=p('M144 252Q160 306 200 304Q256 286 312 304Q352 306 368 252C370 340 352 428 256 430S142 340 144 252Z', '#2b2220'))

SOB = '#1a1210'
pessoa('crespo', ('#d9c8ff', '#9277d9'), 'negra', 'oval', '#4a2a18',
  c(256, 190, 150, '#2a1b18') + ''.join(c(256 + 142 * math.cos(a / 10 * math.pi), 190 + 142 * math.sin(a / 10 * math.pi), 32, '#2a1b18') for a in range(20)),
  p('M150 230Q160 140 256 138T362 230Q340 172 256 170T150 230Z', '#2a1b18') + tr('M138 172Q176 112 256 104T374 172', '#ff9f43', 20),
  'M178 196Q204 180 234 194', 'batom', 'bola', camisa('#ffc53d', '#e29a1c'), esp(f'<circle cx="138" cy="318" r="17" fill="none" stroke="#ffd766" stroke-width="7"/>'), cil=True)
SOB = '#9aa3ad'
pessoa('vovo', ('#ffd3c9', '#e88f86'), 'clara', 'redondo', '#4a86c0',
  c(256, 82, 50, '#cfd6de') + p('M256 92C140 92 104 180 118 292Q130 330 160 336H352Q382 330 394 292C408 180 372 92 256 92Z', '#b9c2cc'),
  p('M132 250C124 150 190 104 256 104S388 150 380 250Q360 186 300 168Q256 188 212 168Q152 186 132 250Z', '#d8dee5') + tr('M174 156Q206 124 250 122', '#f3f6f9', 8),
  'M182 192Q206 182 232 194', 'calmo', 'bola', camisa('#a05fb5', '#7d4391'), oculos('#c23b5a') + tr('M172 316Q178 326 188 328M340 316Q334 326 324 328', '#d9835f', 5), sobw=9)
SOB = '#3b2417'
pessoa('topete', ('#b9e0ff', '#5b9fe0'), 'clara', 'fino', '#6b4526', '',
  p('M158 236Q138 176 156 138Q132 112 160 84Q230 40 320 66Q392 66 388 118Q376 142 356 150Q366 190 354 236Q346 194 332 168Q260 176 196 160Q168 186 158 236Z', '#4a2d1c') + tr('M186 112Q250 74 340 94M190 136Q260 108 346 122', '#75492d', 8),
  'M176 194Q206 182 238 200', 'torto', 'longo', camisa('#e4572e', '#b83e1c'), sobw=14, bochecha=False)
SOB = '#1b1a22'
pessoa('oculos', ('#c9f0c4', '#6cbf7b'), 'media', 'oval', '#3a2a20',
  '', p('M144 246Q124 190 144 150L128 122L164 122L160 86L198 104L214 64L246 92L282 58L298 94L342 74L342 110L384 116L366 150Q388 190 368 246Q360 204 338 176L306 190L286 168L252 190L226 168L192 192L174 178Q150 204 144 246Z', '#25232e') + tr('M196 130L214 112M256 122L274 100M318 130L332 112', '#4d4a60', 8),
  'M176 186Q206 172 238 188', 'sorriso', 'botao', camisa('#2f3a56', '#e2b93b', 'social'), oculos('#d8412f'), sobw=12)
SOB = '#2a1a14'
pessoa('trancas', ('#ffe39c', '#f0b52e'), 'morena', 'redondo', '#4a2c18',
  p('M256 96C150 96 112 170 122 270L160 330H352L390 270C400 170 362 96 256 96Z', '#2b1c18') + esp(''.join(el(116 - k * 3, 306 + k * 40, 27 - k * 2, 26, '#2b1c18') + tr(f'M{100-k*3} {300+k*40}Q{116-k*3} {316+k*40} {132-k*3} {300+k*40}', '#54382e', 5) for k in range(4)) + rt(88, 440, 34, 15, '#ff5d73', 7)),
  p('M136 256C126 160 188 112 256 112S386 160 376 256Q352 188 256 160Q160 188 136 256Z', '#2b1c18') + tr('M256 116V160', '#8a5a40', 5),
  'M180 196Q206 184 234 196', 'riso', 'bola', camisa('#22a6a1', '#167d79'), cil=True)
SOB = '#eef1f4'
pessoa('grisalho', ('#cfd8e6', '#7f93b5'), 'negra', 'largo', '#3d2415', '',
  p('M142 236Q130 150 190 124Q256 98 322 124Q382 150 370 236Q358 178 326 158Q256 142 186 158Q154 178 142 236Z', '#e3e8ee'),
  'M174 194Q206 178 238 196', 'sorriso', 'bola', camisa('#23355c', '#c9443c', 'social'), sobw=14, bochecha=False,
  barba=p('M184 324Q184 298 256 300T328 324Q344 412 256 420T184 324Z', '#e3e8ee'))
SOB = '#c98a24'
pessoa('loira', ('#ffc9dc', '#e8739d'), 'clara', 'oval', '#3b8fd0',
  p('M256 86C140 80 100 170 116 258Q112 318 92 350Q128 372 162 356H350Q384 372 420 350Q400 318 396 258C412 170 372 80 256 86Z', '#e8a92f'),
  p('M140 256C130 160 190 100 266 100C350 100 388 170 372 258Q368 210 346 186Q250 196 210 146Q196 196 156 208Q144 226 140 256Z', '#ffcf57') + tr('M232 132Q270 164 340 166', '#ffe69a', 8),
  'M178 194Q206 180 234 194', 'batom', 'botao', camisa('#6a55c2', '#4c3a9c', 'v'), cil=True)
SOB = '#1c1719'
pessoa('lisa', ('#c4f1ee', '#4db3b3'), 'media', 'redondo', '#2d1d18',
  p('M256 84C140 84 108 170 112 270V398Q150 420 184 400H328Q362 420 400 398V270C404 170 372 84 256 84Z', '#231d24'),
  p('M136 262C126 160 186 98 256 98S386 160 376 262L368 214H144Z', '#2f2831') + tr('M170 142Q206 112 262 112', '#5d5262', 9),
  'M182 200Q206 190 232 200', 'calmo', 'botao', camisa('#f2f4f7', '#ff7f50'), cil=True, palp=22)
SOB = '#4a2f22'
pessoa('careca', ('#ffd2a1', '#ee8a45'), 'morena', 'oval', '#3a2418', '',
  tr('M196 166Q222 146 252 146', '#e5ad80', 12, 'opacity=".75"'),
  'M172 192Q206 170 240 194', 'riso', 'bola', camisa('#3a3f4b', '#23262e'), p('M256 304Q216 296 182 326Q210 330 256 318Q302 330 330 326Q296 296 256 304Z', '#3a241a'), sobw=17)
SOB = '#33241f'
pessoa('lenco', ('#e3dcff', '#a08fe0'), 'morena', 'oval', '#4b321f',
  p('M256 70C130 70 92 176 104 290C110 380 120 420 100 470H412C392 420 402 380 408 290C420 176 382 70 256 70Z', '#1f8a8f'),
  p('M256 70C130 70 92 176 104 290Q112 400 176 438Q256 470 336 438Q400 400 408 290C420 176 382 70 256 70ZM256 142C326 142 358 192 356 256C354 330 312 392 256 392S158 330 156 256C154 192 186 142 256 142Z', '#2bb0b0', 'fill-rule="evenodd"') + tr('M150 160Q190 104 256 100M176 438Q256 452 350 384', '#8be0da', 7, 'opacity=".7"'),
  'M180 198Q206 184 234 198', 'sorriso', 'botao', p('M84 512Q110 440 200 440H312Q402 440 428 512Z', '#14696e'), cil=True)

# ---------- ESPORTES ----------
sombra = el(256, 432, 130, 16, '#000', 'opacity=".18"')
bola = lambda cor1, cor2, dentro, brilho=.35: sombra + '<clipPath id="b"><circle cx="256" cy="256" r="160"/></clipPath>' + c(256, 256, 160, 'url(#bola)') + f'<g clip-path="url(#b)">{dentro}</g>' + el(200, 172, 58, 34, '#fff', f'opacity="{brilho}" transform="rotate(-32 200 172)"')
def esporte(n, fundo, a, b, dentro, br=.3, fora=''): salvar('esporte-' + n, fundo, bola(a, b, dentro, br) + fora, rg('bola', a, b))
covas = ''.join(c(x + (12 if (y // 24) % 2 else 0), y, 7, '#c3ccd6') + c(x + (12 if (y // 24) % 2 else 0) + 1.5, y + 2, 5.5, '#eef2f6') for y in range(96, 420, 24) for x in range(84, 440, 26))
esporte('golfe', ('#8fdc8a', '#2f8f4e'), '#ffffff', '#c9d2dc', covas, .5)
esporte('tenis', ('#6fb6f2', '#2464b4'), '#ecff6b', '#a9cf22', tr('M92 150Q236 256 92 372M420 140Q276 256 420 362', '#fff', 15))
esporte('basquete', ('#ffd98a', '#d98b3a'), '#ff9b45', '#d25a14', tr('M256 90V422M90 256H422M138 118Q250 256 138 394M374 118Q262 256 374 394', '#3b1d10', 9), .22)
pent = lambda x, y, r, a0: 'M' + 'L'.join(f'{x + r * math.cos(math.radians(a0 + 72 * k)):.0f} {y + r * math.sin(math.radians(a0 + 72 * k)):.0f}' for k in range(5)) + 'Z'
esporte('futebol', ('#a8e08a', '#3f9a45'), '#ffffff', '#ccd3db', p(pent(256, 256, 54, -90), '#262b36', 'stroke="#262b36" stroke-width="8" stroke-linejoin="round"') +
  ''.join(p(pent(256 + 158 * math.cos(math.radians(-90 + 72 * k)), 256 + 158 * math.sin(math.radians(-90 + 72 * k)), 54, 90 + 72 * k), '#262b36') + tr(f'M{256 + 54 * math.cos(math.radians(-90 + 72 * k)):.0f} {256 + 54 * math.sin(math.radians(-90 + 72 * k)):.0f}L{256 + 110 * math.cos(math.radians(-90 + 72 * k)):.0f} {256 + 110 * math.sin(math.radians(-90 + 72 * k)):.0f}', '#262b36', 7) for k in range(5)) +
  ''.join(tr('M' + 'L'.join(f'{256 + 158 * math.cos(math.radians(-90 + 72 * m)) + 54 * math.cos(math.radians(90 + 72 * m + d)):.0f} {256 + 158 * math.sin(math.radians(-90 + 72 * m)) + 54 * math.sin(math.radians(90 + 72 * m + d)):.0f}' for m, d in ((k, -72), (k + 1, 72))), '#262b36', 7) for k in range(5)), .3)
esporte('volei', ('#ffe7a3', '#f2a93b'), '#ffffff', '#cfd8e4', p('M256 256C216 176 226 116 262 88L402 120L424 220C370 180 300 190 256 256Z', '#2f73c9') + p('M256 256C346 260 394 300 416 340L340 420L240 424C300 390 300 316 256 256Z', '#ffcc33') + tr('M256 256C216 176 226 116 262 88M256 256C300 190 370 180 424 220M256 256C346 260 394 300 416 340M256 256C300 316 300 390 240 424M256 256C200 320 130 320 92 296M256 256C176 240 130 190 128 140M300 208C290 160 310 120 340 104M320 292C350 330 350 380 330 410M190 296C200 350 180 390 160 400M186 226C140 230 110 240 90 260', '#22426e', 6), .3)
esporte('boliche', ('#d8c6ff', '#7a5cc9'), '#5b6fe0', '#1f2a78', c(270, 176, 17, '#121846') + c(322, 188, 17, '#121846') + c(286, 232, 19, '#121846') + tr('M110 300Q200 360 330 350M100 260Q170 300 230 304', '#8c9cf5', 9, 'opacity=".45"'), .4)

# ---------- LUGARES ----------
salvar('lugar-praia', ('#59c3f0', '#bdeaf2', '#ffe9b8'), c(352, 140, 44, '#fff3b0') + rt(0, 270, 512, 110, '#1f9fc4') + tr('M40 300H140M210 318H330M380 296H480M90 340H190', '#8fe0ea', 7, 'opacity=".8"') + p('M0 372Q256 330 512 384V512H0Z', '#f6d58f') + p('M0 378Q256 336 512 390', 'none', 'stroke="#fff" stroke-width="10" opacity=".8"') + tr('M196 420Q206 300 176 190', '#9a6638', 20) +
  ''.join(g(p('M0 0Q50 -52 122 -6Q60 -18 0 0Z', k), f'translate(176 190) rotate({a})') for a, k in ((-150, '#1f7a48'), (-100, '#35a05c'), (-45, '#2b8f50'), (0, '#35a05c'), (35, '#1f7a48'), (155, '#35a05c'))) + g(p('M-86 0A86 74 0 0 1 86 0Z', '#ff5d5d') + p('M-34 0A34 74 0 0 1 34 0Z', '#fff') + tr('M0 0V88', '#7a5a3c', 8), 'translate(336 372) rotate(12)'))
salvar('lugar-montanha', ('#7fb4f0', '#cfe4fa', '#fdf1e0'), p('M40 420L200 170L330 420Z', '#7d8fb8') + p('M200 170L240 246L214 232L196 256L176 226L158 236Z', '#fff') + p('M170 430L322 126L490 430Z', '#5a6c9c') + p('M322 126L370 212L340 196L318 226L296 194L280 210Z', '#fff') + p('M0 400Q130 350 270 396T512 380V512H0Z', '#4f9a68') + p('M0 450Q200 410 512 452V512H0Z', '#37784f') + ''.join(p(f'M{x} {y-70}L{x+26} {y}H{x-26}Z', '#235c3b') for x, y in ((120, 440), (160, 456), (372, 440), (410, 452))))
salvar('lugar-cidade', ('#2a2f6e', '#7b4b9c', '#ff9b7a'), c(256, 250, 90, '#ffd9a0') + ''.join(rt(x, y, w, 512 - y, k, 6) for x, y, w, k in ((70, 240, 70, '#4a3f86'), (150, 180, 62, '#4a3f86'), (300, 200, 70, '#4a3f86'), (380, 250, 66, '#4a3f86'))) + p('M256 112L262 170H250Z', '#262452') + ''.join(rt(x, y, w, 512 - y, '#262452', 6) for x, y, w in ((100, 300, 76), (190, 260, 50), (228, 166, 58), (300, 280, 74), (386, 320, 60))) + ''.join(rt(x + i * 18, y + j * 26, 9, 13, '#ffd766', 2) for x, y, n, m in ((112, 316, 3, 5), (240, 186, 2, 10), (314, 296, 3, 6), (398, 336, 2, 5)) for i in range(n) for j in range(m) if (i * 3 + j * 5 + x) % 4))
salvar('lugar-farol', ('#f7a072', '#ffd7a0', '#fff0cf'), p('M256 170L20 110V214Z', '#fff7c9', 'opacity=".75"') + rt(0, 350, 512, 162, '#2c7da0') + tr('M40 380H140M360 376H470M60 420H120M390 414H450', '#7cc6dc', 7) + p('M120 512Q140 390 256 384T392 512Z', '#6a5a58') + p('M222 200H290L312 400H200Z', '#fff') + p('M218 240H294L299 284H213ZM208 328H304L309 372H203Z', '#e2483d') + rt(212, 188, 88, 14, '#3a3a4a', 5) + rt(230, 146, 52, 44, '#ffe37a', 4) + tr('M243 146V190M269 146V190', '#3a3a4a', 5) + p('M222 148Q256 96 290 148Z', '#e2483d') + rt(244, 368, 24, 32, '#3a3a4a', 12))
salvar('lugar-casa', ('#8ed3f5', '#d6f1fb', '#f6f7dc'), c(382, 130, 36, '#fff2a8') + p('M0 392Q256 350 512 392V512H0Z', '#69b36a') + rt(140, 258, 232, 160, '#fdf0d8') + rt(140, 392, 232, 28, '#3f86c9') + p('M104 270L168 168H344L408 270Z', '#cc5a34') + tr('M150 246H362M166 218H346M180 192H332', '#a84424', 6) + rt(228, 304, 56, 114, '#2f79bd', 28) + c(272, 366, 5, '#ffd766') + esp(rt(164, 304, 42, 42, '#7cc3ea', 4) + tr('M185 304V346M164 325H206', '#fff', 5) + rt(118, 270, 13, 150, '#8a5a32', 3)) + p('M226 420H286L320 512H192Z', '#ead9a8') + c(92, 408, 34, '#3f8f4f') + c(424, 412, 30, '#3f8f4f'))
salvar('lugar-espaco', ('#0e1238', '#2b2a72', '#5a3d94'), ''.join(c(x, y, r, '#fff') for x, y, r in ((90, 170, 4), (150, 96, 3), (240, 70, 4), (400, 130, 3), (440, 230, 4), (70, 300, 3), (120, 400, 4), (420, 370, 3), (330, 90, 3), (300, 440, 4))) + c(256, 262, 104, 'url(#pl)') + p('M160 222Q256 250 352 220M154 276Q256 306 358 272', 'none', 'stroke="#ffd9a6" stroke-width="13" opacity=".55"') + p('M160 304C96 340 76 364 90 376C116 396 260 344 356 276C420 230 446 190 430 176C420 168 390 176 350 196C374 188 390 188 392 196C396 214 340 262 262 300C190 334 134 348 128 336C126 330 138 318 160 304Z', '#ffcf7a') + c(384, 334, 24, '#a7b4e8') + c(377, 328, 6, '#8593cf'), rg('pl', '#ffb36b', '#d9527a'))

# ---------- OBJETOS ----------
salvar('objeto-cafe', ('#ffe3bd', '#d99a5b'), sombra + tr('M208 168Q190 140 210 116T208 70M262 168Q244 140 264 116T262 70', '#fff', 13, 'opacity=".85"') + tr('M344 244Q412 238 404 296T326 342', '#d8453a', 26) + p('M136 206H352V330Q346 414 274 416H214Q142 414 136 330Z', '#ec5a4a') + p('M136 206H176V330Q180 400 230 416H214Q142 414 136 330Z', '#ff8272') + el(244, 206, 108, 26, '#fff0e2') + el(244, 208, 92, 19, '#6b3b20'))
salvar('objeto-violao', ('#c8ecd0', '#5aa878'), g(rt(242, 40, 28, 220, '#5a3420', 6) + rt(234, 18, 44, 62, '#3f2415', 8) + ''.join(c(x, y, 6, '#e8d9b0') for x in (230, 282) for y in (32, 50, 68)) + p('M256 214C300 210 326 236 318 270C312 292 330 304 342 326C366 380 326 440 256 440S146 380 170 326C182 304 200 292 194 270C186 236 212 210 256 214Z', '#d98a3d') + p('M256 228C292 226 312 246 306 272C300 298 320 312 330 332C348 376 314 426 256 426S164 376 182 332C192 312 212 298 206 272C200 246 220 226 256 228Z', '#f2b765') + c(256, 306, 32, '#4a2a18') + rt(220, 382, 72, 13, '#5a3420', 5) + tr('M246 60V386M253 60V386M260 60V386M267 60V386', '#fff6df', 1.8), 'translate(0 22) rotate(28 256 256)'))
salvar('objeto-camera', ('#d2e6ff', '#6f9fe0'), sombra + rt(196, 142, 120, 60, '#3a4152', 14) + rt(110, 178, 292, 212, '#4b5468', 30) + rt(110, 234, 292, 96, '#2f3646') + c(256, 284, 84, '#e6ebf2') + c(256, 284, 68, '#1f2532') + c(256, 284, 46, 'url(#le)') + c(238, 266, 13, '#fff', 'opacity=".85"') + rt(336, 196, 44, 24, '#ffe07a', 6) + c(146, 208, 11, '#ff5d5d'), rg('le', '#79c7ff', '#233a8a'))
salvar('objeto-foguete', ('#3a3f94', '#15183f'), ''.join(c(x, y, r, '#fff', 'opacity=".85"') for x, y, r in ((110, 180, 4), (170, 100, 3), (400, 190, 4), (420, 320, 3), (90, 320, 3), (350, 430, 4), (330, 80, 3))) + g(p('M216 370Q256 500 296 370Z', '#ff8a2b') + p('M234 370Q256 450 278 370Z', '#ffe07a') + p('M200 270L142 352L148 390L212 356ZM312 270L370 352L364 390L300 356Z', '#e2483d') + p('M256 66C330 130 330 270 300 372H212C182 270 182 130 256 66Z', '#f4f6fa') + p('M256 66C290 96 308 134 314 172H198C204 134 222 96 256 66Z', '#e2483d') + c(256, 226, 35, '#3a4a6b') + c(256, 226, 25, '#7cd0f5') + rt(212, 352, 88, 20, '#8a94a8', 5), 'rotate(32 256 256)'))
salvar('objeto-livros', ('#ffe0e6', '#e08aa0'), sombra + rt(132, 366, 248, 56, '#2f73c9', 10) + rt(150, 376, 230, 36, '#fdf6e4', 4) + rt(150, 308, 236, 56, '#3f9a5b', 10) + rt(150, 318, 218, 36, '#fdf6e4', 4) + rt(140, 250, 226, 56, '#f2a93b', 10) + rt(158, 260, 208, 36, '#fdf6e4', 4) + p('M256 236Q190 230 186 172Q184 128 222 126Q242 126 256 138Q270 126 290 126Q328 128 326 172Q322 230 256 236Z', '#e2483d') + tr('M256 140Q254 112 268 96', '#6b3b20', 9) + p('M268 112Q286 82 320 92Q306 122 268 112Z', '#5aa84f') + el(214, 160, 11, 17, '#fff', 'opacity=".5"'))
salvar('objeto-controle', ('#d9f7ef', '#4fb8a0'), sombra + tr('M256 184Q250 130 300 116T330 60', '#3a3550', 9) + p('M170 178H342Q400 178 420 262Q438 352 398 372Q364 386 326 322H186Q148 386 114 372Q74 352 92 262Q112 178 170 178Z', '#6552b8') + p('M170 178H342Q392 178 412 240Q380 206 342 206H170Q132 206 100 240Q120 178 170 178Z', '#8876de') + p('M160 222H188V244H210V272H188V294H160V272H138V244H160Z', '#2b2352') + c(346, 226, 14, '#ffd24a') + c(346, 288, 14, '#4ad08a') + c(315, 257, 14, '#4aa5ea') + c(377, 257, 14, '#ff5d73') + rt(232, 250, 20, 11, '#2b2352', 5) + rt(262, 250, 20, 11, '#2b2352', 5))
