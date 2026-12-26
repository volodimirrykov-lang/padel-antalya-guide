import math,random
C=dict(paper='#FBEFD6',cream='#FFF6E3',sand='#F3D3A0',sand2='#E8BC7E',peach='#FBD9AE',apr='#F6B26B',cop='#D46F2C',brick='#A8431F',coral='#EE6A45',teal='#1F8A86',tl='#74BFAE',td='#0E5C60',ink='#0B3A42',sea='#2A9A95',court='#1F5F9A',wine='#6E2A2A')
f=lambda v:f'{v:.1f}'.rstrip('0').rstrip('.')
def P(pts,close=True): return 'M'+'L'.join(f'{f(x)} {f(y)}' for x,y in pts)+('Z' if close else '')
def ball(cx,cy,r,c,seam,w=None,cls=''):
    w=w or r*.075
    return f'<g class="{cls}"><circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{c}"/><g fill="none" stroke="{seam}" stroke-width="{f(w)}" stroke-linecap="round"><path d="M{f(cx-r*.94)} {f(cy-r*.33)}Q{f(cx+r*.02)} {f(cy-r*.36)} {f(cx+r*.1)} {f(cy-r*.99)}"/><path d="M{f(cx-r*.1)} {f(cy+r*.99)}Q{f(cx-r*.02)} {f(cy+r*.36)} {f(cx+r*.94)} {f(cy+r*.33)}"/></g></g>'
def rays(cx,cy,R,c,n=22,op=.5):
    s=''
    for i in range(n):
        a=2*math.pi*i/n;b=a+math.pi/n
        s+=P([(cx,cy),(cx+R*math.cos(a),cy+R*math.sin(a)),(cx+R*math.cos(b),cy+R*math.sin(b))])
    return f'<path d="{s}" fill="{c}" opacity="{op}"/>'
def ridge(pts,base,lit,shade,seed,grain=True,snow=None,snowy=0):
    """pts: контур хребта слева направо; тень ложится вправо от каждой вершины рваным клином"""
    r=random.Random(seed);o=f'<path d="{P([(pts[0][0],base)]+pts+[(pts[-1][0],base)])}" fill="{lit}"/>'
    sh=''
    for i in range(1,len(pts)-1):
        x,y=pts[i]
        if y<pts[i-1][1] and y<=pts[i+1][1]:
            # вершина: правый склон в тени до следующей впадины
            j=i+1
            while j<len(pts)-1 and pts[j+1][1]>=pts[j][1]: j+=1
            right=pts[i:j+1];xe,ye=right[-1]
            z=[];n=5;H=base-y
            for k in range(1,n+1):
                t=k/n;zx=x+(r.uniform(-.10,.02) if k%2 else r.uniform(.06,.17))*H*1.0*(0.5+t*.6);z.append((zx,y+H*t))
            sh+=P(right+[(xe+ (base-ye)*.25,base)]+z[::-1])
            # малый гребень на светлой стороне
            if H>60:
                a=.30+r.random()*.12;px=x-(x-pts[i-1][0])*a*1.1;py=y+H*a
                sh+=P([(px,py),(px+H*.10,py+H*.22),(px+H*.03,py+H*.40),(px+H*.14,base),(px-H*.05,base),(px-H*.02,py+H*.33)])
    o+=f'<path d="{sh}" fill="{shade}"/>'
    o+=stip(f'<path d="{P([(pts[0][0],base)]+pts+[(pts[-1][0],base)])}" fill="FILL"/>','cream' if snow else 'ink','dn' if snow else 'up',.55 if snow else .5)
    if snow:
        s2=''
        for i in range(1,len(pts)-1):
            x,y=pts[i]
            if y<snowy and y<pts[i-1][1] and y<=pts[i+1][1]:
                L=pts[i-1];Rr=pts[i+1];h=(snowy-y)
                tl=min(1,h/(L[1]-y));tr=min(1,h/(Rr[1]-y) if Rr[1]>y else 1)
                a=(x+(L[0]-x)*tl,y+h);b=(x+(Rr[0]-x)*tr,y+h);w=b[0]-a[0]
                s2+=P([(x,y),b,(b[0]-w*.12,y+h*.72),(b[0]-w*.24,y+h*1.12),(b[0]-w*.38,y+h*.7),(b[0]-w*.52,y+h*1.25),(b[0]-w*.66,y+h*.75),(b[0]-w*.82,y+h*1.1),a])
        o+=f'<path d="{s2}" fill="{snow}"/>'
    return o
def waves(x0,x1,y0,y1,c,seed,n=26,op=.6,k=1):
    r=random.Random(seed);s=''
    for i in range(n):
        t=(i+.5)/n;y=y0+(y1-y0)*t**1.35;L=(26+90*t)*k*r.uniform(.6,1.4);x=r.uniform(x0,x1);h=(1.4+3.2*t)*k
        s+=f'M{f(x-L)} {f(y)}Q{f(x)} {f(y-h*1.5)} {f(x+L)} {f(y)}Q{f(x)} {f(y+h*1.5)} {f(x-L)} {f(y)}Z'
    return f'<path d="{s}" fill="{c}" opacity="{op}"/>'
def glint(cx,y0,y1,w,c,seed,n=9,op=.95):
    r=random.Random(seed);s=''
    for i in range(n):
        t=i/(n-1);y=y0+(y1-y0)*t;L=w*(1-.62*t)*r.uniform(.75,1.1);h=2+5*t;x=cx+r.uniform(-.1,.1)*w
        s+=f'M{f(x-L)} {f(y)}Q{f(x)} {f(y-h)} {f(x+L)} {f(y)}Q{f(x)} {f(y+h)} {f(x-L)} {f(y)}Z'
    return f'<path class="gl" d="{s}" fill="{c}" opacity="{op}"/>'
def boat(x,y,s,sail='#FFF6E3',sail2='#EE6A45',hull='#0B3A42',cls='bob'):
    return f'<g transform="translate({f(x)} {f(y)}) scale({s})"><g class="{cls}"><path d="M-2 -8L-2 -92L-46 -12Q-22 -20 -2 -8Z" fill="{sail2}"/><path d="M3 -8L3 -104Q46 -52 40 -10Q20 -18 3 -8Z" fill="{sail}"/><path d="M-50 -4H50L34 12H-34Z" fill="{hull}"/></g><path d="M-60 15Q0 8 62 15Q0 22 -60 15Z" fill="#fff6e3" opacity=".6"/></g>'
def palm(x,y,h,lean,s,c1,c2,tr,seed,n=11):
    r=random.Random(seed);tx=x+lean;ty=y-h
    qx=x+lean*.12;qy=y-h*.55
    w0=15*s;w1=8*s
    o=f'<path d="M{f(x-w0)} {f(y)}Q{f(qx-w0*.6)} {f(qy)} {f(tx-w1*.6)} {f(ty)}L{f(tx+w1*.6)} {f(ty)}Q{f(qx+w0*.8)} {f(qy)} {f(x+w0)} {f(y)}Z" fill="{tr}"/>'
    rg=''
    for i in range(1,17):
        t=i/17;bx=(1-t)**2*x+2*t*(1-t)*qx+t*t*tx;by=(1-t)**2*y+2*t*(1-t)*qy+t*t*ty;w=(w0*(1-t)+w1*t)*.86
        rg+=f'M{f(bx-w)} {f(by)}Q{f(bx)} {f(by+5*s)} {f(bx+w)} {f(by-1)}'
    o+=f'<path d="{rg}" stroke="{c2}" stroke-width="{f(2.4*s)}" fill="none" opacity=".55"/>'
    def frond(a,L,c):
        # дуга вниз
        ex=tx+math.cos(a)*L;ey=ty-math.sin(a)*L*.62+L*.42*abs(math.cos(a))+(L*.1)
        mx=tx+math.cos(a)*L*.52;my=ty-math.sin(a)*L*.75-L*.20
        N=17;up=[];dn=[];pt=lambda t:((1-t)**2*tx+2*t*(1-t)*mx+t*t*ex,(1-t)**2*ty+2*t*(1-t)*my+t*t*ey)
        for k in range(N+1):
            t=k/N;px,py=pt(t);qx2,qy2=pt(min(1,t+.02)) if t<1 else pt(1);q0=pt(max(0,t-.02))
            dx,dy=qx2-q0[0],qy2-q0[1];l=math.hypot(dx,dy) or 1;dx/=l;dy/=l
            wd=L*.21*math.sin(math.pi*min(1,t*.86+.12))**.8*r.uniform(.85,1.1)
            up.append((px,py));up.append((px-dy*-wd*-.55+dx*wd*.75,py+dx*-wd*.55+dy*wd*.75))
            dn.append((px,py));dn.append((px-dy*wd*1.0+dx*wd*.55,py+dx*wd*1.0+dy*wd*.55))
        return f'<path d="{P(up+dn[::-1])}" fill="{c}"/>'
    A=[math.radians(v) for v in ([-8,188,30,150,60,118,-32,212,88,8,172][:n])]
    g=''
    for i,a in enumerate(A): g+=frond(a,(118 if i%2 else 132)*s*r.uniform(.9,1.08),c2 if i in(0,1,6,7,8) else c1)
    o+=f'<g class="sway" style="transform-origin:{f(tx)}px {f(ty)}px">{g}<g fill="{C["brick"]}"><circle cx="{f(tx-7*s)}" cy="{f(ty+9*s)}" r="{f(7*s)}"/><circle cx="{f(tx+8*s)}" cy="{f(ty+11*s)}" r="{f(7*s)}"/></g></g>'
    return o
def parasol(x,y,s,a,b,cls=''):
    o=f'<g class="{cls}" transform="translate({f(x)} {f(y)}) rotate(-8) scale({s})"><path d="M-2 0V-84H2V0Z" fill="{C["ink"]}"/>'
    n=6;W=62
    for i in range(n):
        x0=-W+2*W*i/n;x1=-W+2*W*(i+1)/n
        o+=f'<path d="M0 -112Q{f(x0*.72)} -108 {f(x0)} -76Q{f((x0+x1)/2)} -68 {f(x1)} -76Q{f(x1*.72)} -108 0 -112Z" fill="{a if i%2 else b}"/>'
    return o+'<circle cy="-113" r="3.4" fill="#0B3A42"/></g>'
class Cam:
    def __init__(s,X,Y,F,cx,d,cz): s.X,s.Y,s.F,s.cx,s.d,s.cz=X,Y,F,cx,d,cz
    def p(s,x,y,z=0):
        k=s.F/(y+s.d);return (s.X+k*(x-s.cx),s.Y+k*(s.cz-z))
    def k(s,y): return s.F/(y+s.d)
def player(cam,x,y,H,pose,skin,top,bot,hair,flip=False,shoe='#FFF6E3'):
    gx,gy=cam.p(x,y);h=cam.k(y)*H
    # координаты: рост 1, y вверх
    poses=dict(
     smash=dict(hip=(0,.50),neck=(.05,.81),head=(.07,.915),kl=(-.13,.27),fl=(-.20,.0),kr=(.12,.28),fr=(.22,.03),el=(.20,.96),hl=(.30,1.10),er=(-.14,.93),hr=(-.10,1.08),rk=70),
     ready=dict(hip=(0,.45),neck=(.09,.73),head=(.14,.835),kl=(-.13,.26),fl=(-.17,.0),kr=(.17,.26),fr=(.19,.0),el=(.17,.56),hl=(.31,.60),er=(.10,.52),hr=(.27,.55),rk=35),
     fore=dict(hip=(0,.44),neck=(-.04,.73),head=(-.02,.835),kl=(-.20,.27),fl=(-.34,.0),kr=(.18,.27),fr=(.27,.0),el=(-.20,.66),hl=(-.32,.74),er=(.15,.60),hr=(.32,.52),rk=-15),
     wait=dict(hip=(0,.47),neck=(.03,.76),head=(.05,.865),kl=(-.08,.25),fl=(-.13,.0),kr=(.10,.25),fr=(.14,.0),el=(-.11,.62),hl=(.06,.55),er=(.15,.60),hr=(.20,.50),rk=60))
    p=poses[pose];m=-1 if flip else 1
    q=lambda n:(gx+m*p[n][0]*h,gy-p[n][1]*h)
    def limb(a,b,c,w,col): return f'<path d="M{f(a[0])} {f(a[1])}L{f(b[0])} {f(b[1])}L{f(c[0])} {f(c[1])}" stroke="{col}" stroke-width="{f(w*h)}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    hip,neck,head=q('hip'),q('neck'),q('head');sL=(neck[0]-.05*h,neck[1]+.03*h);sR=(neck[0]+.05*h,neck[1]+.03*h)
    o=f'<ellipse cx="{f(gx-.42*h)}" cy="{f(gy+.012*h)}" rx="{f(.52*h)}" ry="{f(.045*h)}" fill="{C["ink"]}" opacity=".38"/>'
    o+=limb((hip[0]-.03*h,hip[1]),q('kl'),q('fl'),.075,skin)+limb((hip[0]+.03*h,hip[1]),q('kr'),q('fr'),.075,skin)
    for t in('fl','fr'):
        a=q(t);o+=f'<path d="M{f(a[0]-.03*h*m)} {f(a[1])}L{f(a[0]+.055*h*m)} {f(a[1]+.005*h)}" stroke="{shoe}" stroke-width="{f(.065*h)}" stroke-linecap="round"/>'
    o+=limb(sL if m>0 else sR,q('el'),q('hl'),.052,skin)
    kl,kr=q('kl'),q('kr');u=lambda a,b,t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
    a,b=u(hip,kl,.62),u(hip,kr,.62)
    if a[0]>b[0]:a,b=b,a
    o+=f'<path d="{P([(hip[0]-.072*h,hip[1]-.05*h),(hip[0]+.072*h,hip[1]-.05*h),(b[0]+.055*h,b[1]),(a[0]-.055*h,a[1])])}" fill="{bot}" stroke="{bot}" stroke-width="{f(.012*h)}" stroke-linejoin="round"/>'
    o+=f'<path d="{P([(neck[0]-.085*h,neck[1]+.03*h),(neck[0]+.085*h,neck[1]+.03*h),(hip[0]+.07*h,hip[1]-.03*h),(hip[0]-.07*h,hip[1]-.03*h)])}" fill="{top}" stroke="{top}" stroke-width="{f(.05*h)}" stroke-linejoin="round"/>'
    hr=q('hr');ang=math.radians(p['rk']);vx,vy=math.cos(ang)*m,-math.sin(ang)
    rc=(hr[0]+vx*.18*h,hr[1]+vy*.18*h);deg=math.degrees(math.atan2(vy,vx))
    o+=f'<path d="M{f(hr[0])} {f(hr[1])}L{f(rc[0])} {f(rc[1])}" stroke="{C["ink"]}" stroke-width="{f(.03*h)}"/><ellipse cx="{f(rc[0])}" cy="{f(rc[1])}" rx="{f(.105*h)}" ry="{f(.085*h)}" transform="rotate({f(deg)} {f(rc[0])} {f(rc[1])})" fill="{C["coral"]}" stroke="{C["ink"]}" stroke-width="{f(.016*h)}"/>'
    o+=limb(sR if m>0 else sL,q('er'),hr,.052,skin)
    o+=f'<path d="M{f(neck[0])} {f(neck[1]+.02*h)}L{f(head[0])} {f(head[1])}" stroke="{skin}" stroke-width="{f(.05*h)}"/><circle cx="{f(head[0])}" cy="{f(head[1])}" r="{f(.062*h)}" fill="{skin}"/>'
    o+=f'<path d="M{f(head[0]-.066*h)} {f(head[1]-.004*h)}A{f(.066*h)} {f(.066*h)} 0 0 1 {f(head[0]+.066*h)} {f(head[1]-.004*h)}Z" fill="{hair}"/><path d="M{f(head[0])} {f(head[1]-.006*h)}h{f(m*.115*h)}" stroke="{hair}" stroke-width="{f(.02*h)}" stroke-linecap="round"/>'
    return f'<g>{o}</g>'
def court(cam,players,night=False):
    g=lambda *a:P([cam.p(*q) for q in a])
    line='#FFF6E3';o=''
    o+=f'<path d="{g((-7.6,-6),(7.6,-6),(6.6,22.6),(-6.6,22.6))}" fill="{C["sand2"]}"/>'
    o+=f'<path d="{g((-5,0),(5,0),(5,20),(-5,20))}" fill="{C["court"]}"/>'
    o+=f'<path d="{g((-5,0),(-1.2,0),(1.6,20),(-5,20))}" fill="#174B7E" opacity=".55"/>'
    def strip(a,b,w=.07,ax=0):
        (x0,y0),(x1,y1)=a,b
        if ax: return g((x0,y0-w*1.7),(x1,y0-w*1.7),(x1,y0+w*1.7),(x0,y0+w*1.7))
        return g((x0-w,y0),(x0+w,y0),(x0+w,y1),(x0-w,y1))
    o+=f'<path d="{strip((-5,3.05),(5,3.05),ax=1)}{strip((-5,16.95),(5,16.95),ax=1)}{strip((0,3.05),(0,16.95))}{strip((-4.95,0),(-4.95,20))}{strip((4.95,0),(4.95,20))}{strip((-5,19.9),(5,19.9),ax=1)}" fill="{line}"/>'
    # стекло
    gl=lambda *a,op=.26:f'<path d="{g(*a)}" fill="#DDF3EA" opacity="{op}"/>'
    o+=gl((-5,20,0),(5,20,0),(5,20,3),(-5,20,3),op=.30)+gl((-5,14,0),(-5,20,0),(-5,20,3),(-5,14,3),op=.22)+gl((5,14,0),(5,20,0),(5,20,3),(5,14,3),op=.22)
    st=''
    def ln(a,b,w):
        p,q=cam.p(*a),cam.p(*b);return f'<path d="M{f(p[0])} {f(p[1])}L{f(q[0])} {f(q[1])}" stroke-width="{f(max(1.6,w))}"/>'
    for x in(-5,-3,-1,1,3,5): st+=ln((x,20,0),(x,20,3),cam.k(20)*.07)
    for x in(-5,5):
        for y in(20,18,16,14,12,10,8,6,4): st+=ln((x,y,0),(x,y,3 if y>13 else 3),cam.k(y)*.07)
        st+=ln((x,20,3),(x,4,3),cam.k(12)*.09);st+=ln((x,14,1.0),(x,4,1.0),cam.k(10)*.03);st+=ln((x,14,2),(x,4,2),cam.k(10)*.03)
    st+=ln((-5,20,3),(5,20,3),cam.k(20)*.09)
    o+=f'<g stroke="{C["ink"]}" stroke-linecap="square">{st}</g>'
    far=[p for p in players if p[1]>10];near=[p for p in players if p[1]<=10]
    for p in sorted(far,key=lambda p:-p[1]): o+=player(cam,*p[:3],*p[3:])
    # сетка
    net=g((-5,10,0),(5,10,0),(5,10,.88),(-5,10,.88));o+=f'<path d="{net}" fill="{C["ink"]}" opacity=".5"/>'
    ns=''
    for i in range(1,30): ns+=ln((-5+i/3,10,0),(-5+i/3,10,.88),.8)
    for z in(.22,.44,.66): ns+=ln((-5,10,z),(5,10,z),.8)
    o+=f'<g stroke="{C["cream"]}" opacity=".35">{ns}</g><path d="{g((-5,10,.84),(5,10,.84),(5,10,.97),(-5,10,.97))}" fill="{line}"/>'
    for p in sorted(near,key=lambda p:-p[1]): o+=player(cam,*p[:3],*p[3:])
    return o
def stip(shape,pat,mask,op=1): return f'<g mask="url(#{mask})" opacity="{op}">{shape.replace("FILL",f"url(#{pat})")}</g>'
DEFS='''<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'''+''.join(f'<pattern id="{p}" width="160" height="160" patternUnits="userSpaceOnUse"><image href="img/st-{p}.webp" width="160" height="160"/></pattern>' for p in('ink','brick','cream'))+'''<linearGradient id="gd" x1="0" y1="0" x2="0" y2="1"><stop offset=".25" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient><linearGradient id="gu" x1="0" y1="1" x2="0" y2="0"><stop offset=".2" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient><mask id="dn" maskContentUnits="objectBoundingBox"><rect width="1" height="1" fill="url(#gd)"/></mask><mask id="up" maskContentUnits="objectBoundingBox"><rect width="1" height="1" fill="url(#gu)"/></mask></defs></svg>'''
def cloud(x,y,s,c,op=.9): return f'<g transform="translate({x} {y}) scale({s})" opacity="{op}"><path d="M-120 0H130Q128 -16 96 -17Q84 -44 44 -36Q22 -66 -22 -48Q-52 -56 -62 -26Q-112 -28 -120 0Z" fill="{c}"/><path d="M-60 12H92Q84 5 60 5H-40Q-58 5 -60 12Z" fill="{c}"/></g>'
def birds(x,y,s,c): return f'<g transform="translate({x} {y}) scale({s})" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round"><path d="M0 0Q12 -14 24 0Q36 -14 48 0M64 -26Q74 -38 84 -26Q94 -38 104 -26M-46 -34Q-37 -45 -28 -34Q-19 -45 -10 -34"/></g>'
def lay(vb,inner,d=0,mx=0,cls=''): return f'<svg class="ly {cls}" viewBox="{vb}" preserveAspectRatio="xMidYMax slice" aria-hidden="true" data-d="{d}" data-m="{mx}">{inner}</svg>'
G='filter="url(#gr)"'
TXT=lambda x,y,s,w,t,c,extra='':f'<text x="{x}" y="{y}" font-family="Jost,sans-serif" font-weight="800" font-size="{s}" textLength="{w}" lengthAdjust="spacingAndGlyphs" fill="{c}" {extra}>{t}</text>'
def hero_desktop():
    vb='0 0 1600 1060';H=742
    sky=f'<rect width="1600" height="1060" fill="{C["peach"]}"/><g class="rays" style="transform-origin:1168px 430px">{rays(1168,430,1500,C["cream"],26,.55)}</g>'
    sun=ball(1168,452,216,C['coral'],C['cream'],15,'sun')+stip('<circle cx="1168" cy="452" r="216" fill="FILL"/>','brick','dn',.8)
    cl=cloud(330,190,1.0,C['cream'],.95)+cloud(1420,300,.8,C['cream'],.9)+cloud(860,120,.6,C['cream'],.8)+birds(690,300,.8,C['td'])
    t=TXT(98,318,104,430,'ПАДЕЛ В',C['brick'])+TXT(84,588,326,1432,'АНТАЛЬЕ',C['td'])
    r1=[(-60,640),(60,590),(130,612),(228,540),(300,590),(372,560),(470,492),(545,560),(600,548),(690,598),(780,560),(868,520),(940,580),(1010,566),(1100,618),(1190,600),(1290,650),(1400,640),(1520,690),(1680,712)]
    r2=[(-60,612),(40,574),(120,640),(200,610),(318,570),(400,640),(480,620),(590,672),(680,640),(770,690),(860,672),(980,712),(1100,716),(1180,H)]
    r3=[(-60,640),(30,650),(110,626),(210,690),(300,676),(400,716),(500,H)]
    m1=ridge(r1,H+20,'#7FB9A8','#4F9C93',4,snow=C['cream'],snowy=556)
    m2=ridge(r2,H+20,'#35908A','#1D7472',7)
    m3=ridge(r3,H+20,C['td'],C['ink'],9)
    sea=f'<path d="M-60 {H}H1660V1060H-60Z" fill="{C["sea"]}"/><path d="M-60 {H}H1660V{H+16}H-60Z" fill="{C["tl"]}"/>'+waves(0,1600,H+22,960,C['tl'],3,46,.75)+waves(0,1600,H+20,960,C['td'],8,26,.45)+glint(1168,H+10,H+110,190,C['apr'],5,10)
    bo=boat(610,800,.62)+boat(1392,786,.5,sail2=C['apr'])+boat(140,812,.46,sail='#F6B26B',sail2=C['cream'])
    cam=Cam(850,H+6,1270,-.1,17,4.6)
    shore=f'<path d="M-60 900Q120 872 300 880Q520 858 700 846Q1000 828 1240 846Q1440 856 1660 884V1060H-60Z" fill="{C["cream"]}"/><path d="M-60 914Q120 886 300 892Q520 868 700 856Q1000 838 1240 857Q1440 868 1660 898V1060H-60Z" fill="{C["sand"]}"/>'
    pl=[(-2.4,16.2,1.8,'ready','#C98355',C['cream'],C['coral'],C['wine']),(2.5,14.6,1.8,'wait','#A9633A',C['apr'],C['ink'],C['ink'],True),(-1.9,5.0,1.8,'fore','#B8703F',C['coral'],C['cream'],C['ink']),(2.9,6.4,1.8,'smash','#D79867',C['cream'],C['teal'],C['brick'],True)]
    ct=court(cam,pl)
    fg=palm(60,1090,395,40,1.7,C['teal'],C['ink'],C['brick'],2)+palm(196,1085,255,30,1.1,'#3E9A8C',C['td'],C['cop'],11)+palm(1540,1090,372,-40,1.6,C['teal'],C['ink'],C['brick'],5)+palm(1424,1080,240,20,1.0,'#3E9A8C',C['td'],C['cop'],6)
    ps=parasol(372,968,.95,C['coral'],C['cream'])+parasol(300,1030,1.2,C['cream'],C['apr'])+parasol(1330,984,.95,C['teal'],C['cream'])
    for px,py,c in((392,974,C['cream']),(330,1034,C['coral']),(1236,990,C['apr'])): ps+=f'<path d="M{px} {py}h74l22 14h-78Z" fill="{c}"/>'
    path='M1096 868Q960 640 760 852'
    bl=f'<g class="fly">{ball(0,0,9,"#E5FF2B",C["cream"],1.6)}</g>'
    return ''.join([lay(vb,sky,.10,0),lay(vb,cl,.16,14),lay(vb,sun,.34,6),lay(vb,t,.20,3,'tt'),lay(vb,m1,.12,5),lay(vb,m2,.07,8),lay(vb,m3,.04,11),lay(vb,sea+bo,0,0),lay(vb,shore+ct+bl,0,0),lay(vb,ps+fg,-.05,-10)])
def hero_mobile():
    vb='0 0 780 1200';H=800
    sky=f'<rect width="780" height="1200" fill="{C["peach"]}"/><g class="rays" style="transform-origin:520px 470px">{rays(520,470,1300,C["cream"],24,.55)}</g>'
    sun=ball(520,560,168,C['coral'],C['cream'],12,'sun')+stip('<circle cx="520" cy="560" r="168" fill="FILL"/>','brick','dn',.8)
    cl=cloud(180,120,.7,C['cream'],.95)+cloud(640,92,.55,C['cream'],.9)+birds(330,96,.7,C['td'])
    t=TXT(36,392,262,708,'ПАДЕЛ',C['brick'])+TXT(38,560,186,704,'В АНТАЛЬЕ',C['td'])
    r1=[(-40,660),(50,610),(110,640),(196,566),(262,622),(330,600),(410,640),(500,602),(590,668),(680,660),(840,740)]
    r2=[(-40,610),(30,650),(110,622),(190,700),(270,676),(370,730),(450,720),(560,780),(640,H)]
    r3=[(-40,690),(40,704),(110,690),(200,760),(270,H)]
    m=[ridge(r1,H+20,'#7FB9A8','#4F9C93',4,snow=C['cream'],snowy=616),ridge(r2,H+20,'#35908A','#1D7472',7),ridge(r3,H+20,C['td'],C['ink'],9)]
    sea=f'<path d="M-40 {H}H820V1200H-40Z" fill="{C["sea"]}"/><path d="M-40 {H}H820V{H+14}H-40Z" fill="{C["tl"]}"/>'+waves(0,780,H+20,980,C['tl'],3,30,.75,.9)+waves(0,780,H+20,980,C['td'],8,16,.45,.9)+glint(530,H+10,H+90,120,C['apr'],5,8)
    bo=boat(330,846,.5)+boat(690,838,.44,sail2=C['apr'])
    cam=Cam(400,H+4,1010,0,14,4.4)
    shore=f'<path d="M-40 946Q180 900 420 902Q640 906 820 936V1200H-40Z" fill="{C["cream"]}"/><path d="M-40 960Q180 912 420 912Q640 916 820 950V1200H-40Z" fill="{C["sand"]}"/>'
    pl=[(-2.4,16.2,1.9,'ready','#C98355',C['cream'],C['coral'],C['wine']),(2.5,14.6,1.9,'wait','#A9633A',C['apr'],C['ink'],C['ink'],True),(-1.9,4.6,1.9,'fore','#B8703F',C['coral'],C['cream'],C['ink']),(2.6,6.2,1.9,'smash','#D79867',C['cream'],C['teal'],C['brick'],True)]
    fg=palm(26,1220,420,54,1.35,C['teal'],C['td'],C['brick'],2)+palm(752,1225,330,-34,1.15,C['teal'],C['td'],C['brick'],5)
    bl=f'<g class="flym">{ball(0,0,7.5,"#E5FF2B",C["cream"],1.4)}</g>'
    return ''.join([lay(vb,sky,.10,0),lay(vb,cl,.16,14),lay(vb,sun,.30,6),lay(vb,t,.18,3,'tt')]+[lay(vb,x,d,0) for x,d in zip(m,(.12,.07,.04))]+[lay(vb,sea+bo,0,0),lay(vb,shore+court(cam,pl)+bl,0,0),lay(vb,fg,-.04,-10)])

def sea_scene(): pass
def mapart(m=False):
    """Схема побережья. m = телефон"""
    if not m:
        W,Hh=1600,660
        coast='M-20 640Q60 560 120 500Q168 440 250 414Q360 382 500 372Q610 366 690 392Q730 410 770 398Q800 386 830 412Q900 436 990 430Q1120 424 1230 452Q1380 492 1620 474'
        land=coast+'L1620 -20L-20 -20Z'
        lab=[(168,560,'Кемер','start',-52),(772,452,'Калеичи','middle',0),(1440,436,'Белек','middle',0),(890,560,'Средиземное море','middle',0)]
        mts=ridge([(-40,300),(40,176),(96,220),(168,120),(240,196),(318,150),(400,226),(470,196),(560,262),(640,300)],330,'#7FB9A8','#4F9C93',21,snow=C['cream'],snowy=168)+ridge([(-40,330),(30,268),(110,330),(190,282),(280,344),(360,318),(450,372)],400,'#35908A','#1D7472',22)
        bt=boat(420,560,.8)+boat(1160,590,.7,sail2=C['apr'])+boat(700,500,.42)
        pal=palm(610,362,92,10,.52,C['teal'],C['td'],C['brick'],3)+palm(655,372,70,-8,.42,C['teal'],C['td'],C['brick'],4)+palm(1290,456,86,-8,.5,C['teal'],C['td'],C['brick'],5)+palm(1330,462,64,8,.4,C['teal'],C['td'],C['brick'],6)+palm(960,424,70,8,.42,C['teal'],C['td'],C['brick'],7)
        pins=[(470,358,'V7 Padel Antalya','Коньяалты',1),(1080,410,'Lara Padel Club','Муратпаша / Лара',0),(1230,300,'Padel Park','Лара, Дюзагач, Эфелер',0)]
        fs=27
    else:
        W,Hh=780,820
        coast='M-20 700Q20 610 60 560Q110 500 190 486Q270 474 330 500Q360 514 390 502Q440 520 500 516Q600 512 800 548'
        land=coast+'L800 -20L-20 -20Z'
        lab=[(92,690,'Кемер','start',-56),(690,604,'Белек →','middle',0),(430,640,'Средиземное море','middle',0)]
        mts=ridge([(-30,300),(30,196),(84,240),(150,140),(220,216),(290,180),(370,270),(430,330)],350,'#7FB9A8','#4F9C93',21,snow=C['cream'],snowy=188)+ridge([(-30,350),(40,296),(110,356),(180,318),(270,400)],420,'#35908A','#1D7472',22)
        bt=boat(330,740,.9)+boat(640,700,.7,sail2=C['apr'])
        pal=palm(300,488,110,8,.6,C['teal'],C['td'],C['brick'],3)+palm(700,526,110,-8,.6,C['teal'],C['td'],C['brick'],5)
        pins=[(150,470,'V7 Padel Antalya','Коньяалты',1),(560,494,'Lara Padel Club','Муратпаша / Лара',0),(560,250,'Padel Park','Лара, Дюзагач, Эфелер',0)]
        fs=31
    o=f'<rect width="{W}" height="{Hh}" fill="{C["sea"]}"/>'+waves(0,W,470,Hh,C['tl'],31,40,.7)+waves(0,W,470,Hh,C['td'],32,22,.4)
    o+=f'<path d="{land}" fill="{C["tl"]}" opacity=".55" transform="translate(0 24)"/><path d="{land}" fill="{C["cream"]}" transform="translate(0 9)"/><path d="{land}" fill="{C["sand"]}"/>'+stip(f'<path d="{land}" fill="FILL"/>','brick','dn',.28)
    hy=(330,414) if not m else (350,440)
    o+=mts
    hl=[(f'M-40 {hy[1]+30}V{hy[1]-16}Q60 {hy[1]-52} 170 {hy[1]-14}Q270 {hy[1]-54} 380 {hy[1]-30}Q430 {hy[1]-36} 470 {hy[1]-4}Q380 {hy[1]-6} 250 {hy[1]-2}Q150 {hy[1]+20} 90 {hy[1]+64}Q40 {hy[1]+120} -40 {hy[1]+190}Z','#1D7472')]
    if not m: hl.insert(0,(f'M330 384Q420 316 520 330Q610 300 700 340Q740 352 780 372Q640 356 500 366Q420 366 330 384Z','#4F9C93'))
    else: hl.insert(0,(f'M250 430Q330 350 420 340Q470 336 520 372Q440 390 400 430Q330 420 250 430Z','#4F9C93'))
    for d,c in hl: o+=f'<path d="{d}" fill="{c}"/>'
    o+=pal+bt
    if m: o=f'<rect y="-170" width="780" height="200" fill="{C["sand"]}"/>'+o
    if not m:
        import random as _r
        o+=f'<g fill="{C["brick"]}">'+''.join(f'<path d="M{x} {y}v-{h}l{w/2} -{w*.45:.0f}l{w/2} {w*.45:.0f}v{h}Z" fill="{c}"/>' for x,y,w,h,c in((722,396,26,26,C['cream']),(746,398,22,38,C['cop']),(766,397,28,24,C['brick']),(792,392,20,32,C['cream'])))+'</g>'
        o+=f'<g transform="translate(1466 236) scale(.86)"><circle r="62" fill="{C["cream"]}"/><path d="M0 -52L12 0L0 52L-12 0Z" fill="{C["td"]}"/><path d="M0 -52L12 0H-12Z" fill="{C["coral"]}"/><text y="-68" text-anchor="middle" font-family="Jost" font-weight="800" font-size="24" fill="{C["td"]}">С</text></g>'
    for x,y,t,an,ro in lab: o+=f'<text x="{x}" y="{y}" text-anchor="{an}" font-family="Jost" font-weight="600" font-size="{fs-3}" letter-spacing="2" fill="{C["cream"] if "море" in t or t=="Калеичи" or m else C["td"]}" transform="rotate({ro} {x} {y})">{t}</text>' if t!='Кемер' else f'<text x="{x+30}" y="{y}" font-family="Jost" font-weight="600" font-size="{fs-3}" letter-spacing="2" fill="{C["cream"]}">Кемер ↙</text>'
    for x,y,t,s2,own in pins:
        c=C['coral'] if own else C['td'];w=(len(t)*.60+1.6)*fs;w2=(len(s2)*.52)*(fs-5)+fs*1.6;w=max(w,w2);h=fs*2.9;yy=y-46-h
        xx=max(12,min(W-12-w,x-w/2))
        o+=f'<g class="pin"><path d="M{x-13} {y-52}L{x} {y-10}L{x+13} {y-52}Z" fill="{c}"/><rect x="{xx:.0f}" y="{yy:.0f}" width="{w:.0f}" height="{h:.0f}" rx="10" fill="{c}"/><text x="{xx+w/2:.0f}" y="{yy+fs*1.32:.0f}" text-anchor="middle" font-family="Jost" font-weight="800" font-size="{fs}" fill="{C["ink"] if own else C["cream"]}">{t}</text><text x="{xx+w/2:.0f}" y="{yy+fs*2.32:.0f}" text-anchor="middle" font-family="Jost" font-weight="600" font-size="{fs-5}" fill="{C["ink"] if own else C["cream"]}">{s2}</text></g>'+ball(x,y,13,"#E5FF2B",C['td'],2)
    return f'<svg viewBox="0 {-170 if m else 0} {W} {Hh+(170 if m else 0)}" role="img" aria-label="Схема побережья Антальи: V7 Padel Antalya в Коньяалты, Lara Padel Club и Padel Park в районе Лары">{o}</svg>'
def sail(k):
    """парусник цены; k = 1, 1.5, 2: высота паруса пропорциональна времени"""
    h=150*k+60;w=150+22*k;b=300-0
    return f'<svg viewBox="-150 {-h-26:.0f} 320 {h+92:.0f}" class="boat" aria-hidden="true"><g class="bob"><path d="M-3 -34V{-h:.0f}H3V-34Z" fill="{C["ink"]}"/><path d="M-12 -40L-12 {-h+14:.0f}Q{-w*.62:.0f} {-h*.42:.0f} {-w*.76:.0f} -44Q-60 -58 -12 -40Z" fill="{C["coral"]}"/><path d="M12 -40L12 {-h+2:.0f}Q{w*.92:.0f} {-h*.5:.0f} {w*.84:.0f} -46Q70 -62 12 -40Z" fill="{C["cream"]}"/>{stip(f'<path d="M12 -40L12 {-h+2:.0f}Q{w*.92:.0f} {-h*.5:.0f} {w*.84:.0f} -46Q70 -62 12 -40Z" fill="FILL"/>','brick','dn',.35)}<path d="M3 {-h:.0f}l34 9l-34 9Z" fill="#E5FF2B"/><path d="M-128 -30H146Q134 8 96 18H-84Q-118 6 -128 -30Z" fill="{C["ink"]}"/><path d="M-125 -18H142L139 -9H-122Z" fill="{C["apr"]}"/></g></svg>'
def topparasol(x,y,r,a,b,n=12,cls=''):
    o=''
    for i in range(n):
        t0=2*math.pi*i/n;t1=2*math.pi*(i+1)/n;tm=(t0+t1)/2
        p0=(x+r*math.cos(t0),y+r*math.sin(t0));p1=(x+r*math.cos(t1),y+r*math.sin(t1));pm=(x+r*1.09*math.cos(tm),y+r*1.09*math.sin(tm))
        o+=f'<path d="M{f(x)} {f(y)}L{f(p0[0])} {f(p0[1])}Q{f(pm[0])} {f(pm[1])} {f(p1[0])} {f(p1[1])}Z" fill="{a if i%2 else b}"/>'
    return f'<ellipse cx="{x-r*.34:.0f}" cy="{y+r*.36:.0f}" rx="{r*1.02:.0f}" ry="{r*1.0:.0f}" fill="{C["brick"]}" opacity=".34"/><g class="{cls}" style="transform-origin:{x}px {y}px">{o}<circle cx="{x}" cy="{y}" r="{r*.07:.1f}" fill="{C["ink"]}"/></g>'
def beach():
    o=f'<rect width="900" height="760" fill="{C["sand"]}"/>'+stip('<rect width="900" height="760" fill="FILL"/>','brick','up',.3)
    o+=f'<path d="M0 640Q160 590 330 630Q520 676 700 622Q820 592 900 620V760H0Z" fill="{C["cream"]}"/><path d="M0 664Q160 612 330 652Q520 698 700 644Q820 614 900 642V760H0Z" fill="{C["tl"]}"/><path d="M0 704Q170 656 330 692Q520 734 700 684Q820 656 900 682V760H0Z" fill="{C["sea"]}"/>'
    def towel(x,y,w,h,ro,c,c2): return f'<g transform="translate({x} {y}) rotate({ro})"><rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="5" fill="{c}"/>'+''.join(f'<rect x="{-w/2}" y="{-h/2+h*k}" width="{w}" height="{h*.07}" fill="{c2}"/>' for k in(.1,.24,.7,.84))+'</g>'
    def rk(x,y,ro,c): return f'<g transform="translate({x} {y}) rotate({ro})"><path d="M-7 40H7V92H-7Z" fill="{C["ink"]}"/><path d="M0 -52C40 -52 46 -14 34 14C26 34 14 42 0 44C-14 42 -26 34 -34 14C-46 -14 -40 -52 0 -52Z" fill="{c}" stroke="{C["ink"]}" stroke-width="7"/><g fill="{C["ink"]}">'+''.join(f'<circle cx="{a}" cy="{b}" r="3.6"/>' for a in(-16,0,16) for b in(-28,-12,4))+'</g></g>'
    o+=towel(330,330,104,210,16,C['cream'],C['coral'])+towel(640,196,104,210,-14,C['teal'],C['cream'])+towel(700,470,104,210,24,C['cop'],C['cream'])
    o+=rk(328,336,40,C['teal'])+rk(640,214,-30,C['coral'])+rk(704,468,70,C['cream'])
    o+=topparasol(190,196,128,C['coral'],C['cream'],12,'sp')+topparasol(476,150,112,C['teal'],C['cream'],12,'sp')+topparasol(812,330,124,C['apr'],C['brick'],12,'sp')
    x,y=470,470;o+=f'<g class="you"><circle cx="{x}" cy="{y}" r="118" fill="{C["cream"]}" stroke="{C["brick"]}" stroke-width="5" stroke-dasharray="3 15" stroke-linecap="round"/><text x="{x}" y="{y+4}" text-anchor="middle" font-family="Jost" font-weight="800" font-size="62" fill="{C["brick"]}">ВЫ</text><text x="{x}" y="{y+44}" text-anchor="middle" font-family="Jost" font-weight="600" font-size="27" fill="{C["brick"]}">четвёртый</text></g>'
    o+=ball(236,520,20,'#E5FF2B',C['cream'],3)+f'<path d="M250 540q30 34 66 28" stroke="{C["cop"]}" stroke-width="4" stroke-dasharray="2 12" stroke-linecap="round" fill="none"/>'
    return f'<svg viewBox="0 0 900 760" preserveAspectRatio="xMidYMid slice" role="img" aria-label="Пляж сверху: три зонта заняты, четвёртое место ваше">{o}</svg>'
def night():
    W,H=1600,1000
    r=random.Random(9);st=''.join(f'<circle cx="{r.uniform(0,1600):.0f}" cy="{r.uniform(0,380):.0f}" r="{r.choice([1.6,2.2,3])}"/>' for _ in range(70))
    o=f'<rect width="{W}" height="{H}" fill="#0A2F3A"/><g fill="{C["cream"]}" opacity=".85">{st}</g>'+ball(1290,170,78,C['cream'],C['apr'],6)
    o+=ridge([(-60,380),(80,300),(170,350),(300,262),(410,330),(520,300),(640,372),(760,330),(880,392),(1040,360),(1200,420),(1400,410),(1660,440)],470,'#14505A','#0E3F4A',4,snow=C['cream'],snowy=290)
    o+=ridge([(-60,400),(60,360),(190,410),(330,372),(470,430),(640,410),(820,470)],470,'#0C3A45','#082A33',7)
    o+=f'<path d="M0 470H1600V1000H0Z" fill="#0D4650"/>'+waves(0,1600,486,980,'#1F8A86',3,54,.5)+glint(1290,480,620,150,C['cream'],5,11,.9)
    o+=boat(1010,560,.6,sail='#F6B26B')
    return f'<svg class="nt" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMin slice" aria-hidden="true">{o}</svg>'
def stamps():
    I=C['ink'];K=C['cream'];T=C['teal'];O=C['coral'];A=C['apr'];B=C['brick'];S=C['sand'];Y='#E5FF2B'
    rk=lambda x,y,ro,c,s=1:f'<g transform="translate({x} {y}) rotate({ro}) scale({s})"><path d="M-3 18H3V42H-3Z" fill="{I}"/><path d="M0 -26C20 -26 23 -7 17 7C13 17 7 21 0 22C-7 21 -13 17 -17 7C-23 -7 -20 -26 0 -26Z" fill="{c}" stroke="{I}" stroke-width="3.5"/><g fill="{I}">'+''.join(f'<circle cx="{a}" cy="{b}" r="1.9"/>' for a in(-8,0,8) for b in(-14,-6,2))+'</g></g>'
    tn=lambda x,y,ro,s=1:f'<g transform="translate({x} {y}) rotate({ro}) scale({s})"><path d="M-10 16L0 34L10 16" fill="none" stroke="{I}" stroke-width="3.5"/><path d="M0 32V64" stroke="{I}" stroke-width="6"/><ellipse cy="-6" rx="19" ry="25" fill="{K}" stroke="{I}" stroke-width="4"/><path d="M-16 -14H16M-18 -5H18M-16 4H16M-9 -27V15M0 -30V18M9 -27V15" stroke="{I}" stroke-width="1.2"/></g>'
    sea=lambda y,c=T:f'<path d="M0 {y}H140V170H0Z" fill="{c}"/>'+waves(0,140,y+8,168,K,y,9,.7,.32)
    hills=lambda y,a,b,sd:ridge([(-10,y),(24,y-38),(50,y-14),(84,y-52),(116,y-18),(150,y-30)],y+30,a,b,sd)
    return [
     ('Правила за 5 минут',S,f'<path d="M22 34H118V136H22Z" fill="{C["court"]}"/><path d="M22 34H118V136H22ZM70 34V136M22 66H118M22 104H118" stroke="{K}" stroke-width="3" fill="none"/><path d="M14 85H126" stroke="{I}" stroke-width="5"/>'+ball(94,52,9,Y,K,1.4)+f'<path d="M94 52Q60 74 48 118" stroke="{Y}" stroke-width="2.5" stroke-dasharray="1 7" stroke-linecap="round" fill="none"/>'),
     ('Падел и теннис: разница',A,rk(44,74,-16,O,1.25)+tn(98,66,14,1.08)+ball(70,140,8,Y,K,1.3)),
     ('Что такое падел',C['tl'],f'<path d="M20 58H120V128H20Z" fill="{K}" opacity=".6"/><path d="M8 142L20 128H120L132 142Z" fill="{C["court"]}"/><path d="M20 58V128M53 58V128M87 58V128M120 58V128M20 58H120" stroke="{I}" stroke-width="3.5" fill="none"/><path d="M14 122H126" stroke="{K}" stroke-width="4"/>'+ball(70,88,13,Y,K,2)),
     ('Ракетка и мяч',O,f'<circle cx="70" cy="82" r="52" fill="{A}"/>'+rk(64,80,24,K,1.75)+ball(112,48,12,Y,K,1.8)),
     ('Падел для детей',S,f'<path d="M0 124H140V170H0Z" fill="{A}"/><path d="M78 20L108 44L84 78L56 50Z" fill="{O}"/><path d="M78 20L84 78M56 50L108 44" stroke="{K}" stroke-width="2"/><path d="M84 78Q96 96 78 106T70 138" stroke="{I}" stroke-width="2" fill="none"/>'+rk(38,112,-14,T,.9)+ball(104,134,9,Y,K,1.4)),
     ('Корты под крышей',T,f'<path d="M8 74Q70 10 132 74L126 82Q70 28 14 82Z" fill="{K}"/><path d="M20 76V140M120 76V140M52 52V140M88 52V140" stroke="{I}" stroke-width="3.5"/><path d="M8 140H132V154H8Z" fill="{C["court"]}"/><path d="M14 112H126" stroke="{K}" stroke-width="4"/><path d="M50 14l-8 20M76 6l-8 20M104 16l-8 20" stroke="{C["tl"]}" stroke-width="4" stroke-linecap="round"/>'),
     ('Лара',C['tl'],f'<path d="M0 60H66L74 66V132H0Z" fill="{C["cop"]}"/><path d="M0 60H66L60 50H0Z" fill="{T}"/>'+''.join(f'<path d="M{x} 58V134" stroke="{K}" stroke-width="{w}"/>' for x,w in((40,8),(54,5),(28,4)))+sea(126)+f'<circle cx="106" cy="42" r="17" fill="{O}"/>'),
     ('Белек',A,f'<path d="M0 118Q70 86 140 118V170H0Z" fill="{T}"/><path d="M0 138Q70 112 140 138V170H0Z" fill="{C["td"]}"/><path d="M92 40V112" stroke="{I}" stroke-width="3"/><path d="M92 40L122 51L92 62Z" fill="{O}"/><path d="M36 60V122" stroke="{B}" stroke-width="6"/><path d="M36 26L62 66H10ZM36 46L66 92H6Z" fill="{C["td"]}"/>'),
     ('Кемер',S,f'<circle cx="104" cy="38" r="18" fill="{O}"/>'+hills(98,'#4F9C93',C['td'],3)+sea(118)+boat(58,138,.5)),
     ('Сиде',O,f'<circle cx="70" cy="80" r="46" fill="{A}"/><g fill="{K}"><path d="M26 50H114V40H26ZM30 38L70 18L104 34L100 38Z"/><path d="M32 52H44V126H32ZM56 52H68V126H56ZM80 52H92V126H80ZM103 86H115V126H103Z"/><path d="M20 126H122V136H20Z"/></g>'+sea(136)),
     ('Коньяалты',C['peach'],hills(84,'#7FB9A8',T,8)+f'<path d="M0 100H140V170H0Z" fill="{C["sea"]}"/><path d="M0 170V146Q60 104 140 112V170Z" fill="{K}"/><path d="M0 170V152Q60 112 140 120V170Z" fill="{S}"/>'+parasol(56,154,.52,O,K)+parasol(102,150,.4,T,K)),
     ('Падел в Турции',C['td'],f'<circle cx="70" cy="80" r="54" fill="{A}"/><ellipse cx="70" cy="134" rx="42" ry="9" fill="{K}"/><ellipse cx="70" cy="132" rx="27" ry="5" fill="{O}"/><path d="M46 50H94Q92 72 85 84Q81 92 85 102Q90 114 84 130H56Q50 114 55 102Q59 92 55 84Q48 72 46 50Z" fill="{K}" opacity=".75"/><path d="M48 62H92Q90 76 83 85Q78 92 83 103Q87 114 82 126H58Q53 114 57 103Q62 92 57 85Q50 76 48 62Z" fill="{B}"/><path d="M60 40Q54 32 60 24T60 10M78 40Q72 32 78 24T78 10" fill="none" stroke="{K}" stroke-width="3.500" stroke-linecap="round"/>'+ball(112,122,12,Y,K,1.8))]
