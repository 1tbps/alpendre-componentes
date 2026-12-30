"""Gera os cursores do Alpendre: Madeira, Tesouro, Sóbrio (Claro e Escuro) e Gelatina (em 8 cores). 12 temas, 27 formas.

Uso (na raiz do alpendre-componentes):
  python3 arte/gerar-cursores.py linux [estilo ...]             refaz os temas em packages/alpendre-cursores
  python3 arte/gerar-cursores.py windows <pasta> [estilo ...]   esquemas .cur/.ani e instalar.inf, para Windows 10 e 11
Sem estilo, faz todos. Exemplo de estilo: "Gelatina Azul".

Precisa de numpy, scipy, pillow e de node com playwright (Chromium).
Cada forma vira um mapa de altura; o material (madeira, ouro com pedra, gelatina) é iluminado por cima.
A mão é uma luva branca, com o punho no material do tema.
"""
import os, shutil, struct, subprocess, sys, tempfile
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageChops
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as G
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONES = f"{R}/packages/alpendre-cursores/raiz/usr/share/icons"
K = 8; N = 64*K          # desenho em 512x512, sobre uma grade de 64
SETA=('M12 9V46L21 38.500L28.500 54.500L37.500 50.500L30.500 35L44 33Z',7)
DUP=[('M18 32H46',7.5),('M18.500 22.500L9 32L18.500 41.500Z',6),('M45.500 22.500L55 32L45.500 41.500Z',6)]
IB=[('M32 15V49',5.6),('M24 11.500Q30 11.500 32 15.500Q34 11.500 40 11.500',5.4),('M24 52.500Q30 52.500 32 48.500Q34 52.500 40 52.500',5.4)]
AN=lambda x,y,r,w:(f'M{x-r} {y}A{r} {r} 0 1 1 {x+r} {y}A{r} {r} 0 1 1 {x-r} {y}',w)
MAO=[('M24 41Q24 37 34 37Q46 37 47 43Q47 49 41 50H29Q24 48 24 41Z',9)]
# camada: tipo (n material, r vermelho, g giro, w branco), partes (cada uma ganha volume separado) e extras
def cam(tipo,*partes,**x): return dict(tipo=tipo,partes=partes,**x)
PUNHO=cam('n',[('M26 57.200H44',7)]); S=cam('n',[SETA])
def lupa(sinal): return [cam('w',[('M26 26V26.100',26)],risco=(sinal,4.6)),cam('n',[AN(26,26,15,6.5),('M39.500 39.500L52 52',9)])]
# nome: (ponto de clique, camadas)
F={
 'seta':((10,7),[S]),
 'mao':((26,6),[cam('w',[('M26 11.500V38',12)],[('M38 31V38',12)],[('M48 34V40',11)],[('M12.500 34.500Q16 41 24 45',11)],MAO,risco=('M32 40.500V46M39.500 41V46',1.5)),PUNHO]),
 'trabalhando':((10,7),[S,cam('g',[AN(50,16,7.5,5.4)],giro=(50,16,7.5))]),
 'espera':((32,32),[cam('g',[AN(32,32,18,10.5)],giro=(32,32,18))]),
 'texto':((32,32),[cam('n',IB)]),
 'texto-vertical':((32,32),[cam('n',IB,rot=90)]),
 'mover':((32,32),[cam('n',[('M32 16V48M16 32H48',6),('M25 14.500L32 8L39 14.500Z',5.5),('M25 49.500L32 56L39 49.500Z',5.5),('M14.500 25L8 32L14.500 39Z',5.5),('M49.500 25L56 32L49.500 39Z',5.5)])]),
 'agarrar':((35,32),[cam('w',[('M22 15.500L27 38',11.5)],[('M35.500 11.500V38',11.5)],[('M49 16.500L44.500 38',11.5)],[('M9.500 33.500Q14 41 24 45',11)],MAO,risco=('M29.500 39.500L30.500 45.500M35.800 39V45.500M42 39.500L41 45.500',1.5)),PUNHO]),
 'segurar':((35,36),[cam('w',[('M24.500 31.500V40',12)],[('M35.500 29.500V40',12)],[('M46.500 32V41',11.5)],MAO,[('M16 41.500Q20 45.500 28 45',10.5)],risco=('M36 40V45.500M42.500 40V45.500',1.5)),PUNHO]),
 'largura':((32,32),[cam('n',DUP)]),
 'altura':((32,32),[cam('n',DUP,rot=90)]),
 'diagonal':((32,32),[cam('n',DUP,rot=45)]),
 'diagonal-2':((32,32),[cam('n',DUP,rot=-45)]),
 'coluna':((32,32),[cam('n',DUP+[('M32 14V50',7.5)])]),
 'linha':((32,32),[cam('n',DUP+[('M32 14V50',7.5)],rot=90)]),
 'acima':((32,8),[cam('n',[('M32 24V53',9),('M20 26L32 11L44 26Z',6)])]),
 'caneta':((10.5,53.5),[cam('n',[('M23.500 40.500L47 17',12)]),cam('w',[('M11.500 52.500L16.500 38.500L25.500 47.500Z',3)],risco=('M11 53L13.500 50.500',4.5))]),
 'precisao':((32,32),[cam('n',[('M32 9V23M32 41V55M9 32H23M41 32H55M32 32V32.100',5.2)])]),
 'celula':((32,32),[cam('n',[('M32 14V50M14 32H50',9.5)])]),
 'proibido':((32,32),[cam('r',[AN(32,32,19,8.5),('M19 19L45 45',8.5)])]),
 'nao-soltar':((10,7),[S,cam('r',[AN(50,16,7.8,4.2),('M45 11L55 21',4.2)])]),
 'copiar':((10,7),[S,cam('n',[('M50 8.500V24.500M42 16.500H58',5.8)])]),
 'atalho':((10,7),[S,cam('n',[('M44 26Q44 15 52 15',5),('M51.500 9.500L57.500 15L51.500 20.500Z',4)])]),
 'menu':((10,7),[S,cam('n',[('M44 7.500H57M44 16H57M44 24.500H57',4.4)])]),
 'ajuda':((10,7),[S,cam('n',[('M44 13.500Q44.500 8 50.500 8Q57 8 57 14Q57 18.500 51 21V23.500',5.6),('M51 32V32.100',6.6)])]),
 'zoom-mais':((26,26),lupa('M26 19.500V32.500M19.500 26H32.500')),
 'zoom-menos':((26,26),lupa('M19.500 26H32.500')),
}
def mascaras():
    """Desenha as partes em branco sobre preto, no Chromium. Devolve {forma: [(partes, risco)]}."""
    svgs=[]
    tr=lambda d,w:f'<path d="{d}" fill="{"#fff" if "Z" in d else "none"}" stroke="#fff" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
    for _,cams in F.values():
        for c in cams:
            for p in list(c['partes'])+([[c['risco']]] if 'risco' in c else []):
                svgs.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{N}" height="{N}" viewBox="0 0 64 64" style="display:block"><g transform="rotate({c.get("rot",0)} 32 32)">'+''.join(tr(*x) for x in p)+'</g></svg>')
    with tempfile.TemporaryDirectory() as t:
        open(f'{t}/m.html','w').write('<body style="margin:0;background:#000">'+''.join(svgs))
        js="const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:%d,height:%d}});await p.goto('file://%s/m.html');for(let i=0;i<%d;i++){await p.evaluate(y=>scrollTo(0,y),i*%d);await p.screenshot({path:`%s/m${i}.png`})}await b.close()})()"%(N,N,t,len(svgs),N,t)
        subprocess.run(['node','-e',js],check=True)
        ms=iter([np.asarray(Image.open(f'{t}/m{i}.png').convert('L'))/255. for i in range(len(svgs))])
    return {n:[([next(ms) for _ in c['partes']],next(ms) if 'risco' in c else None) for c in cams] for n,(_,cams) in F.items()}
Y,X=np.mgrid[0:N,0:N]/K
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mix(a,b,t): return a+(np.asarray(b)-a)*t[...,None]
def rgb(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)])/255.
def luz(h,L):
    gy,gx=np.gradient(h,1/K); n=np.stack([-gx,-gy,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    L=np.array(L,float); L/=np.linalg.norm(L); H=L+[0,0,1]; H/=np.linalg.norm(H)
    return np.clip(n@L,0,1), np.clip(n@H,0,1)
def rampa(t,cores):
    t=np.clip(t,0,1)*(len(cores)-1); c=[rgb(x) for x in cores]
    return np.stack([np.interp(t,range(len(c)),[q[i] for q in c]) for i in range(3)],-1)
def cup(x,R): t=np.clip(x/R,0,1); return R*np.sqrt(1-(1-t)**2)
VERM=['#5e0710','#a50f18','#dc2430','#ff5a55','#ffa79a']
def madeira(d,tipo,p):
    M=float(d.max()); h=G(cup(d,min(4.6,M)),K*.75)*.62
    # veios próprios: linhas largas e macias, quase paralelas, com um nó
    u=X*.9+Y*.42+2.0*np.sin(Y*.12+.5)+.9*np.sin(X*.15+Y*.1); u=u+5*np.exp(-((X-22)**2+((Y-30)*.6)**2)/60)
    v1=.5+.5*np.sin(u*.98); v2=.5+.5*np.sin(u*2.6+1.3)
    df,sp=luz(h,(-.45,-.7,1))
    pal=['#f7bd84','#e69a5c','#cf7c44','#b46338'] if tipo!='r' else ['#ff8f7c','#ee5f50','#d2403a','#ab2c2e']
    c=rampa((X*.3+Y*.7)/62,pal)*(1-.15*v1**3)[...,None]*(1-.05*v2)[...,None]
    c=c*(.50+.66*df)[...,None]+(G(sp**22,K*.25)*.26)[...,None]*rgb('#fff0d8')
    return c,'#7a4424' if tipo!='r' else '#7a1a1c'
def tesouro(d,tipo,p):
    M=float(d.max()); a=min(1.9 if p else 1.6,M*(.36 if p and M<3.6 else .5))   # tamanho pequeno: moldura fina, para a pedra aparecer
    au=1-ss(a-.2,a+.2,d)
    r=np.clip(d/a,0,1); h=G(np.where(d<a,np.sin(np.pi*r)*a*.42,0),K*.28)
    df,sp=luz(h,(-.5,-.75,.95))
    ouro=rampa(.10+.92*df,['#b87a22','#dba03a','#f4c65c','#ffe08e','#fff2c4'])+(G(sp**24,K*.15)*.22)[...,None]
    pal=(['#075a58','#0b7a72','#149885','#4cc9b0'] if p and M<3.6 else ['#0c7a74','#12988a','#2bb8a2','#7fe0c8']) if tipo!='r' else ['#a31c2c','#c92f3a','#e6504f','#ff9a8c']
    hp=G(cup(np.clip(d-a,0,99),max(M-a,1.2)),K*1.1)*.42; dg,sg=luz(hp,(-.4,-.75,.9))
    g=rampa(.95-Y/64*.62-(1-dg)*.9+.05,pal)
    g=g+(G(sg**30,K*.4)*.22)[...,None]; g=g*(1-.22*np.exp(-np.clip(d-a,0,99)/.8))[...,None]
    return mix(g,ouro,au),'#8f5f18'
CORES={'Verde':(['#0a4d0c','#15860f','#2fb514','#6fdc26','#b4f552'],'#07380a'),'Turquesa':(['#04494d','#078088','#12b3b5','#4be0d8','#b4fff2'],'#033437'),
 'Azul':(['#0b2a78','#1450bd','#2580ee','#62b2ff','#bfe4ff'],'#081e55'),'Roxo':(['#34106f','#5b22b0','#8644e2','#b483ff','#e2ccff'],'#260b52'),
 'Rosa':(['#7a0b4e','#bd1a7c','#ec3fa4','#ff85c8','#ffcdea'],'#560636'),'Vermelho':(VERM,'#4a0510'),
 'Laranja':(['#8a3a00','#dc6a00','#ff8300','#ff8608','#ffd394'],'#5a2600'),'Amarelo':(['#7d5200','#c48a04','#f2bd16','#ffdf52','#fff6b4'],'#5a3b00')}
def gelatina(cor):
    def f(d,tipo,p):
        pal,bo=CORES['Vermelho' if tipo=='r' else cor]
        M=float(d.max()); h=G(cup(d,max(M,2.)),K*(.8 if M<6 else 1.9))*.92
        df,sp=luz(h,(.35,-.75,.8)); c=rampa(.10+.78*df**1.2,pal)
        d2,_=luz(h,(-.5,.75,.45)); c=c+(np.clip(d2-.55,0,1)*.8)[...,None]*rgb(pal[4])
        return mix(c,rgb('#ffffff'),G(ss(.950,.988,sp),K*.2)*.92),bo
    return f
def luva(ps,d):
    """Luva branca macia: cada dedo é um volume, juntado com transição suave."""
    hs=[G(cup(edt(p>.5)/K,min(6.,(edt(p>.5)/K).max())),K*.45) for p in ps]
    h=np.log(sum(np.exp(1.5*x) for x in hs))/1.5; h=G(h,K*.3)*.72
    df,sp=luz(h,(-.4,-.7,1.)); c=rampa(.02+1.02*df,['#66789a','#93a4bf','#cdd8e6','#f8fbff','#ffffff'])
    return c
def sobrio(corpo,borda):
    """Cor lisa, só com um degradê leve de cima para baixo."""
    def f(d,tipo,p):
        pal={'r':['#c65550','#a63c3a'],'g':['#56606d','#343c47']}.get(tipo,corpo)   # o giro é sempre grafite, para aparecer
        return rampa(Y/64,pal),borda
    return f
MAT={'Madeira':madeira,'Tesouro':tesouro,'Sóbrio Claro':sobrio(['#ffffff','#e9edf2'],'#343c47'),'Sóbrio Escuro':sobrio(['#56606d','#343c47'],'#ffffff'),**{'Gelatina '+c:gelatina(c) for c in CORES}}
CONTORNO={'Madeira':'#5a2f14','Tesouro':'#6b430c','Sóbrio Claro':'#343c47','Sóbrio Escuro':'#343c47'}     # o da luva e o dos tamanhos pequenos
def sobre(b,c,a): a=np.clip(a,0,1)[...,None]; return np.concatenate([c*a,a],-1)+b*(1-a)
def tam(im,t): return im.resize((t,t),Image.BOX if N%t==0 else Image.LANCZOS).convert('RGBA')
def base():
    """O que não depende do material, calculado uma vez só."""
    o={}
    for n,L in mascaras().items():
        P=[]
        for c,(ps,risco) in zip(F[n][1],L):
            u=np.maximum.reduce(ps); d=edt(u>.5)/K; P.append((c,risco,d,edt(u<=.5)/K,luva(ps,d) if c['tipo']=='w' else None))
        o[n]=(P,np.minimum.reduce([p[3] for p in P]))
    return o
def desenhar(B,e,n,p):
    """Quadros de um cursor. p: versão reforçada para 24 e 32 pixels."""
    P,halo=B[n]; mat=MAT[e]; mao=P[0][0]['tipo']=='w'; liso=e.startswith('Sóbrio'); escuro=e=='Sóbrio Escuro' and n not in('mao','agarrar','segurar')
    fio=e=='Tesouro'      # contorno de fora bem fino: a moldura de ouro já faz o papel dele
    o=(2.6 if p else 1.9) if e=='Sóbrio Claro' else (1.5 if mao else 1.0) if fio and p else (1.15 if mao else .55) if fio else 2.0 if p else 1.7 if mao else 1.45 if e.startswith('Gel') else 1.25
    bo0=CONTORNO.get(e) or mat(P[0][2],'n',p)[1]
    b=sobre(np.zeros((N,N,4)),rgb('#1c222a' if escuro else '#ffffff'),(1-ss(o+(.5 if fio else .85),o+(1.0 if fio else 1.45),halo))*(.55 if escuro else .9 if p else .8))
    quadros=[b]
    for c,risco,d,fora,lv in P:
        co,bo=(lv,bo0) if c['tipo']=='w' else mat(d,c['tipo'],p)
        if escuro: bo='#ffffff'
        elif (mao or p) and c['tipo']!='r': bo=bo0
        if liso and c['tipo']=='w': co=co*.3+.7      # luva quase sem sombra
        co=np.clip(co,0,1)
        if risco is not None: co=mix(co,rgb(bo0),np.clip(risco,0,1)*.85)
        cs=[co]
        if 'giro' in c:
            x,y,r=c['giro']; ang=np.degrees(np.arctan2(Y-y,X-x)); cs=[]
            apag=mix(np.repeat(co.mean(-1,keepdims=True),3,-1),rgb('#ffffff'),np.full(d.shape,.55))
            for q in range(QUADROS):
                k=(1-ss(.1,1,((ang+90-q*360/QUADROS)%360)/360))*.72
                if e=='Tesouro' and d.max()>3.5: k=k*ss(1.8,2.2,d)
                cs.append(mix(co,apag,k))
            quadros=quadros*QUADROS
        ab=1-ss(o-.15,o+.15,fora); ac=np.clip(.5+(d-fora)*K/2,0,1)
        quadros=[sobre(sobre(b,rgb(bo),ab),cs[i%len(cs)],ac) for i,b in enumerate(quadros)]
    return [Image.fromarray((np.clip(b,0,1)*255+.5).astype('uint8'),'RGBa') for b in quadros]
def imagens(B,e,n,tams):
    """Lista de quadros, cada um {tamanho: imagem}."""
    g=desenhar(B,e,n,False); m=desenhar(B,e,n,True)
    return [{t:tam(m[q] if t<=32 else g[q],t) for t in tams} for q in range(len(g))]
# --- formatos de arquivo e nomes ---
QUADROS, PAUSA = 24, 50     # quadros por volta e milissegundos de cada um
# ordem que o Windows espera: (nome no registro, nosso desenho)
PAPEIS = [('Arrow', 'seta'), ('Help', 'ajuda'), ('AppStarting', 'trabalhando'), ('Wait', 'espera'), ('Crosshair', 'precisao'),
          ('IBeam', 'texto'), ('NWPen', 'caneta'), ('No', 'proibido'), ('SizeNS', 'altura'), ('SizeWE', 'largura'),
          ('SizeNWSE', 'diagonal'), ('SizeNESW', 'diagonal-2'), ('SizeAll', 'mover'), ('UpArrow', 'acima'), ('Hand', 'mao')]
TAM_PARADO, TAM_ANIMADO = (32, 48, 64, 96, 128), (32, 48, 64)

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

# --- temas ---
def ascii(e): return e.replace(' ','-').replace('ó','o')     # nome de pasta e de arquivo, sem acento
def pasta(e): return 'Alpendre-Cursores-'+ascii(e)
def tema_linux(e):
    if e not in ESCOLHA: return
    d=f'{SAIDA}/{pasta(e)}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(f'{d}/cursors')
    open(f'{d}/index.theme','w').write(f'[Icon Theme]\nName=Alpendre {e}\nComment=Cursores do Alpendre OS, estilo {e}\nInherits=Adwaita\n')
    for n in F:
        primeiro,*outros=NOMES[n].split()
        open(f'{d}/cursors/{primeiro}','wb').write(xcursor(imagens(B,e,n,TAMANHOS),F[n][0]))
        for o in outros: os.symlink(primeiro,f'{d}/cursors/{o}')
def tema_windows(e):
    if e not in ESCOLHA: return [f'alpendre-{ascii(e).lower()}-{n}.{"ani" if any("giro" in c for c in F[n][1]) else "cur"}' for _,n in PAPEIS]
    nomes=[]
    for _,n in PAPEIS:
        gira=any('giro' in c for c in F[n][1]); nome=f'alpendre-{ascii(e).lower()}-{n}.{"ani" if gira else "cur"}'
        qs=[cur(list(q.values()),F[n][0]) for q in imagens(B,e,n,TAM_ANIMADO if gira else TAM_PARADO)]
        open(f'{SAIDA}/{nome}','wb').write(ani(qs) if gira else qs[0]); nomes.append(nome)
    return nomes
def inf(temas):
    arq=[a for t in temas for a in t]
    esq=[f'HKCU,"Control Panel\\Cursors\\Schemes","Alpendre {e}",0x00020000,"'+','.join(f'%10%\\Cursors\\Alpendre\\{x}' for x in t)+'"' for e,t in zip(MAT,temas)]
    L=['; Cursores do Alpendre OS com volume','[Version]','Signature="$CHICAGO$"','','[DefaultInstall]','CopyFiles=Cursores','AddReg=Esquemas','',
       '[DestinationDirs]','Cursores=10,"Cursors\\Alpendre"','','[SourceDisksNames]','1="Cursores do Alpendre"','','[SourceDisksFiles]',*[f'{a}=1' for a in arq],'','[Cursores]',*arq,'','[Esquemas]',*esq,'']
    open(f'{SAIDA}/instalar.inf','wb').write('\r\n'.join(L).encode('utf-16'))
if __name__=='__main__':
    a=sys.argv[1:]
    if a[:1]==['linux']: SAIDA,ESCOLHA=ICONES,a[1:]
    elif a[:1]==['windows'] and len(a)>1: SAIDA,ESCOLHA=a[1],a[2:]
    else: sys.exit(__doc__)
    if set(ESCOLHA)-set(MAT): sys.exit('Estilos: '+', '.join(MAT))
    ESCOLHA=ESCOLHA or list(MAT); os.makedirs(SAIDA,exist_ok=True)
    assert set(F)==set(NOMES); B=base()
    with Pool() as pool: r=pool.map(tema_linux if a[0]=='linux' else tema_windows,MAT,chunksize=1)
    if a[0]=='windows': inf(r)
