#!/usr/bin/env python3
"""Gera os temas de ícones do Alpendre OS: pastas e gerenciador de arquivos (pacote alpendre-icones).

Uso: python3 -I arte/gerar-icones.py <repo alpendre-componentes>
Só usa a biblioteca padrão do Python.

Três estilos, desenhados do zero com as cores do logo: Porta (o padrão), Telhado e Arco. Cada um sai
em dois temas, iguais nas pastas: o normal herda o resto dos ícones do tema Alpendre e o "Escuro"
herda do Alpendre Escuro (KDE). Onde eles não existem (Mint, Pop!_OS), herdam do tema da
distribuição. Cada ícone tem dois desenhos: o normal, de 32 pixels para cima, e um simplificado
para 16, 22 e 24.
"""
import os, re, shutil, sys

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

# Nomes que os sistemas procuram; o primeiro é o arquivo, os outros viram links para ele.
NOMES = {
 'pasta': ['folder', 'inode-directory'], 'documentos': ['folder-documents'],
 'downloads': ['folder-download', 'folder-downloads'], 'imagens': ['folder-pictures', 'folder-images'],
 'musica': ['folder-music', 'folder-sound'], 'videos': ['folder-videos', 'folder-video'],
 'pessoal': ['user-home', 'folder-home'], 'area-de-trabalho': ['user-desktop', 'folder-desktop'],
 'modelos': ['folder-templates'], 'publico': ['folder-publicshare', 'folder-public'],
}
GERENCIADOR = ['system-file-manager', 'org.kde.dolphin', 'dolphin', 'nemo', 'org.gnome.Nautilus', 'com.system76.CosmicFiles']
TAMANHOS = {'16': True, '22': True, '24': True, 'scalable': False}  # desenho simplificado?

def indice(estilo, escuro):
    # O breeze aparece aqui para o icones-completar (alpendre-kde-tema) não precisar mexer no arquivo.
    herda = 'AlpendreEscuro,Mint-Y-Blue,Cosmic,Pop,breeze-dark,breeze' if escuro else 'Alpendre,Mint-Y-Blue,Cosmic,Pop,breeze'
    l = ['[Icon Theme]', f'Name=Alpendre {estilo}' + (' Escuro' if escuro else ''),
         f'Comment=Ícones do Alpendre OS, estilo {estilo}' + (' (para temas escuros)' if escuro else ''),
         f'Inherits={herda},Adwaita,hicolor', 'Example=folder',
         'Directories=' + ','.join(f'{g}/{d}' for g in ('places', 'apps') for d in TAMANHOS)]
    for g, d, simples in [(g, d, s) for g in ('places', 'apps') for d, s in TAMANHOS.items()]:
        l += ['', f'[{g}/{d}]', 'Context=' + ('Places' if g == 'places' else 'Applications')]
        l += [f'Size={d}', 'Type=Fixed'] if simples else ['Size=64', 'MinSize=32', 'MaxSize=512', 'Type=Scalable']
    return '\n'.join(l) + '\n'

if __name__ == '__main__':
    saida = os.path.join(sys.argv[1], 'packages/alpendre-icones/raiz/usr/share/icons')
    shutil.rmtree(saida, ignore_errors=True)
    for estilo, desenhar in dict(Porta=porta, Telhado=telhado, Arco=arco).items():
        t = f'{saida}/Alpendre-{estilo}'
        icones = [('places', nomes, lambda p, n=n: desenhar(n, p)) for n, nomes in NOMES.items()]
        icones += [('apps', GERENCIADOR, lambda p: gerenciador(desenhar, p))]
        for d, simples in TAMANHOS.items():
            for g, (arquivo, *links), fazer in icones:
                os.makedirs(f'{t}/{g}/{d}', exist_ok=True)
                with open(f'{t}/{g}/{d}/{arquivo}.svg', 'w') as f: f.write(fazer(simples))
                for i in links: os.symlink(f'{arquivo}.svg', f'{t}/{g}/{d}/{i}.svg')
        with open(f'{t}/index.theme', 'w') as f: f.write(indice(estilo, False))
        os.makedirs(f'{t}-Escuro')
        for g in ('places', 'apps'): os.symlink(f'../Alpendre-{estilo}/{g}', f'{t}-Escuro/{g}')
        with open(f'{t}-Escuro/index.theme', 'w') as f: f.write(indice(estilo, True))
