#!/usr/bin/env python3
"""Gera os temas de ícones do Alpendre OS: pastas, programas do sistema, lixeira, computador e documentos do Office
(pacote alpendre-icones) e os ícones do menu e das Configurações do KDE (pacote alpendre-kde-tema).

Uso: python3 -I arte/gerar-icones.py <repo alpendre-componentes>
Só usa a biblioteca padrão do Python.

Estilos desenhados do zero com as cores do logo: Porta (o padrão), Porta Suave, Telhado e Arco. No KDE,
a Porta, a Porta Suave e o Arco seguem a cor de destaque do sistema. Cada estilo sai
em dois temas, iguais nas pastas: o normal herda o resto dos ícones do tema Alpendre e o "Escuro"
herda do Alpendre Escuro (KDE). Onde eles não existem (Mint, Pop!_OS), herdam do tema da
distribuição. Cada ícone tem dois desenhos: o normal, de 32 pixels para cima, e um simplificado
para 16, 22 e 24.
"""
import math, os, re, shutil, sys

# Símbolos numa caixa de 100x100, centro em 50,50; {c} = cor
S = {
 'pasta': '',
 'documentos': '<path d="M26 10H60L78 28V90H26Z" fill="none" stroke="{c}" stroke-width="10" stroke-linejoin="round"/><path d="M40 48H64M40 68H64" stroke="{c}" stroke-width="9" stroke-linecap="round"/>',
 'downloads': '<path d="M50 10V60M27 40L50 63L73 40M16 88H84" fill="none" stroke="{c}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>',
 'imagens': '<rect x="8" y="16" width="84" height="68" rx="9" fill="none" stroke="{c}" stroke-width="10"/><path d="M18 78L42 46L56 62L66 52L84 78Z" fill="{c}"/><circle cx="68" cy="36" r="7" fill="{c}"/>',
 'musica': '<path d="M38 76V20L80 11V66" fill="none" stroke="{c}" stroke-width="10" stroke-linejoin="round"/><ellipse cx="27" cy="77" rx="16" ry="13" fill="{c}"/><ellipse cx="69" cy="67" rx="16" ry="13" fill="{c}"/>',
 'videos': '<path d="M26 14L82 50L26 86Z" fill="{c}" stroke="{c}" stroke-width="10" stroke-linejoin="round"/>',
 'pessoal': '<path d="M50 12L90 48H78V86H22V48H10Z" fill="{c}" stroke="{c}" stroke-width="8" stroke-linejoin="round"/>',
 'area-de-trabalho': '<rect x="9" y="14" width="82" height="54" rx="8" fill="none" stroke="{c}" stroke-width="11"/><path d="M50 70V86M30 88H70" stroke="{c}" stroke-width="11" stroke-linecap="round"/>',
 'modelos': '<path d="M46 90H26V10H60L78 28V44" fill="none" stroke="{c}" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"/><path d="M72 58V90M56 74H88" stroke="{c}" stroke-width="12" stroke-linecap="round"/>',
 'publico': '<circle cx="50" cy="28" r="18" fill="{c}"/><path d="M16 88C16 64 30 54 50 54C70 54 84 64 84 88Z" fill="{c}" stroke="{c}" stroke-width="8" stroke-linejoin="round"/>',
 'rede': '<circle cx="50" cy="50" r="40" fill="none" stroke="{c}" stroke-width="10"/><path d="M11 50H89M50 10Q28 30 28 50T50 90Q72 70 72 50T50 10" fill="none" stroke="{c}" stroke-width="8"/>',
 'recentes': '<circle cx="50" cy="50" r="40" fill="none" stroke="{c}" stroke-width="11"/><path d="M50 26V52L68 62" fill="none" stroke="{c}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>',
 'nuvem': '<path d="M28 80A20 20 0 0 1 26 41A26 26 0 0 1 75 38A21 21 0 0 1 74 80Z" fill="{c}"/>',
 'favoritos': '<path d="M50 8L62 37L92 39L69 59L77 90L50 73L23 90L31 59L8 39L38 37Z" fill="{c}"/>',
 'jogos': '<path d="M30 28H70Q92 28 95 62Q96 82 83 82Q75 82 66 68H34Q25 82 17 82Q4 82 5 62Q8 28 30 28Z" fill="{c}"/>',
 'codigo': '<path d="M32 22L8 50L32 78M68 22L92 50L68 78" fill="none" stroke="{c}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>',
}
def simb(n, cx, cy, t, cor, extra=''):
    return f'<g transform="translate({cx-t/2} {cy-t/2}) scale({t/100})" {extra}>{S[n].format(c=cor)}</g>'
def svg(defs, corpo):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><defs>{defs}</defs>{corpo}</svg>\n'
def lg(i, a, b, v=True):
    d = 'x2="0" y2="1"' if v else 'x2="1" y2="0"'
    return f'<linearGradient id="{i}" x1="0" y1="0" {d}><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'

def contorno(n, cx, cy, t, cor, g):
    """O mesmo símbolo, engordado g unidades de cada lado, para ficar por baixo como contorno."""
    def gordo(m):
        e = m.group(0)
        if 'stroke-width' in e:
            return re.sub(r'stroke-width="(\d+)"', lambda w: f'stroke-width="{int(w[1])+2*g}"', e)
        return e.replace('/>', f' stroke="{cor}" stroke-width="{2*g}" stroke-linejoin="round"/>')
    return re.sub(r'<(path|rect|ellipse|circle)[^>]*/>', gordo, simb(n, cx, cy, t, cor))

def telhado(n, p):
    d = lg('t','#e07a4a','#b9502a')+lg('f','#a8452a','#8a351f')+lg('c','#fff6e4','#f1dcb8')+lg('z','#3f97de','#2a72b5')
    b = '<path d="M22 200V54Q22 40 36 40H94Q101 40 106 46L118 60H220Q234 60 234 74V200Z" fill="url(#f)"/>'
    b += '<path d="M22 96H234V204Q234 220 218 220H38Q22 220 22 204Z" fill="url(#c)"/>'
    b += '<path d="M22 200H234V204Q234 220 218 220H38Q22 220 22 204Z" fill="url(#z)"/>'
    if not p: b += '<path d="M22 200H234" stroke="#1f5c96" stroke-width="3"/><path d="M23.500 110V204Q23.500 218.500 38 218.500H218Q232.500 218.500 232.500 204V110" fill="none" stroke="#7a4a22" stroke-opacity=".35" stroke-width="3"/>'
    # telhas de barro: fiadas sobrepostas, a de cima mais estreita (inclinação do telhado)
    if not p: b += '<path d="M22 112H234V130H22Z" fill="#7a4a22" opacity=".22"/>'
    k = 5 if p else 10
    fiadas = [(12, 244, 74, 116)] if p else [(12, 244, 92, 118), (20, 236, 72, 100)]
    for x0, x1, y0, y1 in fiadas:
        L = (x1-x0)/k
        for i in range(k):
            x = x0+i*L
            b += f'<path d="M{x:.1f} {y0}H{x+L:.1f}V{y1-6}Q{x+L:.1f} {y1} {x+L/2:.1f} {y1}Q{x:.1f} {y1} {x:.1f} {y1-6}Z" fill="url(#t)" stroke="#8a351f" stroke-width="{6 if p else 3.5}" stroke-linejoin="round"/>'
            if not p: b += f'<path d="M{x+L*.36:.1f} {y0+6}V{y1-8}" stroke="#ffc09a" stroke-width="4" stroke-linecap="round" opacity=".75"/>'
    if not p: b += '<rect x="16" y="64" width="224" height="13" rx="6.5" fill="#c9602f" stroke="#8a351f" stroke-width="3.5"/>'
    if n != 'pasta':
        b += simb(n,128,166 if not p else 164, 62 if not p else 72,'#1f5c96')
    elif p:
        b += '<path d="M106 200V158A22 22 0 0 1 150 158V200Z" fill="#2f86cf" stroke="#8a5a32" stroke-width="9"/>'
    else:
        # porta na mesma altura dos símbolos, apoiada numa soleira logo acima do barrado
        b += '<path d="M109 194V160A19 19 0 0 1 147 160V194" fill="url(#z)" stroke="#8a5a32" stroke-width="6"/>'
        b += '<path d="M122 146V192M134 146V192" stroke="#1f5c96" stroke-width="2.5"/><circle cx="140" cy="172" r="3.500" fill="#f6cf6a"/>'
        b += '<rect x="100" y="191" width="56" height="8" rx="2.500" fill="#a86f40" stroke="#6b431f" stroke-width="2"/>'
    return svg(d, b)

def arco(n, p):
    d = lg('v','#2a72b5','#1f5c96')+lg('g','#62bbf7','#2f86cf')+lg('r','#1d5e9d','#174c80')
    b = '<path d="M20 196V60Q20 42 38 42H90Q98 42 104 48L116 60H218Q236 60 236 78V196Z" fill="url(#b)"/>'
    if not p: b += '<rect x="36" y="74" width="184" height="60" rx="8" fill="#f4f8fc"/>'
    b += '<path d="M20 108Q20 90 38 90H218Q236 90 236 108V200Q236 218 218 218H38Q20 218 20 200Z" fill="url(#g)"/>'
    if not p: b += '<path d="M22 108Q22 92 38 92H218Q234 92 234 108" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="3"/>'
    if n == 'pasta':
        # mesma altura e mesmo centro dos outros símbolos, solta da base
        if p: b += '<path d="M94 192V144A34 34 0 0 1 162 144V192Q162 200 154 200H102Q94 200 94 192Z" fill="url(#r)"/><circle cx="144" cy="162" r="11" fill="#dd9f33"/>'
        else: b += '<path d="M101 185V147A27 27 0 0 1 155 147V185Q155 190 150 190H106Q101 190 101 185Z" fill="url(#r)"/><circle cx="143" cy="160" r="6.5" fill="#dd9f33"/>'
    else:
        b += simb(n,128,155,78 if not p else 100,'#174c80')
    return svg(d, b)

def gerenciador(desenhar, p):
    """Gerenciador de arquivos (Dolphin, Nemo...): a pasta do estilo com folhas saindo de dentro."""
    # onde começa a frente da pasta (as folhas entram logo atrás) e a cor do contorno das folhas
    frente, cor = {telhado: ('<path d="M22 96H234V204', '#8a351f'),
                   arco: ('<path d="M20 108Q20 90', '#8593a3')}[desenhar]
    c = f'stroke="{cor}" stroke-width="{10 if p else 7}" stroke-linejoin="round"'
    folhas = f'<rect x="124" y="26" width="84" height="110" rx="8" fill="#ffd166" transform="rotate(7 166 80)" {c}/>'
    folhas += f'<rect x="50" y="18" width="96" height="120" rx="8" fill="#fbfdff" transform="rotate(-6 100 80)" {c}/>'
    if not p: folhas += '<path d="M66 40H112M66 56H100" stroke="#9fb4c8" stroke-width="6" stroke-linecap="round" transform="rotate(-6 100 80)"/>'
    s = desenhar('pasta', p).replace('<rect x="36" y="74" width="184" height="60" rx="8" fill="#f4f8fc"/>', '')  # papel do Arco
    assert s.count(frente) == 1
    return s.replace(frente, folhas + frente)

# Programas: Discover (sacola), Konsole (terminal) e Configurações (engrenagem)
VER='#8a351f'

def engrenagem(R,r,n=8,cx=128,cy=128):
    pts=[]
    for i in range(n):
        a=2*math.pi*i/n-math.pi/2; p=math.pi/n
        for da,q in ((-.62*p,r),(-.40*p,R),(.40*p,R),(.62*p,r)): pts.append((cx+q*math.cos(a+da),cy+q*math.sin(a+da)))
    return 'M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)+'Z'
TEL=lg('t','#e07a4a','#b9502a'); CAL=lg('c','#fff6e4','#f1dcb8'); ZUL=lg('z','#3f97de','#2a72b5')
CEU=lg('g','#62bbf7','#2f86cf'); ESCU=lg('v','#2a72b5','#1a5490'); TELA=lg('s','#22384e','#101c29')
def telhas(x0,x1,y0,y1,k,p):
    L=(x1-x0)/k; b=''
    for i in range(k):
        x=x0+i*L
        b+=f'<path d="M{x:.1f} {y0}H{x+L:.1f}V{y1-6}Q{x+L:.1f} {y1} {x+L/2:.1f} {y1}Q{x:.1f} {y1} {x:.1f} {y1-6}Z" fill="url(#t)" stroke="{VER}" stroke-width="{7 if p else 3.5}" stroke-linejoin="round"/>'
        if not p: b+=f'<path d="M{x+L*.36:.1f} {y0+7}V{y1-9}" stroke="#ffc09a" stroke-width="4" stroke-linecap="round" opacity=".75"/>'
    return b
def telhado_topo(p,y=22):
    if p: return telhas(12,244,y+4,y+54,5,p)
    return telhas(12,244,y+34,y+62,10,p)+telhas(22,234,y+12,y+42,10,p)+f'<rect x="18" y="{y}" width="220" height="15" rx="7" fill="#c9602f" stroke="{VER}" stroke-width="3.5"/>'
def grade(cx,cy,q,v,cor,dest,cont='',w=0):
    b=''
    for i,(sx,sy) in enumerate(((-1,-1),(1,-1),(-1,1),(1,1))):
        c=f' stroke="{cont}" stroke-width="{w}"' if cont else ''
        b+=f'<rect x="{cx+sx*(q+v)/2-q/2}" y="{cy+sy*(q+v)/2-q/2}" width="{q}" height="{q}" rx="{q*.24:.1f}" fill="{dest if i==1 else cor}"{c}/>'
    return b
def prompt(c1,c2,p,dy=0):
    w=20 if p else 15
    return f'<path d="M70 {86+dy}L104 {116+dy}L70 {146+dy}" fill="none" stroke="{c1}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/><path d="M126 {148+dy}H176" stroke="{c2}" stroke-width="{w}" stroke-linecap="round"/>'
# ---- Telhado
def telhado_loja(p):
    b=f'<path d="M84 60V54A44 36 0 0 1 172 54V60" fill="none" stroke="#8a5a32" stroke-width="{18 if p else 13}"/>'
    b+='<path d="M30 90H226L232 218Q233 238 214 238H42Q23 238 24 218Z" fill="url(#c)"/><path d="M25 206H231L232 218Q233 238 214 238H42Q23 238 24 218Z" fill="url(#z)"/>'
    if not p: b+='<path d="M30 114H226V128H29Z" fill="#7a4a22" opacity=".22"/><path d="M29 120L25.500 218Q25 236.500 42 236.500H214Q231 236.500 230.500 218L227 120" fill="none" stroke="#7a4a22" stroke-opacity=".35" stroke-width="3"/>'
    return svg(TEL+CAL+ZUL,b+telhado_topo(p,54)+grade(128,163,28 if p else 26,12 if p else 10,'#1f5c96','#d9682f'))
def telhado_term(p):
    b='<path d="M28 76H228V216Q228 234 210 234H46Q28 234 28 216Z" fill="url(#c)"/><path d="M28 210H228V216Q228 234 210 234H46Q28 234 28 216Z" fill="url(#z)"/>'
    b+=f'<rect x="{46 if not p else 42}" y="92" width="{164 if not p else 172}" height="106" rx="8" fill="url(#s)" stroke="#8a5a32" stroke-width="{10 if p else 7}"/>'
    return svg(TEL+CAL+ZUL+TELA,b+telhado_topo(p,24)+f'<g transform="translate(0 32)">{prompt("#fff0cf","#f08a4b",p).replace("86","88").replace("146","140").replace("116","114").replace("148","140")}</g>')
def telhado_conf(p):
    b=f'<path d="{engrenagem(116,90)}" fill="url(#t)" stroke="{VER}" stroke-width="{12 if p else 7}" stroke-linejoin="round"/>'
    if not p: b+='<circle cx="128" cy="128" r="77" fill="none" stroke="#ffc09a" stroke-width="4" opacity=".55"/>'
    b+=f'<circle cx="128" cy="128" r="62" fill="url(#c)" stroke="{VER}" stroke-width="{10 if p else 6}"/>'
    b+=f'<circle cx="128" cy="128" r="30" fill="url(#z)" stroke="#8a5a32" stroke-width="{10 if p else 7}"/><circle cx="128" cy="128" r="{0 if p else 8}" fill="#f6cf6a"/>'
    return svg(TEL+CAL+ZUL,b)
# ---- Arco
def arco_loja(p):
    b=f'<path d="M82 92V66A46 46 0 0 1 174 66V92" fill="none" stroke="#1f5c96" stroke-width="{20 if p else 15}" stroke-linecap="round"/>'
    b+='<path d="M50 76H206Q219 76 220.500 89L233 214Q235 236 213 236H43Q21 236 23 214L35.500 89Q37 76 50 76Z" fill="url(#g)"/>'
    if not p: b+='<path d="M38 88Q39 78 50 78H206Q217 78 218 88" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="3"/><circle cx="82" cy="100" r="7" fill="#174c80"/><circle cx="174" cy="100" r="7" fill="#174c80"/>'
    return svg(CEU,b+grade(128,168,36 if p else 32,14 if p else 12,'#174c80','#f6cf6a'))
def arco_term(p):
    b='<rect x="20" y="30" width="216" height="196" rx="26" fill="url(#g)"/><path d="M34 74H222V196Q222 212 206 212H50Q34 212 34 196Z" fill="#12304c"/>'
    if not p: b+=''.join(f'<circle cx="{x}" cy="53" r="8" fill="{c}"/>' for x,c in ((52,'#f6cf6a'),(76,'#e8f4ff'),(100,'#174c80')))
    return svg(CEU,b+prompt('#ffffff','#f6cf6a',p,26))
def arco_conf(p):
    b=f'<path d="{engrenagem(114,90)}" fill="#1f5c96" stroke="#1f5c96" stroke-width="10" stroke-linejoin="round"/><circle cx="128" cy="128" r="72" fill="url(#g)"/>'
    b+=f'<circle cx="128" cy="128" r="{34 if p else 31}" fill="#174c80"/><circle cx="128" cy="128" r="{15 if p else 12}" fill="#dd9f33"/>'
    return svg(CEU+ESCU,b)

# Área de trabalho: Lixeira (vazia e cheia) e Meu computador
CORPO='M44 90H212L197 222Q195 238 180 238H76Q61 238 59 222Z'
def papel_lixo(cor,p):
    c=f'stroke="{cor}" stroke-width="{10 if p else 7}" stroke-linejoin="round"'
    b=f'<path d="M140 110L150 34L206 44L196 110Z" fill="#ffd166" {c}/><path d="M58 110L50 46L104 30L124 110Z" fill="#fbfdff" {c}/><path d="M98 110L92 62L118 40L152 54L160 110Z" fill="#dfeaf4" {c}/>'
    if not p: b+='<path d="M66 60L94 52M69 74L90 68" stroke="#9fb4c8" stroke-width="6" stroke-linecap="round"/><path d="M118 42L124 72L150 58" fill="none" stroke="#9fb4c8" stroke-width="5" stroke-linejoin="round"/>'
    return b
def telhado_lixo(p,cheia):
    w=11 if p else 6
    b=papel_lixo(VER,p) if cheia else ''
    b+=f'<path d="{CORPO}" fill="url(#c)" stroke="#8a5a32" stroke-width="{w}" stroke-linejoin="round"/><path d="M55 192H201L197 222Q195 238 180 238H76Q61 238 59 222Z" fill="url(#z)" stroke="#8a5a32" stroke-width="{w}" stroke-linejoin="round"/>'
    b+='<path d="M96 134L101 178M128 134V178M160 134L155 178" stroke="#1f5c96" stroke-width="%d" stroke-linecap="round"/>'%(14 if p else 10)
    if cheia: b+=telhas(24,232,88,118,5 if p else 9,p)
    else:
        b+=telhas(24,232,72 if not p else 62,114,5 if p else 9,p)
        if not p: b+=telhas(44,212,48,84,7,p)
        b+=f'<rect x="{38 if not p else 34}" y="{40 if not p else 44}" width="{180 if not p else 188}" height="{14 if not p else 22}" rx="7" fill="#c9602f" stroke="{VER}" stroke-width="{4 if not p else 8}"/><circle cx="128" cy="28" r="{12 if not p else 14}" fill="#3f97de" stroke="#8a5a32" stroke-width="{5 if not p else 8}"/>'
    return svg(TEL+CAL+ZUL,b)
def arco_lixo(p,cheia):
    b=papel_lixo('#8593a3',p) if cheia else ''
    b+=f'<path d="{CORPO}" fill="url(#g)"/>'
    b+='<path d="M94 136L100 206M128 136V206M162 136L156 206" stroke="#174c80" stroke-width="%d" stroke-linecap="round"/>'%(18 if p else 13)
    if not cheia: b+=f'<path d="M50 84A78 60 0 0 1 206 84Z" fill="url(#v)"/><circle cx="128" cy="56" r="{12 if p else 9}" fill="#f6cf6a"/>'
    b+='<rect x="32" y="82" width="192" height="26" rx="13" fill="#1f5c96"/>'
    if not p: b+='<path d="M46 90H210" stroke="#ffffff" stroke-width="4" stroke-linecap="round" opacity=".45"/>'
    return svg(CEU+ESCU,b)
CEUZ=lg('q','#bfe4ff','#6db9f0')
def portinha(x,y,h,fundo,bat,p):
    """Porta em arco de altura h com base centrada em x,y."""
    l=h*.36
    b=f'<path d="M{x-l:.1f} {y}V{y-h+l:.1f}A{l:.1f} {l:.1f} 0 0 1 {x+l:.1f} {y-h+l:.1f}V{y}Z" fill="{fundo}"'+(f' stroke="{bat}" stroke-width="{11 if p else 9}" stroke-linejoin="round"' if bat else '')+'/>'
    if not p and bat: b+=f'<path d="M{x-l*.33:.1f} {y-h+l*.5:.1f}V{y-3}M{x+l*.33:.1f} {y-h+l*.5:.1f}V{y-3}" stroke="#1b5287" stroke-width="3.5"/>'
    return b+f'<circle cx="{x+l*.5:.1f}" cy="{y-h*.42:.1f}" r="{8 if p else 5.5}" fill="#f6cf6a"/>'
def telhado_pc(p):
    b='<path d="M108 184H148L156 218H100Z" fill="url(#c)" stroke="#8a5a32" stroke-width="%d"/><rect x="70" y="214" width="116" height="22" rx="8" fill="url(#z)" stroke="#8a5a32" stroke-width="%d"/>'%((9,9) if p else (5,5))
    b+=f'<rect x="24" y="60" width="208" height="130" rx="12" fill="url(#c)" stroke="#8a5a32" stroke-width="{10 if p else 5}"/><rect x="42" y="82" width="172" height="92" rx="6" fill="url(#q)" stroke="#1f5c96" stroke-width="{8 if p else 5}"/>'
    if not p: b+='<path d="M54 118L72 102M54 136L82 111" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".7"/>'
    b+=portinha(128,171,68 if not p else 72,'url(#z)','#8a5a32',p)+telhado_topo(p,18)
    return svg(TEL+CAL+ZUL+CEUZ,b)
def arco_pc(p):
    b='<path d="M104 180H152L160 222H96Z" fill="#1f5c96"/><rect x="68" y="214" width="120" height="22" rx="11" fill="#2a72b5"/>'
    b+='<rect x="14" y="24" width="228" height="166" rx="22" fill="url(#g)"/><rect x="32" y="42" width="192" height="130" rx="10" fill="#e6f4ff"/>'
    b+=portinha(128,172,96,'url(#v)','',p)
    return svg(CEU+ESCU,b)

def arco_iniciar(p):
    """Porta do botão do menu."""
    b='<path d="M44 238V112A84 84 0 0 1 212 112V238Z" fill="url(#v)"/><path d="M68 238V114A60 60 0 0 1 188 114V238Z" fill="url(#g)"/>'
    if not p: b+='<path d="M71 230V114A57 57 0 0 1 185 114" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="4" stroke-linecap="round"/>'
    b+=f'<circle cx="164" cy="158" r="{15 if p else 12}" fill="#f6cf6a"/><rect x="26" y="226" width="204" height="{24 if p else 20}" rx="10" fill="#1f5c96"/>'
    return svg(CEU+ESCU,b)
# No Arco, o corpo (url(#g) e o fundo da pasta, url(#b)) segue a cor de destaque do KDE, com luz (branco) e
# sombra (preto) por cima; os símbolos e as outras peças são cinza, para contrastar com qualquer cor.
ARCO_COR='#4a9fe2'
ARCO_CINZA=dict(simbolo='#e9edf1', peca='#8d97a2', degrade=('#b4bdc7', '#8d97a2'))
def arco_destaque(s):
    z=ARCO_CINZA
    def tom(m):
        e=m.group(0); g=re.search(r' fill="url\(#[gb]\)"',e)
        return e.replace(g[0],' class="ColorScheme-Accent" fill="currentColor"')+e if g else e
    s=re.sub(r'<(?:path|rect|circle)\b[^>]*/>',tom,s)
    s=s.replace('url(#r)',z['simbolo']).replace('#174c80',z['simbolo']).replace('#1f5c96',z['peca']).replace('#2a72b5',z['peca']).replace('#12304c','#1d242c')
    grad=lambda i,a,oa,b,ob: f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}" stop-opacity="{oa}"/><stop offset="1" stop-color="{b}" stop-opacity="{ob}"/></linearGradient>'
    d=f'<style type="text/css" id="current-color-scheme">.ColorScheme-Accent{{color:{ARCO_COR};}}</style>'+grad('g','#fff',.2,'#000',.12)+grad('b','#000',.26,'#000',.4)+lg('v',*z['degrade'])
    return re.sub(r'<defs>.*?</defs>',lambda _:f'<defs>{d}</defs>',s)
def com_destaque(f): return lambda *a: arco_destaque(f(*a))

# ---- Porta: dois acabamentos do mesmo desenho, "Porta" (traço fino, o padrão) e "Porta Suave" (contorno mínimo).
# w/wp = contorno normal e nos tamanhos pequenos; cm/ca/cs = cor do contorno na madeira, no azul e nos símbolos;
# mad/az/ouro/tela = degradês; tb = força das tábuas; dob = dobradiças; r = arredondamento; cor = cor padrão das pastas.
PORTAS = {
 'Porta': dict(w=4.5, wp=8, cm='#5d3d22', ca='#1d5a92', cs='#6b4a1c', mad=('#c48f5e', '#93643c'), az=('#58b1f0', '#3585cc'),
   ouro=('#f8da85', '#d9a43e'), tela=('#2a4258', '#16283a'), tb=.45, dob='#46566a', sim='#ffe3a0', g=4, r=16, cor='#3f97e0', clarear=0, luz=(.2, .1)),
 'Porta-Suave': dict(w=3, wp=6, cm='#6a2a10', ca=None, cs=None, leve=True, tema=.5, mad=('#dc7434', '#a04418'), az=('#8accf6', '#5face4'),
   ouro=('#ffe08f', '#efb94a'), tela=('#3d5870', '#2a4257'), tb=0, dob=None, sim='#fff6df', g=0, r=28, cor='#6bb6ee', clarear=.08, luz=(.14, .08)),
}
MADEIRA_TEXTO = '#232629'  # cor do texto do Alpendre Claro: fora do KDE, a madeira fica no mogno
def madeira_tema(f):
    """Madeira que acompanha o tema (Porta Suave): por cima de cada peça vai a cor do texto do sistema, com
    força s['tema']. No tema claro o texto é escuro e a madeira vira mogno; no escuro o texto é claro e ela
    clareia. O KIconLoader troca na hora, como a cor de destaque, seja qual for o tema de ícones escolhido."""
    def fazer(s, *a):
        d = f(s, *a)
        if not s.get('tema'): return d
        cores_mad = ('url(#m)', *s['mad'], s['cm']); forca = s['tema']
        def peca(m):
            e = m.group(0); tinta = {k: v for k, v in re.findall(r' (fill|stroke)="([^"]*)"', e)}
            if not any(v in cores_mad for v in tinta.values()): return e
            c = e
            for k in ('fill', 'stroke'):
                if k in tinta:
                    novo = f' {k}="currentColor" {k}-opacity="{forca}"' if tinta[k] in cores_mad else f' {k}="none"'
                    c = c.replace(f' {k}="{tinta[k]}"', novo)
            return e + re.sub(r'^<(\w+)', r'<\1 class="ColorScheme-Text"', c)
        cab, corpo = d.split('</defs>', 1)
        corpo = re.sub(r'<(?:path|rect|circle)\b[^>]*/>', peca, corpo)
        regra = f'.ColorScheme-Text{{color:{MADEIRA_TEXTO};}}'
        if '<style' in cab: cab = cab.replace('id="current-color-scheme">', 'id="current-color-scheme">' + regra, 1)
        else: cab = cab.replace('<defs>', f'<defs><style type="text/css" id="current-color-scheme">{regra}</style>', 1)
        return cab + '</defs>' + corpo
    return fazer
def traco(s, p, k):
    w = s['wp'] if p else s['w']
    return f' stroke="{s[k]}" stroke-width="{w}" stroke-linejoin="round"' if s[k] and w else ''
def fio(s, p, w, wp):  # contorno dos símbolos dourados
    return f' stroke="{s["cs"]}" stroke-width="{wp if p else w}"' if s['cs'] else ''
def cores(s): return lg('m', *s['mad'])+lg('l', *s['ouro'])+lg('s', *s['tela'])+'<linearGradient id="q" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".78"/><stop offset="1" stop-color="#fff" stop-opacity=".5"/></linearGradient>'
def destaque(s):
    """Cor de destaque do KDE: classe ColorScheme-Accent, trocada na hora pelo KIconLoader porque o
    index.theme tem FollowsColorScheme. Fora do KDE, fica a cor padrão do estilo."""
    return (f'<style type="text/css" id="current-color-scheme">.ColorScheme-Accent{{color:{s["cor"]};}}</style>'
      '<linearGradient id="lz" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="%s"/><stop offset="1" stop-color="#000" stop-opacity="%s"/></linearGradient>' % s['luz'])
def pintar(s, p, f):
    """Forma f ('<path d="..." ') na cor de destaque, com contorno e luz do estilo."""
    w = s['wp'] if p else s['w']
    b = f + 'class="ColorScheme-Accent" fill="currentColor"' + (f' stroke="currentColor" stroke-width="{w}" stroke-linejoin="round"' if w else '') + '/>'
    if s['clarear']: b += f + f'fill="#ffffff" fill-opacity="{s["clarear"]}"/>'
    return b + f + 'fill="url(#lz)"' + (f' stroke="#000000" stroke-opacity="{".28" if s.get("leve") else ".42"}" stroke-width="{w}" stroke-linejoin="round"' if w else '') + '/>'
def tabuas(s, p, xs, y0, y1, dx=0, cor='#000000'):
    if p or not s['tb']: return ''
    return ''.join(f'<path d="M{x} {y0}L{x+(128-x)*dx:.0f} {y1}" stroke="{cor}" stroke-width="3.5" opacity="{s["tb"]}"/>' for x in xs)
def papel_porta(s, p):  # contorno das folhas de papel
    w = s['wp'] if p else s['w']
    return f' stroke="{s["cm"] or "#d8cbb6"}" stroke-width="{w}" stroke-linejoin="round"'
def argola(s, p):
    if p: return f'<circle cx="128" cy="154" r="22" fill="url(#l)"{fio(s, p, 8, 8)}/>'
    b = f'<circle cx="128" cy="163" r="23" fill="none" stroke="{s["cs"]}" stroke-width="16"/>' if s['cs'] else '<circle cx="128" cy="167" r="23" fill="none" stroke="#000000" stroke-width="9" opacity=".35"/>'
    return b + f'<circle cx="128" cy="163" r="23" fill="none" stroke="url(#l)" stroke-width="9"/><circle cx="128" cy="137" r="13" fill="url(#l)"{fio(s, p, 4, 4)}/>'
@madeira_tema
def porta(s, n, p, papeis=False):
    """Pasta. A frente usa a cor de destaque."""
    r = s['r']; w = s['wp'] if p else s['w']; d = destaque(s)
    b = f'<path d="M20 200V{44+r}Q20 44 {20+r} 44H92Q101 44 107 51L117 63H{236-r}Q236 63 236 {63+r}V200Z" fill="url(#m)"{traco(s, p, "cm")}/>'
    if papeis:  # gerenciador de arquivos: a pasta com folhas saindo de dentro
        c = papel_porta(s, p)
        b += f'<rect x="122" y="28" width="84" height="110" rx="8" fill="#ffd97f" transform="rotate(7 166 80)"{c}/><rect x="50" y="20" width="96" height="120" rx="8" fill="#fdfdfb" transform="rotate(-6 100 80)"{c}/>'
        if not p: b += '<path d="M68 42H112M68 58H100" stroke="#b4c4d3" stroke-width="6" stroke-linecap="round" transform="rotate(-6 100 80)"/>'
    elif not p: b += '<path d="M22 84H234V96H22Z" fill="#4a2c12" opacity=".16"/>'
    b += pintar(s, p, f'<rect x="20" y="92" width="216" height="126" rx="{r}" ')
    if not p: b += f'<path d="M{20+r} {98 if w else 96}H{236-r}" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".38"/>'
    b += tabuas(s, p, (74, 128, 182), 101, 213)
    if s['dob'] and not p:
        b += ''.join(f'<path d="M192 {y}H234V{y+9}H192Q187 {y+4.5} 192 {y}Z" fill="#2b3440" fill-opacity=".75"/>' for y in (120, 184))
    if n == 'pasta': b += argola(s, p)
    else:
        t = 92 if p else 84
        if s['g']: b += contorno(n, 128, 155, t, s['cs'], s['g']+(2 if p else 0))
        elif not p: b += simb(n, 128, 159, t, '#000000', 'opacity=".35"')
        b += simb(n, 128, 155, t, s['sim'])
    return svg(d+cores(s), b)
@madeira_tema
def porta_loja(s, p):
    alca = '<path d="M86 84V68A42 42 0 0 1 170 68V84" fill="none" stroke="%s" stroke-width="%d" stroke-linecap="round"/>'
    b = alca % (s['cm'], ((25 if p else 17) if s.get('leve') else 26 if p else 20))
    b += alca % (s['ouro'][1], 13 if p else 11); r = s['r']
    b += pintar(s, p, f'<path d="M40 76H216L230 {234-r}Q231 234 {230-r} 234H{26+r}Q25 234 26 {234-r}Z" ') + tabuas(s, p, (80, 128, 176), 108, 230, -.12)
    b += f'<path d="M{40+r/2} 72H{216-r/2}Q216 72 217 82L219 104H37L39 82Q40 72 {40+r/2} 72Z" fill="url(#m)"{traco(s, p, "cm")}/>'
    if not p: b += '<path d="M37 104H219V112H36Z" fill="#000000" opacity=".16"/>'
    return svg(destaque(s)+cores(s), b + grade(128, 169, 34 if p else 30, 13, s['sim'], '#ffffff', s['cs'] or '', 6 if p else 4))
@madeira_tema
def porta_term(s, p):
    r = s['r']; w = 18 if p else 12
    b = f'<rect x="20" y="32" width="216" height="172" rx="{r}" fill="url(#m)"{traco(s, p, "cm")}/><rect x="10" y="202" width="236" height="22" rx="11" fill="{s["mad"][1]}"{traco(s, p, "cm")}/>'
    b += f'<rect x="38" y="50" width="180" height="136" rx="{r*.6:.0f}" fill="url(#s)"/>'
    b += f'<path d="M70 90L100 118L70 146" fill="none" stroke="#ffd97f" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/><path d="M124 148H172" stroke="#7cc6f7" stroke-width="{w}" stroke-linecap="round"/>'
    return svg(cores(s), b)
def porta_conf(s, p):
    w = s['wp'] if p else s['w']
    e = f'<path d="{engrenagem(108, 88)}" fill="url(#l)" stroke="%s" stroke-width="{16 if s.get("leve") else w}" stroke-linejoin="round"/>'
    b = (e % '#b98f4e').replace('stroke-width="16"', f'stroke-width="{16+2*w}"') + e % 'url(#l)' if s.get('leve') else e % s['cs']
    b += pintar(s, p, '<circle cx="128" cy="128" r="62" ') + tabuas(s, p, (100, 156), 75, 181) + tabuas(s, p, (128,), 67, 189)
    return svg(destaque(s)+cores(s), b + f'<circle cx="128" cy="128" r="{25 if p else 21}" fill="{"url(#l)" if s["cs"] else s["sim"]}"{fio(s, p, 4.5, 7)}/>')
@madeira_tema
def porta_lixo(s, p, cheia):
    r = s['r']; b = ''
    if cheia:
        t = papel_porta(s, p)
        b += f'<path d="M142 110L152 40L204 50L194 110Z" fill="#ffd97f"{t}/><path d="M60 110L54 50L104 36L122 110Z" fill="#fdfdfb"{t}/><path d="M98 110L94 66L118 46L150 58L158 110Z" fill="#e3ecf4"{t}/>'
        if not p: b += '<path d="M70 64L94 57M72 78L90 73" stroke="#b4c4d3" stroke-width="5" stroke-linecap="round"/>'
    b += pintar(s, p, f'<path d="M46 96H210L197 {236-r}Q195 236 {197-r} 236H{59+r}Q61 236 59 {236-r}Z" ') + tabuas(s, p, (90, 128, 166), 112, 232, .18)
    if s['dob'] and not p: b += f'<path d="M53.500 176H202.500L201 187H55Z" fill="{s["dob"]}"/>'
    if not p: b += '<path d="M46 108H210L209 118H47Z" fill="#000000" opacity=".16"/>'
    b += f'<rect x="34" y="86" width="188" height="24" rx="12" fill="url(#m)"{traco(s, p, "cm")}/>'
    if not cheia: b += f'<path d="M52 86Q56 52 92 52H164Q200 52 204 86Z" fill="url(#m)"{traco(s, p, "cm")}/><circle cx="128" cy="40" r="{15 if p else 13}" fill="url(#l)"{fio(s, p, 4.5, 7)}/>'
    return svg(destaque(s)+cores(s), b)
@madeira_tema
def porta_pc(s, p):
    r = s['r']; b = f'<path d="M108 178H148L154 216H102Z" fill="{s["mad"][1]}"{traco(s, p, "cm")}/><rect x="70" y="212" width="116" height="20" rx="10" fill="{s["mad"][0]}"{traco(s, p, "cm")}/>'
    b += f'<rect x="16" y="28" width="224" height="158" rx="{r}" fill="url(#m)"{traco(s, p, "cm")}/><rect x="34" y="46" width="188" height="122" rx="{r*.6:.0f}" class="ColorScheme-Accent" fill="currentColor"/><rect x="34" y="46" width="188" height="122" rx="{r*.6:.0f}" fill="url(#q)"/>'
    f = '<path d="M97 168V112A31 31 0 0 1 159 112V168Z" '
    b += pintar(dict(s, w=0, wp=0), p, f) + f + f'fill="none" stroke="{s["mad"][1]}" stroke-width="{10 if p else 7}" stroke-linejoin="round"/>' + tabuas(s, p, (118, 138), 88, 164)
    return svg(destaque(s)+cores(s), b + f'<circle cx="145" cy="132" r="{8 if p else 5.5}" fill="#ffd97f"/>')

@madeira_tema
def suave_iniciar(s, p):
    """Porta do botão do menu na Porta Suave. A Porta usa a do logo (alpendre-iniciar, no alpendre-kde-tema)."""
    b = '<path d="M42 236V114A86 86 0 0 1 214 114V236Z" fill="url(#m)"%s/>' % traco(s, p, 'cm') + pintar(s, p, '<path d="M66 236V116A62 62 0 0 1 190 116V236Z" ')
    if not p: b += '<path d="M107 62V228M149 62V228" stroke="#000000" stroke-width="4" opacity=".14"/>'
    b += f'<circle cx="164" cy="156" r="{16 if p else 13}" fill="url(#l)"/>'
    return svg(destaque(s)+cores(s), b + f'<rect x="24" y="226" width="208" height="{24 if p else 20}" rx="10" fill="{s["mad"][1]}"{traco(s, p, "cm")}/>')

# Documentos de escritório: texto, planilha e apresentação
S.update({
 'texto':'<path d="M12 20H88M12 50H88M12 80H56" stroke="{c}" stroke-width="14" stroke-linecap="round"/>',
 'planilha':'<path d="M10 14H90V86H10ZM10 40H90M40 14V86" fill="none" stroke="{c}" stroke-width="11" stroke-linejoin="round"/><path d="M40 63H90" stroke="{c}" stroke-width="9"/>',
 'apresentacao':'<path d="M45 20A35 35 0 1 0 80 55H45Z" fill="{c}"/><path d="M58 8A34 34 0 0 1 92 42H58Z" fill="{c}"/>',
})
S.update({'W':'<path d="M6 18L28 84L50 30L72 84L94 18" fill="none" stroke="{c}" stroke-width="15" stroke-linecap="round" stroke-linejoin="round"/>',
 'X':'<path d="M20 14L80 86M80 14L20 86" stroke="{c}" stroke-width="17" stroke-linecap="round"/>',
 'P':'<path d="M28 88V14H54A23 23 0 0 1 54 60H28" fill="none" stroke="{c}" stroke-width="17" stroke-linecap="round" stroke-linejoin="round"/>'})
# Microsoft Office: letra do selo, claro, escuro e tom suave. Desenho nosso: lembra o Office sem copiar o logotipo.
MS = {'texto': ('W', '#3f94e6', '#1d5cab', '#8fbcec'), 'planilha': ('X', '#36a868', '#17713c', '#8fd0aa'),
      'apresentacao': ('P', '#f07f4a', '#c4431c', '#f6b596')}
COR = {'texto': ('#4cabf0', '#2b7cc4'), 'planilha': ('#56c07c', '#2a8a52'), 'apresentacao': ('#f7a04f', '#d56a20')}
PAPEL = {  # papel, contorno, dobra (no Arco, a dobra tem a cor do tipo), contorno do selo e espessura (normal, pequeno)
 'Porta': ('#fffdf8', '#5d3d22', '#c48f5e', '#5d3d22', 4.5, 8), 'Porta-Suave': ('#fffdf8', '#b0916a', '#d9a875', '#b0916a', 3, 5),
 'Telhado': ('#fff6e4', '#8a5a32', '#cf6636', '#8a5a32', 7, 12), 'Arco': ('#f4f9ff', '#7fa6cc', None, '#ffffff', 7, 12)}
def documento(estilo, n, p, ms=False):
    """Folha clara com um selo na cor do tipo; pouco mais alta que a pasta, para não pesar ao lado dela.
    Nos arquivos do Microsoft Office (ms), o selo tem a letra e a folha, o conteúdo na cor do tipo."""
    papel, lin, cor_dobra, lin_selo, w, wp = PAPEL[estilo]; selo = 9 if p else w; w = wp if p else w
    simbolo, a, b, suave = MS[n] if ms else (n, *COR[n], None)
    s = f'<path d="M66 28H156L204 76V214Q204 228 190 228H66Q52 228 52 214V42Q52 28 66 28Z" fill="{papel}" stroke="{lin}" stroke-width="{w}" stroke-linejoin="round"/>'
    borda = f' stroke="{lin}" stroke-width="{w}" stroke-linejoin="round"' if cor_dobra else ''
    s += f'<path d="M156 28V66Q156 76 166 76H204Z" fill="{cor_dobra or b}"{borda}/>'
    def linhas(g, *ls): return ''.join(f'<path d="M{x0} {y}H{x}" stroke="{c}" stroke-width="{g}" stroke-linecap="round"/>' for x0, y, x, c in ls)
    if p: pass  # nos tamanhos pequenos, só o selo
    elif not ms: s += linhas(9, *((76, y, x, '#b9c4cf') for y, x in ((62, 134), (88, 180), (112, 180))))
    elif n == 'texto': s += linhas(11, (76, 58, 132, b), (76, 84, 136, suave), (76, 108, 182, suave), *((150, y, 182, suave) for y in (134, 160, 186)))
    elif n == 'planilha': s += f'<rect x="78" y="90" width="104" height="112" fill="#fff" stroke="{b}" stroke-width="6"/><path d="M78 90H182V114H78Z" fill="{b}"/><path d="M147 114V202M78 143H182M78 172H182" stroke="{b}" stroke-width="6"/>' + linhas(11, (76, 58, 132, suave))
    else: s += f'<path d="M132 88A50 50 0 1 0 182 138H132Z" fill="{suave}"/><path d="M142 78A50 50 0 0 1 192 128H142Z" fill="{b}"/>'
    x, y, q = ((20, 100, 140) if p else (22, 118, 108)) if ms else ((26, 116, 124) if p else (26, 126, 100))
    s += f'<rect x="{x}" y="{y}" width="{q}" height="{q}" rx="{18 if ms else 20}" fill="url(#k)" stroke="{lin_selo}" stroke-width="{selo}"/>'
    return svg(lg('k', a, b), s + simb(simbolo, x+q/2, y+q/2, q*(.62 if ms else .6), '#ffffff'))

# Nomes que os sistemas procuram; o primeiro é o arquivo, os outros viram links para ele.
NOMES = {
 'pasta': ['folder', 'inode-directory'], 'documentos': ['folder-documents'],
 'downloads': ['folder-download', 'folder-downloads'], 'imagens': ['folder-pictures', 'folder-images'],
 'musica': ['folder-music', 'folder-sound'], 'videos': ['folder-videos', 'folder-video'],
 'pessoal': ['user-home', 'folder-home'], 'area-de-trabalho': ['user-desktop', 'folder-desktop'],
 'modelos': ['folder-templates'], 'publico': ['folder-publicshare', 'folder-public'],
 'rede': ['folder-network', 'folder-remote'],
 'recentes': ['folder-open-recent', 'folder-recent'],
 'nuvem': ['folder-cloud', 'folder-nextcloud', 'folder-owncloud'],
 'favoritos': ['folder-favorites'],
 'jogos': ['folder-games'],
 'codigo': ['folder-development', 'folder-code'],
}
# "user-trash" e "computer" são nomes curtos: os derivados (computer-laptop, user-trash-symbolic...)
# precisam dos links do icones-completar, como a engrenagem.
AREA = {'lixeira': ['user-trash'], 'lixeira-cheia': ['user-trash-full'], 'computador': ['computer']}
# Tipos de arquivo do Microsoft Office, do LibreOffice e do WPS. O "x-office-document" fica de fora de
# propósito: o Nemo e outros programas GTK o usam também para PDF, que viraria documento de texto.
def _ms(b, *f): return [f'application-vnd.ms-{b}.{x}.{m}.12' for x in f for m in ('macroEnabled', 'macroenabled')]
def _ox(b, *f): return [f'application-vnd.openxmlformats-officedocument.{b}ml.{x}' for x in f]
def _od(b, *f): return [f'application-vnd.oasis.opendocument.{b}{x}' for x in ('', '-template', '-flat-xml') + f]
def _lo(b): return [f'libreoffice-{o}{b}{x}' for o in ('', 'oasis-') for x in ('', '-template')]
def _wps(*f): return [f'application-wps-office.{x}' for x in f]
DOCUMENTOS = {
 'texto': _od('text', '-master') + _lo('text') + ['application-vnd.sun.xml.writer', 'application-vnd.sun.xml.writer.template', 'application-rtf', 'text-rtf'],
 'planilha': _od('spreadsheet') + _lo('spreadsheet') + ['application-vnd.sun.xml.calc', 'application-vnd.sun.xml.calc.template', 'text-csv', 'x-office-spreadsheet'],
 'apresentacao': _od('presentation') + _lo('presentation') + ['application-vnd.sun.xml.impress', 'application-vnd.sun.xml.impress.template', 'x-office-presentation'],
}
DOCUMENTOS_MS = {
 'texto': _ox('wordprocessing', 'document', 'template') + ['application-msword', 'application-msword-template', 'application-vnd.ms-word']
   + _ms('word', 'document', 'template') + _wps('doc', 'docx', 'dot', 'dotx'),
 'planilha': _ox('spreadsheet', 'sheet', 'template') + ['application-vnd.ms-excel']
   + _ms('excel', 'sheet', 'sheet.binary', 'template', 'addin') + _wps('xls', 'xlsx', 'xlt', 'xltx'),
 'apresentacao': _ox('presentation', 'presentation', 'slideshow', 'slide', 'template') + ['application-vnd.ms-powerpoint']
   + _ms('powerpoint', 'presentation', 'slideshow', 'slide', 'template', 'addin') + _wps('ppt', 'pptx', 'pot', 'potx'),
}
# ---- Ícones pequenos do menu do KDE, 24x24: (traço na cor do texto, detalhe na cor de destaque).
# Vão no pacote alpendre-kde-tema, nos temas Alpendre e Alpendre Escuro, de onde todos os estilos herdam: no
# Mint e no Pop!_OS, que não trocam a cor na hora, ficariam escuros em cima de um menu escuro.
risco=lambda d:f'<path d="{d}"/>'
anel=lambda x,y,r:f'<circle cx="{x}" cy="{y}" r="{r}"/>'
ponto=lambda x,y,r=1.2:f'<circle cx="{x}" cy="{y}" r="{r}" fill="currentColor" stroke="none"/>'
caixa=lambda x,y,w,h,r=2:f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/>'
MENU = {
 'help-about':(anel(12,12,9),risco('M9.500 9.500A2.600 2.600 0 1 1 12.800 12Q12 12.400 12 13.500')+ponto(12,16.800)),
 'applications-development':(risco('M8 7L3 12L8 17M16 7L21 12L16 17'),risco('M13.500 5L10.500 19')),
 'applications-education':(risco('M2.500 9L12 4.500L21.500 9L12 13.500ZM6.500 11.500V16.500Q12 20.500 17.500 16.500V11.500'),risco('M21.500 9V15')),
 'applications-office':(risco('M6 3H14L19 8V21H6Z'),risco('M9.500 12.500H15.500M9.500 16.500H15.500')),
 'applications-graphics':(risco('M12 3A9 9 0 1 0 12 21Q14 21 14 19.200Q14 16 17 16H18.500Q21 16 21 12.500A9 9 0 0 0 12 3Z'),ponto(8,9.500,1.400)+ponto(12.500,7.300,1.400)+ponto(16.500,10,1.400)+ponto(7.500,14,1.400)),
 'applications-internet':(anel(12,12,9),risco('M3.500 12H20.500M12 3Q7.500 7 7.500 12T12 21Q16.500 17 16.500 12T12 3')),
 'applications-multimedia':(caixa(3,5,18,14,2.5),risco('M10 9L15 12L10 15Z')),
 'applications-system':(caixa(4,4,16,16,2.5),risco('M8 9L11 12L8 15M13 15H16')),
 'applications-utilities':(risco('M4 9H20V19H4ZM8.500 9V5.500H15.500V9'),risco('M4 13.500H20M12 12V15.500')),
 'applications-games':(risco('M7.500 7H16.500Q21 7 21.500 14Q21.700 18 19 18Q17.500 18 15.500 15H8.500Q6.500 18 5 18Q2.300 18 2.500 14Q3 7 7.500 7Z'),risco('M8.500 9.500V12.500M7 11H10')+ponto(15.500,9.900)+ponto(17,12)),
 'applications-science':(risco('M9.500 3H14.500M10.500 3V9L5 18.500Q4 21 6.500 21H17.500Q20 21 19 18.500L13.500 9V3'),risco('M8 15.500H16')),
 'applications-network':(caixa(9,3,6,5,1.2)+caixa(3,16,6,5,1.2)+caixa(15,16,6,5,1.2),risco('M12 8V12M6 16V12H18V16')),
 'applications-other':(anel(12,12,9),ponto(8,12)+ponto(12,12)+ponto(16,12)),
 'applications-all':(caixa(4,4,6.5,6.5,1.5)+caixa(4,13.5,6.5,6.5,1.5)+caixa(13.5,13.5,6.5,6.5,1.5),caixa(13.5,4,6.5,6.5,1.5)),
 'bookmarks':(risco('M6.500 3.500H17.500V20.500L12 16L6.500 20.500Z'),risco('M10 8.500H14')),
 'compass':(anel(12,12,9),risco('M15.500 8.500L13.500 13.500L8.500 15.500L10.500 10.500Z')),
 'configure':(risco('M4 7H20M4 17H20'),'<circle cx="15" cy="7" r="2.600" fill="currentColor" stroke="none"/><circle cx="9" cy="17" r="2.600" fill="currentColor" stroke="none"/>'),
 'window-pin':(risco('M9 3.500H15L14.500 10L17.500 13.500H6.500L9.500 10Z'),risco('M12 13.500V20.500')),
 'kmenuedit':(risco('M4 6H20M4 12H11M4 18H9'),risco('M12.500 19.500L13 16.500L18.500 11L21 13.500L15.500 19Z')),
 'search':(anel(10.5,10.5,6.5),risco('M15.500 15.500L20.500 20.500')),
 'view-more':('',ponto(5,12,1.8)+ponto(12,12,1.8)+ponto(19,12,1.8)),
 'view-history':(anel(12,12,9),risco('M12 7V12L15.500 14')),
 'system-lock-screen':(caixa(5,10.5,14,10,2)+risco('M8 10.500V7.500A4 4 0 0 1 16 7.500V10.500'),ponto(12,15.500,1.6)),
 'system-log-out':(risco('M13 3.500H6V20.500H13'),risco('M10.500 12H20.500M17 8.500L20.500 12L17 15.500')),
 'system-reboot':(risco('M19.500 12A7.500 7.500 0 1 1 16.500 6'),risco('M17.500 2.500V6.800H13.200')),
 'system-shutdown':(risco('M7.500 6.500A8 8 0 1 0 16.500 6.500'),risco('M12 3V11.500')),
 'system-suspend':(risco('M19.500 14.500A8.500 8.500 0 1 1 10 4A7 7 0 0 0 19.500 14.500Z'),risco('M15 4.500H19L15 8.500H19')),
 'system-suspend-hibernate':(risco('M12 3V21M4.200 7.500L19.800 16.500M19.800 7.500L4.200 16.500'),risco('M9.500 4.500L12 7L14.500 4.500M9.500 19.500L12 17L14.500 19.500')),
 'system-switch-user':(anel(9,8,3.5)+risco('M3 19.500Q3 13.500 9 13.500Q12 13.500 13.500 15'),risco('M15 17.500H21M18.500 15L21 17.500L18.500 20')),
 'system-save-session':(risco('M4 4H16.500L20 7.500V20H4Z'),risco('M8 4V8.500H15V4M8 20V13.500H16V20')),
}
ESCURECER = .5
def icone_menu(n, escuro):
    t, d = ('#eef1f4', '#5fb4f2') if escuro else ('#26313c', '#2f78b5')  # valem fora do KDE; no KDE, o KIconLoader troca o <style>
    g = 'fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"'
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><defs><style id="current-color-scheme" type="text/css">'
            f'.ColorScheme-Text{{color:{t}}}.ColorScheme-Accent{{color:{d}}}</style></defs>'
            + ''.join(f'<g class="ColorScheme-{c}" {g}>{x}</g>' for c, x in zip(('Text', 'Accent'), MENU[n]) if x)
            # No tema claro, uma cor de destaque viva some no fundo: o detalhe é repetido por cima com a cor do texto, em parte transparente, e escurece.
            + (f'<g class="ColorScheme-Text" opacity="{ESCURECER}" {g}>{MENU[n][1]}</g>' if MENU[n][1] and not escuro else '') + '</svg>\n')

# ---- Ícones das Configurações do KDE: mesmo traço dos do menu e na mesma pasta.
JANELA = caixa(3,4.5,18,15,2)+risco('M3 9H21'); MONITOR = caixa(3,4,18,12.5,2)+risco('M12 16.500V20M8 20H16'); GLOBO = anel(12,12,9)
CONFIG = {
 # entrada e saída
 'preferences-desktop-mouse': (caixa(6.5,3,11,18,5.5),risco('M12 6.500V10.500')),
 'preferences-desktop-touchpad': (caixa(3,5,18,14,2),risco('M3 15H21M12 15V19')),
 'preferences-desktop-keyboard': (caixa(2.5,6,19,12,2),ponto(6.5,10)+ponto(10.2,10)+ponto(13.8,10)+ponto(17.5,10)+risco('M8 14.500H16')),
 'input-keyboard-virtual': (caixa(2.5,4,19,10,2)+ponto(6.5,8)+ponto(10.2,8)+ponto(13.8,8)+ponto(17.5,8),risco('M8 17.500L12 21L16 17.500')),
 'preferences-desktop-keyboard-shortcut': (caixa(3,3,8,8,2)+caixa(13,13,8,8,2),risco('M14.500 7H20M17.200 4.300V9.800M4.500 17H9.500')),
 'preferences-desktop-sound': (risco('M4 9.500V14.500H7.500L12.500 19V5L7.500 9.500Z'),risco('M15.500 9Q17.500 12 15.500 15M18.300 6.500Q22 12 18.300 17.500')),
 'preferences-desktop-display': (MONITOR,risco('M6.500 12.500L10 8.500')),
 'preferences-desktop-display-randr': (MONITOR,risco('M8 10.200H16M10 8L7.800 10.200L10 12.400M14 8L16.200 10.200L14 12.400')),
 'preferences-desktop-gestures-screenedges': (caixa(3,4.5,18,15,2),risco('M7 12H15M12 9L15 12L12 15M18 7.500V16.500')),
 'preferences-desktop-accessibility': (anel(12,12,9),ponto(12,7.3,1.5)+risco('M7.500 10L12 11L16.500 10M12 11V14L9.500 18M12 14L14.500 18')),
 'preferences-desktop-touchscreen': (caixa(3,3.5,18,13,2),risco('M12 21V11.500M12 11.500A1.500 1.500 0 0 1 14 12V16L17 17V21')),
 'preferences-desktop-gestures-touch': (risco('M9 20V9A1.700 1.700 0 0 1 12.400 9V14L17 15.200V20'),risco('M4.500 5H16.500M14 2.500L16.500 5L14 7.500')),
 'preferences-desktop-tablet': (caixa(3,5,15,14,2),risco('M12 14L13 11L19 5L21 7L15 13Z')),
 # dispositivos
 'preferences-system-bluetooth': (risco('M7 7.500L17 16.500L12 21V3L17 7.500L7 16.500'),''),
 'preferences-system-disks': (caixa(3,12.5,18,7.5,2)+risco('M3.300 13.500L6.500 5H17.500L20.700 13.500'),ponto(17,16.300,1.4)+risco('M7 16.300H11')),
 'preferences-devices-printer': (risco('M7 9V3.500H17V9M7 17H4.500A1.500 1.500 0 0 1 3 15.500V10.500A1.500 1.500 0 0 1 4.500 9H19.500A1.500 1.500 0 0 1 21 10.500V15.500A1.500 1.500 0 0 1 19.500 17H17'),caixa(7,14,10,6.5,1)+ponto(17.5,11.800,1)),
 'preferences-desktop-thunderbolt': ('',risco('M13 3L5.500 13.500H11L10 21L18.500 10H12.500Z')),
 # rede
 'preferences-system-network': (risco('M2.500 9.500Q12 1.500 21.500 9.500M6 13.200Q12 8 18 13.200'),risco('M9.300 16.500Q12 14.500 14.700 16.500')+ponto(12,19.500,1.4)),
 'preferences-system-network-connection': (caixa(3,4,7,6,1.5)+caixa(14,14,7,6,1.5),risco('M10 7H17.500V14')),
 'preferences-system-network-proxy': (anel(5,12,2.5)+anel(19,12,2.5)+caixa(9,8.5,6,7,1.5),risco('M7.500 12H9M15 12H16.500')),
 'preferences-system-network-remote': (MONITOR,risco('M8 12.500L15 7.500M11.300 7.500H15V11')),
 'preferences-security-firewall': (caixa(3,5,18,14,1.5)+risco('M3 9.700H21M3 14.300H21'),risco('M12 5V9.700M7.500 9.700V14.300M16.500 9.700V14.300M12 14.300V19')),
 # aparência
 'preferences-desktop-wallpaper': (caixa(3,4.5,18,15,2)+risco('M3.500 17.500L9 11L13 15.500L15.500 13L20.500 18'),anel(16,8.700,1.600)),
 'preferences-desktop-theme-global': (risco('M4 4H17V9.500H4ZM17 6.500H20.500V12.500H11.500V15'),caixa(9.7,15,3.6,6,1)),
 'preferences-desktop-color': (risco('M12 3Q18.500 10 18.500 14.500A6.500 6.500 0 0 1 5.500 14.500Q5.500 10 12 3Z'),risco('M12 18A3.500 3.500 0 0 1 8.500 14.500')),
 'preferences-desktop-theme-applications': (JANELA,risco('M7 13H12M7 16H10')+caixa(14.5,12.5,3.5,3.5,1)),
 'preferences-desktop-plasma-theme': (caixa(3,4.5,18,15,2),risco('M6 16.300H8.500M11 16.300H13M15.500 16.300H18M3 13H21')),
 'preferences-desktop-theme-windowdecorations': (caixa(3,4.5,18,15,2),risco('M3 10H21')+ponto(12.5,7.300,1)+ponto(15.5,7.300,1)+ponto(18.3,7.300,1)),
 'preferences-desktop-icons': (caixa(4,4,6.5,6.5,1.5)+anel(16.8,7.300,3.300)+risco('M7.200 13.500L10.700 20H3.700Z'),caixa(13.5,13.5,6.5,6.5,1.5)),
 'preferences-desktop-cursors': (risco('M6 3.500V18L10 14.500H16Z'),risco('M12 16L14 20.500')),
 'emblem-music': (risco('M9 17.500V5.500L19 3.500V15.500'),anel(6.5,17.500,2.500)+anel(16.5,15.500,2.500)),
 'preferences-system-splash': (caixa(3,4.5,18,15,2),risco('M12 7.500L13.300 10.700L16.500 12L13.300 13.300L12 16.500L10.700 13.300L7.500 12L10.700 10.700Z')),
 'preferences-system-login': (risco('M6 21V6Q6 3 9 3H15Q18 3 18 6V21M3.500 21H20.500'),ponto(14.8,12.500,1.4)),
 'preferences-desktop-font': (risco('M3 18.500L8 5.500L13 18.500M4.800 14H11.200'),anel(17.3,15.300,3.200)+risco('M20.500 12V18.500')),
 'preferences-desktop-font-installer': (risco('M3.500 19L9.500 4L15.500 19M5.700 13.700H13.300'),risco('M18.500 5V11M15.500 8H21.500')),
 'preferences-desktop-animations': (anel(16,12,5),risco('M3 8H8.500M2.500 12H7.500M3 16H8.500')),
 # aplicativos e janelas
 'preferences-desktop-default-applications': (risco('M12 3.500L14.600 9L20.700 9.700L16.200 13.800L17.400 19.800L12 16.800L6.600 19.800L7.800 13.800L3.300 9.700L9.400 9Z'),''),
 'preferences-desktop-filetype-association': (risco('M13 21H5.500V3H13L18 8V10.500'),risco('M12 16H20.500M17.500 13L20.500 16L17.500 19')),
 'preferences-desktop-notification-bell': (risco('M5 17Q7 15 7 10.500A5 5 0 0 1 17 10.500Q17 15 19 17ZM12 3V5.500'),risco('M10 20Q12 21.500 14 20')),
 'preferences-system-windows': (risco('M8 8V4.500H21V14.500H16'),caixa(3,8,13,11.5,1.5)+risco('M3 11.500H16')),
 'preferences-system-windows-actions': (JANELA,risco('M9 14.300H16M13.500 11.800L16 14.300L13.500 16.800')),
 'preferences-system-tabbox': (caixa(7.5,5,9,14,1.5),risco('M4 8V16M20 8V16')),
 'preferences-desktop-effects': (risco('M4 20L14 10'),risco('M17 3V8M14.500 5.500H19.500M19.500 12V15M18 13.500H21M9.500 3.500V6.500M8 5H11')),
 'preferences-desktop-virtual': (caixa(3,4.5,18,15,2),risco('M12 4.500V19.500M3 12H21')),
 'preferences-desktop-activities': (anel(12,5.700,2.700)+anel(5.7,17,2.700)+anel(18.3,17,2.700),risco('M10.500 8.200L7.200 14.500M13.500 8.200L16.800 14.500M8.500 17H15.500')),
 # espaço de trabalho, segurança, idioma, sistema
 'preferences-desktop': (caixa(3,4.5,18,6,3)+caixa(3,13.5,18,6,3),ponto(18,7.500,1.7)+ponto(6,16.500,1.7)),
 'preferences-desktop-search': (anel(10.5,10.5,6.5),risco('M15.500 15.500L20.500 20.500')),
 'preferences-desktop-baloo': (risco('M11 21H5V3H13L18 8V9.500'),anel(15,15,3.500)+risco('M17.700 17.700L20.500 20.500')),
 'plasma-search': (caixa(3,4.5,18,7,3.5)+risco('M6 15.500H14M6 19H11'),risco('M7 8H12')),
 'preferences-security': (risco('M12 3L19.500 6V11.500Q19.500 18 12 21Q4.500 18 4.500 11.500V6Z'),risco('M8.700 12L11.200 14.500L15.500 9.700')),
 'preferences-desktop-user-password': (caixa(5,10.5,14,10,2)+risco('M8 10.500V7.500A4 4 0 0 1 16 7.500V10.500'),ponto(12,15.500,1.6)),
 'kwalletmanager': (risco('M18 7.500V5H5.500A2 2 0 0 0 5.500 9H20.500V20H5.500A2 2 0 0 1 3.500 18V7'),ponto(16.5,14.500,1.5)),
 'preferences-system-time': (anel(12,12,9),risco('M12 7V12L15.500 14')),
 'preferences-desktop-feedback': (risco('M3.500 5H20.500V16.500H11L6.500 20.500V16.500H3.500Z'),risco('M7.500 9H16.500M7.500 12.500H13')),
 'xorg': (GLOBO,risco('M8.500 8L15.500 16M15.500 8L8.500 16')),
 'preferences-desktop-locale': (risco('M5.500 21V3.500'),risco('M5.500 4.500Q9 2.500 12.500 4.500T19.500 4.500V13.500Q16 15.500 12.500 13.500T5.500 13.500')),
 'lighttable': (risco('M2.500 18H21.500M6.500 18A5.500 5.500 0 0 1 17.500 18'),risco('M12 5V8.500M4.500 9.500L6.700 11.500M19.500 9.500L17.300 11.500')),
 'preferences-system-power-management': (caixa(2.5,7,16.5,10,2)+risco('M21.500 10.500V13.500'),risco('M11.700 8.800L8.700 12.300H12.700L9.700 15.300')),
 'system-software-update': (risco('M19.800 9A8.500 8.500 0 0 0 4.200 9M4.200 15A8.500 8.500 0 0 0 19.800 15'),risco('M20.500 4.500V9H16M3.500 19.500V15H8')),
 'preferences-system-users': (anel(9,8,3.500)+risco('M2.500 20Q2.500 13.800 9 13.800Q15.500 13.800 15.500 20'),risco('M15.500 5A3.200 3.200 0 0 1 15.500 11.200M18 14.500Q21.500 15.800 21.500 20')),
 'preferences-desktop-user': (anel(12,8,4),risco('M4.500 20.500Q4.500 14.500 12 14.500Q19.500 14.500 19.500 20.500')),
 'ktip': (anel(12,12,9),risco('M12 11.200V16.500')+ponto(12,7.800,1.2)),
 'preferences-web-browser-shortcuts': (risco('M20.900 11A9 9 0 1 0 11 20.900M3.500 12H11M12 3Q7.500 7 7.500 12T10 19M12 3Q15 6 16 9.500'),anel(16,16,3.200)+risco('M18.400 18.400L21 21')),
 'preferences-system-session-services': (caixa(3.5,4,17,6.5,1.8)+caixa(3.5,13.5,17,6.5,1.8),ponto(7.2,7.300,1.2)+ponto(7.2,16.800,1.2)+risco('M11 7.300H17M11 16.800H17')),
 # usados também na bandeja e nos menus dos programas
 'redshift-status-on': (risco('M19.500 14.500A8.500 8.500 0 1 1 10 4A7 7 0 0 0 19.500 14.500Z'),risco('M17 3.500V8.500M14.500 6H19.500')),
 'drive-removable-media': (caixa(7,9,10,12,2)+risco('M9 9V3.500H15V9'),risco('M12 13V17')),
 'smartphone': (caixa(7,2.5,10,19,2.2),risco('M10.500 18.500H13.500')),
 'network-wireless-hotspot': (risco('M7.500 16.500A6.500 6.500 0 1 1 16.500 16.500'),anel(12,12,2)+risco('M12 14V20.500')),
 'system-run': (anel(12,12,9),risco('M10 8.200L16 12L10 15.800Z')),
 'tools-check-spelling': (risco('M3 13L6.500 4L10 13M4.200 10H8.800M13 4V13H16A2.500 2.500 0 0 0 16 8.300H13M13 4H15.500A2.200 2.200 0 0 1 15.500 8.300'),risco('M8.500 17.500L11.500 20.500L18.500 15.500')),
}
MENU.update(CONFIG)

# ---- Botões e menus do Dolphin, do Konsole e dos outros programas do KDE, também em scalable/menu.
DOC = risco('M6 3H14L19 8V21H6Z'); PASTA = risco('M3 19V5.500H9L11 8H21V19Z'); LUPA = anel(10.5,10.5,6.5)+risco('M15.500 15.500L20.500 20.500')
DOLPHIN = {
 'go-previous': (risco('M14.500 5L7.500 12L14.500 19'),''),'go-next': (risco('M9.500 5L16.500 12L9.500 19'),''),
 'go-up': (risco('M5 14.500L12 7.500L19 14.500'),''),'go-down': (risco('M5 9.500L12 16.500L19 9.500'),''),
 'go-home': (risco('M3.500 11.500L12 4L20.500 11.500M6 9.500V20H18V9.500'),risco('M10 20V14H14V20')),
 'application-menu': (risco('M4 7H20M4 17H20'),risco('M4 12H20')),
 'view-list-icons': (caixa(4,4,6.5,6.5,1.5)+caixa(13.5,13.5,6.5,6.5,1.5)+caixa(4,13.5,6.5,6.5,1.5),caixa(13.5,4,6.5,6.5,1.5)),
 'view-list-details': (risco('M9 6H20M9 12H20M9 18H20'),ponto(4.8,6,1.4)+ponto(4.8,12,1.4)+ponto(4.8,18,1.4)),
 'view-list-tree': (risco('M5 4V18H11M5 10H11'),risco('M14 10H20M14 18H20M8 4H17')),
 'view-split-left-right': (caixa(3,4.5,18,15,2),risco('M12 4.500V19.500')),
 'view-sort': (risco('M4 6H13M4 12H10M4 18H7'),risco('M17 5V19M13.500 15.500L17 19L20.500 15.500')),
 'view-filter': (risco('M3.500 5H20.500L14 13V19.500L10 17V13Z'),''),
 'view-preview': (risco('M2.500 12Q12 1.500 21.500 12Q12 22.500 2.500 12Z'),anel(12,12,3)),
 'view-refresh': (risco('M19.500 12A7.500 7.500 0 1 1 16.500 6'),risco('M17.500 2.500V6.800H13.200')),
 'view-fullscreen': (risco('M4 9V4H9M20 15V20H15'),risco('M15 4H20V9M9 20H4V15')),
 'zoom-in': (LUPA,risco('M10.500 7.800V13.200M7.800 10.500H13.200')),'zoom-out': (LUPA,risco('M7.800 10.500H13.200')),
 'list-add': (risco('M12 4.500V19.500M4.500 12H19.500'),''),'list-remove': (risco('M4.500 12H19.500'),''),
 'document-new': (DOC,risco('M12.500 11V17M9.500 14H15.500')),
 'folder-new': (PASTA,risco('M12 10.500V16.500M9 13.500H15')),
 'document-open': (risco('M3 19V5.500H9L11 8H18.500V11'),risco('M3 19L6.500 11H21.500L18 19Z')),
 'document-edit': (risco('M4 20L5 15.500L16 4.500L19.500 8L8.500 19Z'),risco('M13.500 7L17 10.500')),
 'document-save': (risco('M4 4H16.500L20 7.500V20H4Z'),risco('M8 4V8.500H15V4M8 20V13.500H16V20')),
 'document-save-as': (risco('M12 20H4V4H16.500L20 7.500V10.500M8 4V8.500H15V4'),risco('M13.500 20.500L14.300 17.500L19 12.800L21.200 15L16.500 19.700Z')),
 'document-properties': (DOC,risco('M12.500 11.500V17')+ponto(12.5,8.700,1.1)),
 'document-open-recent': (risco('M11 21H6V3H14L19 8V10.500'),anel(16.5,16.5,4.2)+risco('M16.500 14.500V16.700H18')),
 'document-revert': (DOC,risco('M9.500 12.500H14A2.200 2.200 0 0 1 14 17H11M11.500 10.500L9.500 12.500L11.500 14.500')),
 'document-print': (risco('M7 9V3.500H17V9M7 17H4.500A1.500 1.500 0 0 1 3 15.500V10.500A1.500 1.500 0 0 1 4.500 9H19.500A1.500 1.500 0 0 1 21 10.500V15.500A1.500 1.500 0 0 1 19.500 17H17'),caixa(7,14,10,6.5,1)),
 'edit-copy': (caixa(8,8,12,13,2),risco('M5 16H4V3H15V5')),
 'edit-cut': (risco('M8 15.500L17 3.500M16 15.500L7 3.500'),anel(6.3,17.8,2.700)+anel(17.7,17.8,2.700)),
 'edit-paste': (risco('M9 5H5V21H19V5H15'),caixa(9,3,6,4,1)+risco('M9 12H15M9 16H15')),
 'edit-delete': (risco('M4.500 6.500H19.500M6.500 6.500L7.500 21H16.500L17.500 6.500M9 6.500V3.500H15V6.500'),risco('M10.300 10.500V17M13.700 10.500V17')),
 'edit-rename': (risco('M9 6H3V18H9M16 6H21V18H16'),risco('M12.500 3.500V20.500M10.500 3.500H14.500M10.500 20.500H14.500')),
 'edit-undo': (risco('M5 9H14.500A5 5 0 0 1 14.500 19H8'),risco('M8.500 5L4.500 9L8.500 13')),
 'edit-redo': (risco('M19 9H9.500A5 5 0 0 0 9.500 19H16'),risco('M15.500 5L19.500 9L15.500 13')),
 'edit-find': (anel(10.5,10.5,6.5),risco('M15.500 15.500L20.500 20.500')),
 'edit-clear': (risco('M9 5H21V19H9L2.500 12Z'),risco('M12 9L17.500 15M17.500 9L12 15')),
 'edit-select-all': (risco('M4 8V4H8M16 4H20V8M20 16V20H16M8 20H4V16'),caixa(8,8,8,8,1)),
 'window-close': (risco('M6 6L18 18M18 6L6 18'),''),
 'window-new': (risco('M20 12V5.500H3V19.500H12M3 9.500H20'),risco('M17.500 15V21M14.500 18H20.500')),
 'tab-new': (risco('M2.500 19.500H21.500M5 19.500V7Q5 5 7 5H17Q19 5 19 7V19.500'),risco('M12 9V15M9 12H15')),
 'dialog-ok': (risco('M4.500 12.500L10 18L19.500 6.500'),''),
 'dialog-cancel': (anel(12,12,9),risco('M6 6L18 18')),
 'dialog-information': (anel(12,12,9),risco('M12 11.200V16.500')+ponto(12,7.800,1.2)),
 'help-contents': (anel(12,12,9)+anel(12,12,3.5),risco('M5.700 5.700L9.500 9.500M18.300 5.700L14.500 9.500M5.700 18.300L9.500 14.500M18.300 18.300L14.500 14.500')),
 'get-hot-new-stuff': (risco('M4 16V20.500H20V16'),risco('M12 3.500V15M7.500 10.500L12 15L16.500 10.500')),
 'tag-new': (risco('M3 4H11.500L20 12.500L12.500 20L3 11.500Z'),ponto(7.3,8.200,1.5)),
 'rating': ('', risco('M12 3.500L14.600 9L20.700 9.700L16.200 13.800L17.400 19.800L12 16.800L6.600 19.800L7.800 13.800L3.300 9.700L9.400 9Z').replace('/>', ' fill="currentColor"/>')), 'rating-unrated': (risco('M12 3.500L14.600 9L20.700 9.700L16.200 13.800L17.400 19.800L12 16.800L6.600 19.800L7.800 13.800L3.300 9.700L9.400 9Z'), ''),
 'drive-harddisk': (caixa(3,12.5,18,7.5,2)+risco('M3.300 13.500L6.500 5H17.500L20.700 13.500'),ponto(17,16.300,1.4)+risco('M7 16.300H11')),
 'media-optical': (anel(12,12,9),anel(12,12,2.500)),
 'media-eject': (risco('M12 5L20 14H4Z'),risco('M4 18.500H20')),
 'media-playback-start': (risco('M7 4.500L19 12L7 19.500Z'),''),'media-playback-pause': (risco('M8 5V19M16 5V19'),''),
 'bookmark-new': (risco('M14 3.500H6.500V20.500L12 16L17.500 20.500V11'),risco('M18 3V9M15 6H21')),
 'application-exit': (risco('M13 3.500H6V20.500H13'),risco('M10.500 12H20.500M17 8.500L20.500 12L17 15.500')),
 'dialog-scripts': (caixa(3,4.5,18,15,2),risco('M7 9.500L10 12L7 14.500M12.500 15H16.500')),  # "Abrir o terminal", no Dolphin
}
MENU.update(DOLPHIN)
MENU_IGUAIS = {  # outros nomes do mesmo desenho
 'application-menu': ['open-menu', 'overflow-menu', 'overflow-menu-left'], 'dialog-ok': ['dialog-ok-apply'], 'dialog-cancel': ['process-stop'],
 'window-close': ['dialog-close', 'tab-close'], 'document-open': ['document-open-folder'], 'configure': ['settings-configure'],
 'edit-delete': ['trash-empty'], 'document-properties': ['documentinfo'], 'edit-clear': ['edit-clear-all', 'edit-clear-locationbar-ltr', 'edit-clear-locationbar-rtl'],
 'drive-harddisk': ['drive-harddisk-root'], 'tag-new': ['tag'],
 'go-previous': ['arrow-left'], 'go-next': ['arrow-right'], 'go-up': ['arrow-up'], 'go-down': ['arrow-down'],
}

GRUPOS = {'places': 'Places', 'apps': 'Applications', 'mimetypes': 'MimeTypes'}
PROGRAMAS = {
 'gerenciador': ['system-file-manager', 'org.kde.dolphin', 'dolphin', 'nemo', 'org.gnome.Nautilus', 'com.system76.CosmicFiles'],
 'loja': ['plasmadiscover', 'org.kde.discover'],
 'terminal': ['utilities-terminal', 'org.kde.konsole', 'konsole'],
 'configuracoes': ['preferences-system', 'systemsettings', 'org.kde.systemsettings'],
 'iniciar': ['alpendre-iniciar'],  # porta do botão do menu
}
def desenhos_porta(s):
    return {'pasta': lambda n, p: porta(s, n, p), 'gerenciador': lambda p: porta(s, 'pasta', p, True),
      'loja': lambda p: porta_loja(s, p), 'terminal': lambda p: porta_term(s, p), 'configuracoes': lambda p: porta_conf(s, p),
      'lixeira': lambda p: porta_lixo(s, p, False), 'lixeira-cheia': lambda p: porta_lixo(s, p, True), 'computador': lambda p: porta_pc(s, p)}
DESENHOS = {
 **{e: desenhos_porta(s) for e, s in PORTAS.items()},
 'Telhado': {'pasta': telhado, 'gerenciador': lambda p: gerenciador(telhado, p), 'loja': telhado_loja, 'terminal': telhado_term, 'configuracoes': telhado_conf,
   'lixeira': lambda p: telhado_lixo(p, False), 'lixeira-cheia': lambda p: telhado_lixo(p, True), 'computador': telhado_pc},
 'Arco': {'pasta': com_destaque(arco), 'gerenciador': com_destaque(lambda p: gerenciador(arco, p)), 'loja': com_destaque(arco_loja), 'terminal': com_destaque(arco_term), 'configuracoes': com_destaque(arco_conf),
   'lixeira': com_destaque(lambda p: arco_lixo(p, False)), 'lixeira-cheia': com_destaque(lambda p: arco_lixo(p, True)), 'computador': com_destaque(arco_pc), 'iniciar': com_destaque(arco_iniciar)},
}
DESENHOS['Porta-Suave']['iniciar'] = lambda p: suave_iniciar(PORTAS['Porta-Suave'], p)
TAMANHOS = {'16': True, '22': True, '24': True, 'scalable': False}  # desenho simplificado?

def indice(estilo, escuro):
    # O breeze aparece aqui para o icones-completar (alpendre-kde-tema) não precisar mexer no arquivo.
    herda = 'AlpendreEscuro,Mint-Y-Blue,Cosmic,Pop,breeze-dark,breeze' if escuro else 'Alpendre,Mint-Y-Blue,Cosmic,Pop,breeze'
    nome = estilo.replace('-', ' ')
    l = ['[Icon Theme]', f'Name=Alpendre {nome}' + (' Escuro' if escuro else ''),
         f'Comment=Ícones do Alpendre OS, estilo {nome}' + (' (para temas escuros)' if escuro else ''),
         f'Inherits={herda},Adwaita,hicolor', 'Example=folder', 'FollowsColorScheme=true',
         'Directories=' + ','.join(f'{g}/{d}' for g in GRUPOS for d in TAMANHOS) + ',scalable/preferences']
    for g, d, simples in [(g, d, s) for g in GRUPOS for d, s in TAMANHOS.items()]:
        l += ['', f'[{g}/{d}]', f'Context={GRUPOS[g]}']
        l += [f'Size={d}', 'Type=Fixed'] if simples else ['Size=64', 'MinSize=32', 'MaxSize=512', 'Type=Scalable']
    # Links criados no computador pelo icones-completar (alpendre-kde-tema): sem eles, o KDE corta
    # "preferences-system-network" para "preferences-system" e mostra a engrenagem no lugar.
    l += ['', '[scalable/preferences]', 'Context=Applications', 'Size=32', 'MinSize=8', 'MaxSize=512', 'Type=Scalable']
    return '\n'.join(l) + '\n'

if __name__ == '__main__':
    saida = os.path.join(sys.argv[1], 'packages/alpendre-icones/raiz/usr/share/icons')
    shutil.rmtree(saida, ignore_errors=True)
    for estilo, desenhos in DESENHOS.items():
        t = f'{saida}/Alpendre-{estilo}'
        icones = [('places', nomes, lambda p, n=n: desenhos['pasta'](n, p)) for n, nomes in NOMES.items()]
        icones += [('apps', nomes, desenhos[n]) for n, nomes in PROGRAMAS.items() if n in desenhos]
        icones += [('places', nomes, desenhos[n]) for n, nomes in AREA.items()]
        icones += [('mimetypes', nomes, lambda p, n=n, ms=ms: documento(estilo, n, p, ms))
                   for ms, grupo in ((False, DOCUMENTOS), (True, DOCUMENTOS_MS)) for n, nomes in grupo.items()]
        for d, simples in TAMANHOS.items():
            for g, (arquivo, *links), fazer in icones:
                os.makedirs(f'{t}/{g}/{d}', exist_ok=True)
                with open(f'{t}/{g}/{d}/{arquivo}.svg', 'w') as f: f.write(fazer(simples))
                for i in links: os.symlink(f'{arquivo}.svg', f'{t}/{g}/{d}/{i}.svg')
        with open(f'{t}/index.theme', 'w') as f: f.write(indice(estilo, False))
        os.makedirs(f'{t}-Escuro')
        for g in GRUPOS: os.symlink(f'../Alpendre-{estilo}/{g}', f'{t}-Escuro/{g}')
        with open(f'{t}-Escuro/index.theme', 'w') as f: f.write(indice(estilo, True))
    for tema in ('Alpendre', 'AlpendreEscuro'):
        t = os.path.join(sys.argv[1], f'packages/alpendre-kde-tema/raiz/usr/share/icons/{tema}/scalable/menu')
        shutil.rmtree(t, ignore_errors=True); os.makedirs(t)
        for n in MENU:
            with open(f'{t}/{n}.svg', 'w') as f: f.write(icone_menu(n, tema == 'AlpendreEscuro'))
            for i in MENU_IGUAIS.get(n, ()): os.symlink(f'{n}.svg', f'{t}/{i}.svg')
