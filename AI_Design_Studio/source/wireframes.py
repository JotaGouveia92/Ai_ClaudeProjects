# Wireframes de média fidelidade, todos feitos com as mesmas peças
INK='#06231b';VER='#0d3b2f';FOG='#ff4b1f';ROS='#f6c7d2';NEV='#edf0ea';CIN='#d5dbd3';W='#fff'
def r(x,y,w,h,f,c=0,e=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{c}" fill="{f}"{e}/>'
def ci(x,y,q,f): return f'<circle cx="{x}" cy="{y}" r="{q}" fill="{f}"/>'
def linhas(x,y,ws,h=8,g=10,f=CIN): return ''.join(r(x,y+i*(h+g),w,h,f,h/2) for i,w in enumerate(ws))
def img(x,y,w,h,a,b,c='',rad=10):
    s=min(w,h)*.46; cx=x+w*.46; cy=y+h*.56; q=s*.56
    # quadrado e círculo: o lugar da imagem usa a própria marca
    return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{x} {y} {w} {h}">'+r(x,y,w,h,a,rad)+f'<path fill-rule="evenodd" fill="{b}" d="M{cx-s/2:.1f} {cy-s/2:.1f}h{s:.1f}v{s:.1f}h-{s:.1f}zM{cx+s*.38-q:.1f} {cy-s*.38:.1f}a{q:.1f} {q:.1f} 0 1 0 {2*q:.1f} 0a{q:.1f} {q:.1f} 0 1 0 -{2*q:.1f} 0z"/></svg>'
def nav(x,w,y=20,ink=INK): return r(x,y,14,14,FOG,7)+r(x+20,y+3,62,8,ink,4)+''.join(r(x+w-206+i*42,y+4,28,6,CIN,3) for i in range(3))+r(x+w-70,y-3,70,20,ink,10)
def pag(v=1,cor=ROS,nu=False):
    """página 600x440; v = composição; nu = só estrutura"""
    a,b=(NEV,CIN) if nu else (cor,FOG if cor!=FOG else INK); t=CIN if nu else INK; bt=CIN if nu else (FOG if cor!=FOG else INK)
    o=r(0,0,600,440,W,14)+nav(24,552,ink=t)
    if v==1:
        o+=r(24,56,552,220,a,12)+linhas(48,92,[210,168,120],20,12,t)+linhas(48,200,[150,120],7,8,t if not nu else CIN)+r(48,236,88,24,bt,12)+img(316,72,244,188,W if not nu else W,b,'',10)
        for i in range(3): o+=img(24+i*188,292,176,84,NEV if i!=1 or nu else VER,CIN if i!=1 or nu else ROS,'',10)+linhas(24+i*188,388,[110,76],7,7,CIN)
    elif v==2:
        o+=linhas(130,70,[340],22,0,t)+linhas(190,102,[220],22,0,t)+r(256,138,88,24,bt,12)+img(24,182,552,194,a,b,'',12)+linhas(24,394,[150,110],7,8)+linhas(212,394,[150,96],7,8)+linhas(400,394,[150,120],7,8)
    else:
        o+=img(24,56,268,360,a,b,'',12)+linhas(316,70,[236,190,214],20,12,t)+linhas(316,180,[230,206,150],7,9)+r(316,240,88,24,bt,12)+img(316,290,122,126,NEV,CIN)+img(454,290,122,126,NEV,CIN)
    return o
def em(x,y,w,h,vb,inner,e=''): return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{vb}"{e}>{inner}</svg>'
def som(inner,k='s'): return f'<g class="{k}">{inner}</g>'
def tele(cor=W,ac=FOG,a=ROS):
    o=r(0,0,240,500,INK,38)+r(8,8,224,484,cor,31)+r(86,20,68,18,INK,9)
    o+=r(26,58,12,12,ac,6)+r(44,60,54,8,INK,4)+r(194,60,20,3,INK,1)+r(194,67,20,3,INK,1)
    o+=linhas(26,92,[176,132],20,10,INK)+linhas(26,154,[160,118],7,8)+r(26,190,188,46,ac,23)+r(82,209,76,8,INK,4)+img(26,252,188,130,a,VER)+img(26,394,90,78,NEV,CIN)+img(124,394,90,78,NEV,CIN)
    return o
def svg(vb,inner,par='xMidYMid slice',alt=''):
    return f'<svg viewBox="{vb}" preserveAspectRatio="{par}" '+(f'role="img" aria-label="{alt}"' if alt else 'aria-hidden="true"')+f'>{inner}</svg>'
# mosaico
p_site=svg('0 0 720 420',som(em(66,52,588,431.2,'0 0 600 440',pag(1,ROS))),'xMidYMin slice')
p_tel=svg('0 0 360 640',som(f'<g transform="translate(66 92) rotate(-7 120 250) scale(1.18)">{tele()}</g>'))
def comp():
    o=som(r(40,44,196,60,FOG,30)+r(94,70,88,9,INK,4))+som(r(252,44,108,60,W,30)+ci(330,74,22,VER))
    o+=som(r(40,124,320,64,W,16)+r(62,151,130,9,INK,4)+f'<path d="M322 151l9 9 9-9" fill="none" stroke="{INK}" stroke-width="3"/>')
    o+=som(r(40,208,320,128,W,16)+linhas(62,232,[92],9,0,INK)+r(62,268,276,8,NEV,4)+r(62,268,168,8,FOG,4)+ci(230,272,13,INK)+linhas(62,300,[60],7,0)+linhas(298,300,[40],7,0))
    return svg('-14 14 428 352',o,'xMidYMid meet')
def graf():
    o=r(0,0,520,300,W,16)+linhas(28,30,[130],11,0,INK)+linhas(28,54,[84],7,0)+r(424,26,68,24,NEV,12)
    for i,h in enumerate([62,88,74,118,96,132,110,176]): o+=r(28+i*59,276-h,46,h,FOG if i==7 else ROS,8)
    return svg('-44 -40 608 384',som(o),'xMidYMid meet')
p_comp=comp();p_graf=graf()
# tela com três versões
def tela():
    o=f'<g opacity=".92">{som(em(30,96,300,220,"0 0 600 440",pag(2,ROS)),"s2")}{som(em(590,96,300,220,"0 0 600 440",pag(3,ROS)),"s2")}</g>'
    o+=som(em(215,64,490,359.3,'0 0 600 440',pag(1,ROS)))
    o+=f'<rect x="203" y="52" width="514" height="383.3" fill="none" stroke="{INK}" stroke-width="2.5"/>'+''.join(r(x-6,y-6,12,12,W,0,f' stroke="{INK}" stroke-width="2.5"') for x in(203,717) for y in(52,435.3))
    o+=som(f'<path d="M742 398l10 46 12-17 20-3z" fill="{INK}" stroke="#fff" stroke-width="3" stroke-linejoin="round"/>','s2')
    return svg('0 0 920 500',o,'xMidYMid slice','Três versões da mesma página em wireframe, com a do meio escolhida')
p_tela=tela()
# ofertas
def fluxo():
    o=f'<path d="M172 210h44V122h44M216 210v88h44M392 122h44v88h36M392 298h44v-88" fill="none" stroke="{INK}" stroke-width="3"/>'
    def cx(x,y,k): return som(r(x,y,132,150,W,12)+(img(x+12,y+12,108,64,ROS if k else NEV,FOG if k else CIN,'',7))+linhas(x+12,y+90,[88,60],7,8,INK if k else CIN)+r(x+12,y+124,50,14,FOG if k else CIN,7),'s2')
    return svg('0 0 640 420',cx(40,135,1)+o+cx(260,40,0)+cx(260,226,0)+cx(472,135,1))
def lanca(): return svg('0 0 640 420',som(em(48,56,500,366.7,'0 0 600 440',pag(1,NEV)))+som(f'<g transform="translate(452 128) scale(.66)">{tele()}</g>'),'xMidYMin slice')
def constr():
    o=r(0,0,560,400,W,14)+r(0,0,124,400,NEV,14)+r(20,24,14,14,FOG,7)+r(42,27,56,8,INK,4)
    for i in range(5): o+=(r(12,62+i*38,100,28,W,8) if i==1 else '')+r(24,72+i*38,[52,66,44,58,48][i],8,INK if i==1 else '#aab5ad',4)
    o+=linhas(148,28,[150],14,0,INK)+r(452,22,84,26,FOG,13)
    for i in range(3): o+=r(148+i*132,70,120,74,NEV if i else ROS,10)+linhas(162+i*132,86,[50],7,0,'#8fa097')+linhas(162+i*132,108,[72],16,0,INK)
    for i in range(5): o+=r(148,164+i*42,388,1.5,CIN)+ci(162,186+i*42,9,[ROS,CIN,FOG,CIN,ROS][i])+linhas(182,182+i*42,[[120,96,134,88,110][i]],8,0,INK)+linhas(350,182+i*42,[70],7,0)+r(478,177+i*42,54,18,[ROS,NEV,NEV,ROS,NEV][i],9)
    return svg('0 0 640 420',som(f'<g transform="translate(56 56)">{o}</g>'),'xMinYMin slice')
# processo: a mesma página em cinco momentos
def et(k):
    if k==0:
        o=r(0,0,420,480,W,14)+linhas(36,40,[190],20,0,INK)
        for i in range(6): o+=linhas(36,94+i*60,[[120,86,132,104,96,74][i]],8,0,INK)+linhas(36,112+i*60,[[330,290,340,240,310,180][i]],7,0)
        o+=f'<path d="M34 188h296" stroke="{FOG}" stroke-width="5" stroke-linecap="round"/>'
        return svg('0 0 640 520',som(f'<g transform="translate(150 60) rotate(-3 210 240)">{o}</g>'),'xMidYMin slice')
    if k==1: return svg('0 0 640 520',som(em(30,56,600,440,'0 0 600 440',pag(1,ROS,True))),'xMidYMid meet')
    if k==2: return svg('0 0 640 520',som(em(30,56,600,440,'0 0 600 440',pag(1,ROS))),'xMidYMid meet')
    if k==3:
        c=r(0,0,330,400,INK,14)
        ws=[(0,90,ROS),(1,150,W),(2,120,FOG),(2,170,W),(3,96,ROS),(3,140,W),(2,60,FOG),(1,110,W),(1,176,ROS),(2,130,W),(2,84,FOG),(1,60,W),(0,70,ROS)]
        for i,(d,w,f) in enumerate(ws): c+=r(28+d*22,34+i*27,w,8,f,4)
        return svg('0 0 640 520',som(em(150,40,560,410.7,'0 0 600 440',pag(1,ROS)))+som(f'<g transform="translate(20 100)">{c}</g>'),'xMidYMid meet')
    b=r(0,0,600,484,W,14)+''.join(ci(24+i*18,22,5.5,CIN) for i in range(3))+r(160,11,280,22,NEV,11)+linhas(236,18,[128],8,0,'#8fa097')+em(0,44,600,440,'0 0 600 440',pag(1,ROS))
    return svg('0 0 640 520',som(em(10,30,560,451.7,'0 0 600 484',b))+som(f'<g transform="translate(486 176) scale(.62)">{tele()}</g>'),'xMidYMid meet')
P=dict(site=p_site,tel=p_tel,comp=p_comp,graf=p_graf,tela=p_tela,o1=fluxo(),o2=lanca(),o3=constr(),**{f'e{k}':et(k) for k in range(5)})
