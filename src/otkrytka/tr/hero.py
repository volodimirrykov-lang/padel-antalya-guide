"""Рисунки турецкой страницы: закат над Коньяалты и освещённый корт (первый экран), марки «за минуту», ночной финал."""
from art import *
import random
BR='#C4512A'
def city(x0,x1,base,seed,hs=(46,118),c1='#0E4B52',c2='#0B3A42',lit=.5):
    """дома на обрыве, в окнах уже свет"""
    r=random.Random(seed);x=x0;o='';w1=''
    while x<x1:
        w=r.choice([34,42,50,58]);h=r.randint(*hs);c=r.choice([c1,c2])
        o+=f'<path d="M{x} {base}V{base-h}H{x+w}V{base}Z" fill="{c}"/>'+(f'<path d="M{x+w*.3:.0f} {base-h}v-9h10v9" fill="{c}"/>' if r.random()>.5 else '')
        for yy in range(int(base-h+10),int(base-10),15):
            for xx in range(int(x+7),int(x+w-9),12):
                if r.random()<lit: w1+=f'M{xx} {yy}h6v8h-6Z'
        x+=w+r.choice([0,0,3])
    return o+f'<path d="{w1}" fill="#F9C56F"/>'
def turunc(x,y,s,rot,seed=4):
    """ветка турунча; один плод это мяч"""
    r=random.Random(seed);o='<path d="M0 0Q120 30 250 112" stroke="#5B2716" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M90 22Q130 80 128 128M170 58Q230 60 282 44" stroke="#5B2716" stroke-width="5" fill="none"/>'
    lf=lambda a,b,ro,c,k=1:f'<path transform="translate({a} {b}) rotate({ro}) scale({k})" d="M0 0Q26 -24 66 0Q26 24 0 0Z" fill="{c}"/>'
    for a,b,ro,c,k in((20,4,-34,C['teal'],1),(52,14,38,C['td'],1.05),(84,20,-46,C['td'],1),(118,34,-24,C['teal'],1.1),(150,50,60,C['teal'],1),(176,60,-52,C['td'],1),(212,84,-10,C['teal'],1),(250,112,20,C['td'],1.1),(248,110,70,C['teal'],.9),(282,44,-20,C['teal'],.9),(282,44,30,C['td'],.8),(126,104,150,C['teal'],.8),(130,120,20,C['td'],.8)): o+=lf(a,b,ro,c,k)
    for a,b,q in((128,150,27),(232,140,25)): o+=f'<circle cx="{a}" cy="{b}" r="{q}" fill="{C["apr"]}"/><path d="M{a-q*.6:.0f} {b-q*.3:.0f}Q{a-q*.3:.0f} {b-q*.8:.0f} {a+q*.2:.0f} {b-q*.7:.0f}" stroke="{C["cream"]}" stroke-width="4" fill="none" stroke-linecap="round" opacity=".7"/>'
    o+=ball(296,76,23,'#E5FF2B',C['cream'],3.4)
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{o}</g>'
def lamp(x,y,h,to,s=1):
    a,b,c,d=to
    return f'<path d="M{x} {y-h}L{a} {b}L{c} {d}Z" fill="#FFE9A8" opacity=".26"/><path d="M{x} {y}V{y-h}" stroke="{C["ink"]}" stroke-width="{6*s}"/><path d="M{x-20*s} {y-h}H{x+20*s}" stroke="{C["ink"]}" stroke-width="{7*s}"/>'+''.join(f'<rect x="{x+k*s-6*s}" y="{y-h-5*s}" width="{12*s}" height="{10*s}" fill="#FFF3C4"/>' for k in(-13,13))
def eve(tall=False):
    if tall: W,H,sx,sy,sr,hz=780,1100,596,640,96,742;k=.8
    else: W,H,sx,sy,sr,hz=1440,860,716,452,104,540;k=1
    o=f'<rect width="{W}" height="{H}" fill="{C["brick"]}"/>'
    for q,c in((5.6,'#B24A24'),(4.2,'#BE5129'),(3.05,'#D2603A'),(2.2,'#E8804C'),(1.55,'#F6A860')): o+=f'<circle cx="{sx}" cy="{sy}" r="{sr*q:.0f}" fill="{c}"/>'
    o+=ball(sx,sy,sr,C['peach'],C['cream'],8,'sun')
    if not tall:
        o+=ridge([(-40,470),(50,410),(120,440),(220,356),(300,420),(380,384),(470,452),(560,430),(650,486),(760,500),(860,540)],hz+10,'#1D7472',C['td'],4)
        o+=ridge([(-40,510),(60,470),(160,520),(270,476),(390,530),(480,540)],hz+10,C['td'],C['ink'],9)
    else:
        o+=ridge([(-40,680),(40,610),(110,644),(210,560),(290,620),(370,590),(460,660),(560,690),(640,742)],hz+8,'#1D7472',C['td'],4)
        o+=ridge([(-40,710),(70,668),(170,716),(270,690),(380,742)],hz+8,C['td'],C['ink'],9)
    o+=f'<path d="M-20 {hz}H{W+20}V{H}H-20Z" fill="{C["teal"]}"/>'+waves(0,W,hz+6,hz+90,C['tl'],3,34,.6,.8)+glint(sx,hz+6,hz+66,130*k,C['peach'],5,7)
    # обрыв с домами
    cx=int(W*.6);o+=city(cx+60,W+40,hz+4,5 if not tall else 12,(46,128) if not tall else (40,110))
    o+=f'<path d="M{cx} {hz+34}L{cx+18} {hz+6}L{cx+60} {hz}H{W+40}V{hz+60}H{cx+30}Z" fill="{C["cop"]}"/><path d="M{cx+18} {hz+6}L{cx+60} {hz}H{W+40}V{hz+12}H{cx+30}Z" fill="{C["apr"]}"/>'
    o+=''.join(f'<path d="M{x} {hz+12}l-8 {24+x%17}l14 -4Z" fill="{C["brick"]}" opacity=".5"/>' for x in range(cx+70,W,46))
    o+=boat(sx-(96 if not tall else 330),hz+44,.42,sail2=C['apr'])
    # берег и корт
    g=hz+74;o+=f'<path d="M-20 {g+16}Q{W*.25:.0f} {g-12} {W*.5:.0f} {g}T{W+20} {g-4}V{H}H-20Z" fill="{C["ink"]}"/>'
    if not tall: cam=Cam(668,hz+26,860,0,14,6.4)
    else: cam=Cam(392,hz+22,1010,0,14,6.4)
    pl=[(-2.4,16.2,1.9,'ready','#C98355',C['cream'],C['coral'],C['wine']),(2.5,14.6,1.9,'wait','#A9633A',C['apr'],C['cream'],C['wine'],True),(-1.9,5.0,1.9,'fore','#B8703F',C['coral'],C['cream'],C['ink']),(2.6,6.4,1.9,'smash','#D79867',C['cream'],C['apr'],C['brick'])]
    lf,rt=cam.p(-6.4,14),cam.p(6.4,14);a,b=cam.p(-5,2),cam.p(3,4);c,d=cam.p(5,2),cam.p(-3,4)
    o+=court(cam,pl).replace(C['sand2'],'#1D6B62').replace('fill="#DDF3EA"','fill="#FFE9A8"')
    h=190*k if not tall else 200
    o+=lamp(f(lf[0]) and round(lf[0]),round(lf[1]),h,(round(a[0]),round(a[1]),round(b[0]),round(b[1])),1.1)+lamp(round(rt[0]),round(rt[1]),h,(round(c[0]),round(c[1]),round(d[0]),round(d[1])),1.1)
    p=cam.p(1.2,9,3.6);o+=ball(p[0],p[1],8,'#E5FF2B',C['cream'],1.4)
    if not tall: o+=palm(40,H+10,300,30,1.2,C['td'],'#0A2F36',C['brick'],2)
    return f'<svg class="{"ht" if tall else "hw"}" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice" aria-hidden="true">{o}</svg>'
def minute():
    """три рисованные марки: вчетвером, стекло, подача снизу"""
    I,K,Y=C['ink'],C['cream'],'#E5FF2B'
    fr=lambda bg,i:f'<svg viewBox="0 0 240 200" preserveAspectRatio="xMidYMid slice" style="background:{bg}" aria-hidden="true">{i}</svg>'
    pp=lambda x,y,c:f'<circle cx="{x}" cy="{y}" r="13" fill="{c}" stroke="{K}" stroke-width="3"/><path d="M{x+9} {y-9}l12 -12" stroke="{K}" stroke-width="4" stroke-linecap="round"/><circle cx="{x+25}" cy="{y-25}" r="8" fill="{K}"/>'
    a=f'<path d="M34 44H206V156H34Z" fill="{C["court"]}" stroke="{I}" stroke-width="5"/><path d="M42 52H198V148H42ZM68 52V148M172 52V148M68 100H172" fill="none" stroke="{K}" stroke-width="3"/><path d="M120 34V166" stroke="{K}" stroke-width="7"/><path d="M120 34V166" stroke="{I}" stroke-width="2.500" stroke-dasharray="4 4"/>'+pp(82,78,C['coral'])+pp(82,130,C['coral'])+pp(154,82,C['teal'])+pp(154,132,C['teal'])+ball(121,66,9,Y,K,1.5)
    b=f'<path d="M0 158H240V200H0Z" fill="{C["court"]}"/><path d="M0 158H240" stroke="{K}" stroke-width="4"/><path d="M184 20H212V158H184Z" fill="{K}" opacity=".6"/><path d="M184 20V158M212 20V158M184 20H212" stroke="{I}" stroke-width="5" fill="none"/><path d="M20 46Q76 58 118 150Q150 86 178 78" fill="none" stroke="{C["brick"]}" stroke-width="5" stroke-dasharray="2 11" stroke-linecap="round"/><path d="M178 78Q128 72 82 108" fill="none" stroke="{C["brick"]}" stroke-width="5" stroke-linecap="round"/><path d="M96 88L80 109L106 111" fill="none" stroke="{C["brick"]}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><path d="M190 60l9 -9M192 78h11M190 95l9 8" stroke="{C["coral"]}" stroke-width="5" stroke-linecap="round"/><path d="M102 160q16 9 32 0" stroke="{K}" stroke-width="4" fill="none"/>'+ball(172,78,12,Y,I,2)
    c=player(type('Q',(),dict(p=lambda s,x,y,z=0:(92,176),k=lambda s,y:1))(),0,0,162,'fore','#C98355',C['cream'],C['td'],C['wine'])
    c=f'<path d="M0 176H240V200H0Z" fill="{C["court"]}"/><circle cx="196" cy="46" r="24" fill="{C["peach"]}"/><path d="M14 104H226" stroke="{K}" stroke-width="4" stroke-dasharray="10 9"/>'+c+f'<path d="M172 118Q200 104 226 72" stroke="{C["cream"]}" stroke-width="5" stroke-dasharray="2 11" stroke-linecap="round" fill="none"/>'+ball(170,122,11,Y,I,2)
    return [fr(C['sand'],a),fr(C['tl'],b),fr(C['coral'],c)]
def fin():
    W,H=1440,620;r=random.Random(9)
    o=f'<rect width="{W}" height="{H}" fill="#0A2F3A"/><g fill="{C["cream"]}" opacity=".85">'+''.join(f'<circle cx="{r.uniform(0,W):.0f}" cy="{r.uniform(0,270):.0f}" r="{r.choice([1.4,2,2.6])}"/>' for _ in range(64))+'</g>'
    o+='<g class="mn">'+''.join(f'<circle cx="752" cy="168" r="{q}" fill="#1D7472" opacity=".2"/>' for q in(250,175,118))+ball(752,168,64,C['peach'],C['apr'],6)+'</g>'
    o+=ridge([(-40,400),(60,320),(150,366),(260,290),(360,362),(470,330),(600,400),(760,386),(900,430)],460,'#14505A','#0E3F4A',14)+ridge([(-40,430),(70,392),(200,440),(330,410),(480,450)],460,'#0C3A45','#082A33',7)
    o+=f'<path d="M0 440H{W}V{H}H0Z" fill="#0D4650"/>'+waves(0,W,452,H,C['teal'],41,38,.6)+glint(752,450,580,120,C['peach'],5,11,.9)
    o+=city(900,W+30,444,21,(50,150),'#0E3F4A','#0C3540',.42)+f'<path d="M850 470L872 446L900 440H{W+20}V492H880Z" fill="#7A3B22"/>'+boat(430,540,.6,sail=C['apr'],sail2=C['coral'])
    return f'<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice" aria-hidden="true">{o}</svg>'
