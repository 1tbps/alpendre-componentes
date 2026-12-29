#!/usr/bin/env python3
"""Gera os temas de ícones do Alpendre OS: pastas, programas do sistema, lixeira, computador e documentos do Office (pacote alpendre-icones).

Uso: python3 -I arte/gerar-icones.py <repo alpendre-componentes>
Só usa a biblioteca padrão do Python.

Três estilos, desenhados do zero com as cores do logo: Porta (o padrão), Telhado e Arco. Cada um sai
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

def porta(n, p):
    d = lg('m','#bd8450','#7d4f2b')+lg('a','#4cabf0','#2b7cc4')+lg('l','#f9d879','#c98f22')
    w = 14 if p else 9
    b = f'<path d="M20 206V58Q20 42 36 42H92Q100 42 105 48L118 64H220Q236 64 236 80V206Z" fill="url(#m)" stroke="#2a1b10" stroke-width="{w}" stroke-linejoin="round"/>'
    if not p:
        b += '<path d="M36 58H88M130 78H206" stroke="#5e3a1d" stroke-width="4" stroke-linecap="round" opacity=".6"/>'
    b += f'<rect x="20" y="92" width="216" height="126" rx="14" fill="url(#a)" stroke="#16324d" stroke-width="{w}"/>'
    if not p:
        b += '<path d="M63 98V212M106 98V212M150 98V212M193 98V212" stroke="#1b5287" stroke-width="5"/>'
        b += '<path d="M72 106V204M115 106V150M159 106V204M202 128V182M30 108V180" stroke="#9ad6ff" stroke-width="5" stroke-linecap="round" opacity=".6"/>'
        for y in (112, 186):
            b += f'<path d="M184 {y}H238V{y+13}H184L174 {y+6.5}Z" fill="#5b6470" stroke="#1a1d22" stroke-width="5" stroke-linejoin="round"/><circle cx="200" cy="{y+6.5}" r="3" fill="#1a1d22"/><circle cx="220" cy="{y+6.5}" r="3" fill="#1a1d22"/>'
    if n == 'pasta':
        if p: b += '<circle cx="128" cy="155" r="25" fill="#f6cf6a" stroke="#4a3210" stroke-width="10"/>'
        else: b += '<g stroke="#4a3210" stroke-width="6"><circle cx="128" cy="164" r="24" fill="none" stroke-width="18"/><circle cx="128" cy="164" r="24" fill="none" stroke="url(#l)" stroke-width="8"/><circle cx="128" cy="136" r="14" fill="url(#l)"/></g><circle cx="124" cy="132" r="4" fill="#fff" opacity=".8"/>'
    else:
        # símbolo amarelo com o mesmo contorno marrom da argola
        t = 96 if p else 86
        b += contorno(n,128,155,t,'#4a3210',7) + simb(n,128,155,t,'#ffe08a')
    return svg(d, b)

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
    b = '<path d="M20 196V60Q20 42 38 42H90Q98 42 104 48L116 60H218Q236 60 236 78V196Z" fill="url(#v)"/>'
    if not p: b += '<rect x="36" y="74" width="184" height="60" rx="8" fill="#f4f8fc"/>'
    b += '<path d="M20 108Q20 90 38 90H218Q236 90 236 108V200Q236 218 218 218H38Q20 218 20 200Z" fill="url(#g)"/>'
    if not p: b += '<path d="M22 108Q22 92 38 92H218Q234 92 234 108" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="3"/>'
    if n == 'pasta':
        # mesma altura e mesmo centro dos outros símbolos, solta da base
        if p: b += '<path d="M94 192V144A34 34 0 0 1 162 144V192Q162 200 154 200H102Q94 200 94 192Z" fill="url(#r)"/><circle cx="144" cy="162" r="11" fill="#f6cf6a"/>'
        else: b += '<path d="M101 185V147A27 27 0 0 1 155 147V185Q155 190 150 190H106Q101 190 101 185Z" fill="url(#r)"/><circle cx="143" cy="160" r="6" fill="#f6cf6a"/>'
    else:
        b += simb(n,128,155,78 if not p else 100,'#174c80')
    return svg(d, b)

def gerenciador(desenhar, p):
    """Gerenciador de arquivos (Dolphin, Nemo...): a pasta do estilo com folhas saindo de dentro."""
    # onde começa a frente da pasta (as folhas entram logo atrás) e a cor do contorno das folhas
    frente, cor = {porta: ('<rect x="20" y="92"', '#2a1b10'), telhado: ('<path d="M22 96H234V204', '#8a351f'),
                   arco: ('<path d="M20 108Q20 90', '#5b86ad')}[desenhar]
    c = f'stroke="{cor}" stroke-width="{10 if p else 7}" stroke-linejoin="round"'
    folhas = f'<rect x="124" y="26" width="84" height="110" rx="8" fill="#ffd166" transform="rotate(7 166 80)" {c}/>'
    folhas += f'<rect x="50" y="18" width="96" height="120" rx="8" fill="#fbfdff" transform="rotate(-6 100 80)" {c}/>'
    if not p: folhas += '<path d="M66 40H112M66 56H100" stroke="#9fb4c8" stroke-width="6" stroke-linecap="round" transform="rotate(-6 100 80)"/>'
    s = desenhar('pasta', p).replace('<rect x="36" y="74" width="184" height="60" rx="8" fill="#f4f8fc"/>', '')  # papel do Arco
    assert s.count(frente) == 1
    return s.replace(frente, folhas + frente)

# Programas: Discover (sacola), Konsole (terminal) e Configurações (engrenagem)
ESC,AZ,VER='#2a1b10','#16324d','#8a351f'

def engrenagem(R,r,n=8,cx=128,cy=128):
    pts=[]
    for i in range(n):
        a=2*math.pi*i/n-math.pi/2; p=math.pi/n
        for da,q in ((-.62*p,r),(-.40*p,R),(.40*p,R),(.62*p,r)): pts.append((cx+q*math.cos(a+da),cy+q*math.sin(a+da)))
    return 'M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)+'Z'
MAD=lg('m','#bd8450','#7d4f2b'); PAZ=lg('a','#4cabf0','#2b7cc4'); LAT=lg('l','#f9d879','#c98f22')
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
# ---- Porta
def porta_loja(p):
    w=13 if p else 9
    b=f'<path d="M84 84V66A44 44 0 0 1 172 66V84" fill="none" stroke="{ESC}" stroke-width="{30 if p else 25}" stroke-linecap="round"/><path d="M84 84V66A44 44 0 0 1 172 66V84" fill="none" stroke="#e9b548" stroke-width="{12 if p else 10}" stroke-linecap="round"/>'
    b+=f'<path d="M38 74H218L232 218Q233 236 216 236H40Q23 236 24 218Z" fill="url(#a)" stroke="{AZ}" stroke-width="{w}" stroke-linejoin="round"/>'
    if not p: b+='<path d="M78 112L72 230M128 112V230M178 112L184 230" stroke="#1b5287" stroke-width="5"/><path d="M52 122L45 216M194 122L200 216" stroke="#9ad6ff" stroke-width="5" stroke-linecap="round" opacity=".6"/>'
    b+=f'<path d="M38 74H218L221 106H35Z" fill="url(#m)" stroke="{ESC}" stroke-width="{w}" stroke-linejoin="round"/>'
    return svg(MAD+PAZ,b+grade(128,170,34 if p else 32,14 if p else 13,'#ffe08a','#ffffff','#4a3210',8 if p else 6))
def porta_term(p):
    w=13 if p else 9
    b=f'<rect x="20" y="28" width="216" height="180" rx="16" fill="url(#m)" stroke="{ESC}" stroke-width="{w}"/><rect x="10" y="204" width="236" height="26" rx="8" fill="#a86f40" stroke="{ESC}" stroke-width="{w}"/>'
    b+=f'<rect x="44" y="52" width="168" height="130" rx="8" fill="url(#s)" stroke="{AZ}" stroke-width="{8 if p else 6}"/>'
    if not p: b+='<path d="M34 60V176M222 60V176" stroke="#5e3a1d" stroke-width="4" stroke-linecap="round" opacity=".6"/>'
    return svg(MAD+TELA,b+prompt('#ffd166','#5cb8ff',p))
def prompt(c1,c2,p,dy=0):
    w=20 if p else 15
    return f'<path d="M70 {86+dy}L104 {116+dy}L70 {146+dy}" fill="none" stroke="{c1}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/><path d="M126 {148+dy}H176" stroke="{c2}" stroke-width="{w}" stroke-linecap="round"/>'
def porta_conf(p):
    w=13 if p else 9
    b=f'<path d="{engrenagem(116,90)}" fill="url(#l)" stroke="#4a3210" stroke-width="{w}" stroke-linejoin="round"/>'
    b+=f'<circle cx="128" cy="128" r="60" fill="url(#a)" stroke="{AZ}" stroke-width="{w}"/>'
    if not p: b+='<path d="M98 80V176M128 72V184M158 80V176" stroke="#1b5287" stroke-width="5"/><path d="M84 104V152M112 84V172M142 84V172" stroke="#9ad6ff" stroke-width="4" stroke-linecap="round" opacity=".6"/>'
    b+=f'<circle cx="128" cy="128" r="{24 if p else 21}" fill="#f6cf6a" stroke="#4a3210" stroke-width="{10 if p else 7}"/>'
    if not p: b+='<circle cx="122" cy="121" r="5" fill="#fff" opacity=".8"/>'
    return svg(LAT+PAZ,b)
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
    b=f'<path d="{engrenagem(114,90)}" fill="url(#v)" stroke="#1f5c96" stroke-width="10" stroke-linejoin="round"/><circle cx="128" cy="128" r="72" fill="url(#g)"/>'
    b+=f'<circle cx="128" cy="128" r="{34 if p else 31}" fill="#174c80"/><circle cx="128" cy="128" r="{15 if p else 12}" fill="#f6cf6a"/>'
    return svg(CEU+ESCU,b)

# Área de trabalho: Lixeira (vazia e cheia) e Meu computador
CORPO='M44 90H212L197 222Q195 238 180 238H76Q61 238 59 222Z'
def papel_lixo(cor,p):
    c=f'stroke="{cor}" stroke-width="{10 if p else 7}" stroke-linejoin="round"'
    b=f'<path d="M140 110L150 34L206 44L196 110Z" fill="#ffd166" {c}/><path d="M58 110L50 46L104 30L124 110Z" fill="#fbfdff" {c}/><path d="M98 110L92 62L118 40L152 54L160 110Z" fill="#dfeaf4" {c}/>'
    if not p: b+='<path d="M66 60L94 52M69 74L90 68" stroke="#9fb4c8" stroke-width="6" stroke-linecap="round"/><path d="M118 42L124 72L150 58" fill="none" stroke="#9fb4c8" stroke-width="5" stroke-linejoin="round"/>'
    return b
def porta_lixo(p,cheia):
    w=13 if p else 9
    b=papel_lixo(ESC,p) if cheia else ''
    b+=f'<path d="{CORPO}" fill="url(#a)" stroke="{AZ}" stroke-width="{w}" stroke-linejoin="round"/>'
    if not p:
        b+='<path d="M86 122L94 232M128 122V232M170 122L162 232" stroke="#1b5287" stroke-width="5"/><path d="M62 128L72 214M100 128L105 178M182 128L175 200" stroke="#9ad6ff" stroke-width="5" stroke-linecap="round" opacity=".6"/>'
        b+='<path d="M54 178H202L200 194H56Z" fill="#5b6470" stroke="#1a1d22" stroke-width="5" stroke-linejoin="round"/>'+''.join(f'<circle cx="{x}" cy="186" r="3.500" fill="#1a1d22"/>' for x in (72,107,149,184))
    b+=f'<rect x="32" y="{84}" width="192" height="30" rx="9" fill="url(#m)" stroke="{ESC}" stroke-width="{w}"/>'
    if not cheia:
        b+=f'<path d="M48 84Q52 50 88 50H168Q204 50 208 84Z" fill="url(#m)" stroke="{ESC}" stroke-width="{w}" stroke-linejoin="round"/>'
        if not p: b+='<path d="M78 66H122M142 72H182" stroke="#5e3a1d" stroke-width="4" stroke-linecap="round" opacity=".6"/>'
        b+=f'<circle cx="128" cy="36" r="{17 if p else 15}" fill="url(#l)" stroke="#4a3210" stroke-width="{10 if p else 7}"/>'
    return svg(MAD+PAZ+LAT,b)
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
    b=papel_lixo('#5b86ad',p) if cheia else ''
    b+=f'<path d="{CORPO}" fill="url(#g)"/>'
    b+='<path d="M94 136L100 206M128 136V206M162 136L156 206" stroke="#174c80" stroke-width="%d" stroke-linecap="round"/>'%(18 if p else 13)
    if not cheia: b+=f'<path d="M50 84A78 60 0 0 1 206 84Z" fill="url(#v)"/><circle cx="128" cy="56" r="{12 if p else 9}" fill="#f6cf6a"/>'
    b+='<rect x="32" y="82" width="192" height="26" rx="13" fill="#1f5c96"/>'
    if not p: b+='<path d="M46 90H210" stroke="#8fd0ff" stroke-width="4" stroke-linecap="round" opacity=".6"/>'
    return svg(CEU+ESCU,b)
CEUZ=lg('q','#bfe4ff','#6db9f0')
def portinha(x,y,h,fundo,bat,p):
    """Porta em arco de altura h com base centrada em x,y."""
    l=h*.36
    b=f'<path d="M{x-l:.1f} {y}V{y-h+l:.1f}A{l:.1f} {l:.1f} 0 0 1 {x+l:.1f} {y-h+l:.1f}V{y}Z" fill="{fundo}"'+(f' stroke="{bat}" stroke-width="{11 if p else 9}" stroke-linejoin="round"' if bat else '')+'/>'
    if not p and bat: b+=f'<path d="M{x-l*.33:.1f} {y-h+l*.5:.1f}V{y-3}M{x+l*.33:.1f} {y-h+l*.5:.1f}V{y-3}" stroke="#1b5287" stroke-width="3.5"/>'
    return b+f'<circle cx="{x+l*.5:.1f}" cy="{y-h*.42:.1f}" r="{8 if p else 5.5}" fill="#f6cf6a"/>'
def porta_pc(p):
    w=13 if p else 9
    b=f'<path d="M106 178H150L158 216H98Z" fill="#a86f40" stroke="{ESC}" stroke-width="{w}" stroke-linejoin="round"/><rect x="66" y="212" width="124" height="24" rx="8" fill="#a86f40" stroke="{ESC}" stroke-width="{w}"/>'
    b+=f'<rect x="14" y="24" width="228" height="162" rx="16" fill="url(#m)" stroke="{ESC}" stroke-width="{w}"/><rect x="38" y="47" width="180" height="116" rx="7" fill="url(#q)" stroke="{AZ}" stroke-width="{8 if p else 6}"/>'
    if not p: b+='<path d="M50 74L70 58M50 94L90 60" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".7"/>'
    return svg(MAD+PAZ+CEUZ,b+portinha(128,159,88,'url(#a)','#7d4f2b',p))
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
PAPEL = {  # papel, contorno, dobra (no Arco, a dobra tem a cor do tipo) e contorno do selo
 'porta': ('#fffdf8', '#4a3018', '#a86f40', '#4a3018'), 'telhado': ('#fff6e4', '#8a5a32', '#cf6636', '#8a5a32'),
 'arco': ('#f4f9ff', '#7fa6cc', None, '#ffffff')}
def documento(estilo, n, p, ms=False):
    """Folha clara com um selo na cor do tipo; pouco mais alta que a pasta, para não pesar ao lado dela.
    Nos arquivos do Microsoft Office (ms), o selo tem a letra e a folha, o conteúdo na cor do tipo."""
    papel, lin, cor_dobra, lin_selo = PAPEL[estilo]; w = 12 if p else 7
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
    s += f'<rect x="{x}" y="{y}" width="{q}" height="{q}" rx="{18 if ms else 20}" fill="url(#k)" stroke="{lin_selo}" stroke-width="{9 if p else 7}"/>'
    return svg(lg('k', a, b), s + simb(simbolo, x+q/2, y+q/2, q*(.62 if ms else .6), '#ffffff'))

# Nomes que os sistemas procuram; o primeiro é o arquivo, os outros viram links para ele.
NOMES = {
 'pasta': ['folder', 'inode-directory'], 'documentos': ['folder-documents'],
 'downloads': ['folder-download', 'folder-downloads'], 'imagens': ['folder-pictures', 'folder-images'],
 'musica': ['folder-music', 'folder-sound'], 'videos': ['folder-videos', 'folder-video'],
 'pessoal': ['user-home', 'folder-home'], 'area-de-trabalho': ['user-desktop', 'folder-desktop'],
 'modelos': ['folder-templates'], 'publico': ['folder-publicshare', 'folder-public'],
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
GRUPOS = {'places': 'Places', 'apps': 'Applications', 'mimetypes': 'MimeTypes'}
PROGRAMAS = {
 'gerenciador': ['system-file-manager', 'org.kde.dolphin', 'dolphin', 'nemo', 'org.gnome.Nautilus', 'com.system76.CosmicFiles'],
 'loja': ['plasmadiscover', 'org.kde.discover'],
 'terminal': ['utilities-terminal', 'org.kde.konsole', 'konsole'],
 'configuracoes': ['preferences-system', 'systemsettings', 'org.kde.systemsettings'],
}
DESENHOS = {
 porta: {'loja': porta_loja, 'terminal': porta_term, 'configuracoes': porta_conf,
  'lixeira': lambda p: porta_lixo(p, False), 'lixeira-cheia': lambda p: porta_lixo(p, True), 'computador': porta_pc,
  'documento': lambda n, p, ms: documento('porta', n, p, ms)},
 telhado: {'loja': telhado_loja, 'terminal': telhado_term, 'configuracoes': telhado_conf,
  'lixeira': lambda p: telhado_lixo(p, False), 'lixeira-cheia': lambda p: telhado_lixo(p, True), 'computador': telhado_pc,
  'documento': lambda n, p, ms: documento('telhado', n, p, ms)},
 arco: {'loja': arco_loja, 'terminal': arco_term, 'configuracoes': arco_conf,
  'lixeira': lambda p: arco_lixo(p, False), 'lixeira-cheia': lambda p: arco_lixo(p, True), 'computador': arco_pc,
  'documento': lambda n, p, ms: documento('arco', n, p, ms)},
}
TAMANHOS = {'16': True, '22': True, '24': True, 'scalable': False}  # desenho simplificado?

def indice(estilo, escuro):
    # O breeze aparece aqui para o icones-completar (alpendre-kde-tema) não precisar mexer no arquivo.
    herda = 'AlpendreEscuro,Mint-Y-Blue,Cosmic,Pop,breeze-dark,breeze' if escuro else 'Alpendre,Mint-Y-Blue,Cosmic,Pop,breeze'
    l = ['[Icon Theme]', f'Name=Alpendre {estilo}' + (' Escuro' if escuro else ''),
         f'Comment=Ícones do Alpendre OS, estilo {estilo}' + (' (para temas escuros)' if escuro else ''),
         f'Inherits={herda},Adwaita,hicolor', 'Example=folder',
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
    for estilo, desenhar in dict(Porta=porta, Telhado=telhado, Arco=arco).items():
        t = f'{saida}/Alpendre-{estilo}'
        icones = [('places', nomes, lambda p, n=n: desenhar(n, p)) for n, nomes in NOMES.items()]
        icones += [('apps', nomes, DESENHOS[desenhar].get(n) or (lambda p: gerenciador(desenhar, p))) for n, nomes in PROGRAMAS.items()]
        icones += [('places', nomes, DESENHOS[desenhar][n]) for n, nomes in AREA.items()]
        icones += [('mimetypes', nomes, lambda p, n=n, ms=ms: DESENHOS[desenhar]['documento'](n, p, ms))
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
