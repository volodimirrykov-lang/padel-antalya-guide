import json,re,sys,datetime as dt
sys.path.insert(0,'..')
import live
LANG,OUT,AP=sys.argv[1],sys.argv[2],sys.argv[3]  # язык, файл, путь к assets от страницы
from urllib.parse import quote
from map import *
from tr import T,LG,DAY
import pravki,ocenka
pravki.apply(T)
from ph import P as PH
from PIL import Image
RU=lambda k:T[k][LANG]
WA=live.WA+'?text='
G,GEN=live.games();days=sorted({g['date'] for g in G});col=[C['apr'],'#8FCDBF','#F3C98B','#F2A58A','#BBDDE0']
for k in [k for k in T if re.fullmatch(r'd\d',k)]: del T[k]
for i,d in enumerate(days): T[f'd{i}']={l:live.day_names([d],l)[d] for l in live.LG}
T['upd']={l:live.updated(GEN,l) for l in live.LG}
TODAY=dt.date.today().strftime('%d.%m.%Y')
for l in live.LG: T['foot'][l]=re.sub(r'\d\d\.\d\d\.20\d\d',live.FACTS_CHECKED,T['foot'][l])
# «цены» в описании — в [[…]], появляются только с новой ценой (Hub 26.12 18:28), как в заголовках тем
for l in live.LG: T['meta'][l]=live._gb.with_year(T['meta'][l])
for l in live.LG:
    if live.closed_note(l): T['hrs'][l]+='. '+live.closed_note(l)  # textContent при смене языка — без тегов
PR=live.prices();LES=live.lesson_price()
ocenka.apply(T,LES)
def st(g,full=True):
    if g['free']==0: return f'<span class="st" data-i="full">{RU("full")}</span>'
    if not re.search(r'\d',g['label']): return f'<span class="f" data-i="some">{RU("some")}</span>'
    return f'<span class="f" data-n="{g["free"]}">{RU("free1") if g["free"]==1 else RU("free").replace("{n}",str(g["free"]))}</span>'
def im(k,sizes,cls='',st='',cap='',lazy=True,fig=True):
    b,s=[Image.open(f'img/{k}{n}.webp').size for n in('','-s')]
    al=f'alt="{RU("a_"+k)}" data-a="a_{k}"' if 'a_'+k in T else 'alt="V7 Padel Antalya"'
    i=f'<img {"loading=lazy " if lazy else "fetchpriority=high " if k=="s1" else ""}decoding="async" src="{AP}img/{k}.webp" srcset="{AP}img/{k}-s.webp {s[0]}w,{AP}img/{k}.webp {b[0]}w" sizes="{sizes}" width="{b[0]}" height="{b[1]}" {al} data-photo="{PH[k][1]}.jpg">'
    if PH[k][6] and not live.FACES:  # крупные лица — только после ответа Насти (Hub 26.12)
        i=f'<span class="noface" style="aspect-ratio:{b[0]}/{b[1]}" role="img" aria-label="V7 Padel Antalya"></span>'
    if not fig: return i
    return f'<figure class="print {cls}" style="{st}">{i}'+(f'<figcaption data-i="{cap}">{RU(cap)}</figcaption>' if cap else '')+'</figure>'
tk=near=nx=''
# 3: сначала игры с местами строго по времени, потом заполненные строго по времени
# Hub 26.12 09:40 п.3: сверху — игры для любого уровня (ALL LEVELS, Mexicano) с местами; рейтинговые, парные и полные — под «Все игры недели»
OPEN=lambda g:g['free'] and ('ALL LEVELS' in g['title'].upper() or 'MEXICANO' in g['title'].upper()) and 'RANKED' not in g['title'].upper() and 'PAIR' not in g['title'].upper()
# Hub 09:59 п.3: порядок дней не ломать — всё по дате и часу, игры для любого уровня выделены
G=sorted(G,key=lambda g:(g['date'],g['from']))
if not any(g['free'] and 'BEGINNER' in g['title'].upper() for g in G): T['tf']=T['tf0']  # п.2: совет про турнир новичков — только если он есть в списке
VIS={id(g) for g in [g for g in G if OPEN(g)][:4]} or {id(g) for g in [g for g in G if g['free']][:2]}
HID=len(G)-len(VIS)
BIG=dict(r_mex='gm',r_all='ga')  # крупно смысл, название мелко второй строкой
def rule(t):
    t=t.upper()
    if 'MEXICANO' in t: return 'r_mex'
    if 'PAIR AMERICANO' in t: return 'r_pair'
    if 'RANKED' in t and '1100+' in t: return 'r_rk2'
    if 'RANKED' in t and 'TO 1100' in t: return 'r_rk1'
    if 'LADY' in t: return 'r_lady'
    if 'ALL LEVELS' in t: return 'r_all'
# 1: в билет первого экрана — ближайшая ALL LEVELS с местами, иначе ближайшая с местами
NX=next((g for g in G if g['free'] and 'ALL LEVELS' in g['title']),None);NXK='nxt'
if NX is None: NX=next((g for g in G if g['free']),None);NXK='nxt_any'
for g in G:
    i=days.index(g['date']);x=g['free']==0;k='wait' if x else 'join';dm='.'.join(g['date'].split('-')[:0:-1]);ti=g['title'].replace("'",'’')
    tk+=f'<li{" class=m" if id(g) in VIS else ""}><a class="tkt{" x" if x else ""}{" o" if OPEN(g) else ""}" style="--c:{col[i%len(col)]}" href="{g["url"]}"><span class="b"><span class="dd"><b data-i="d{i}">{RU(f"d{i}")}</b>{dm}</span><span class="w"><time>{g["from"]}–{g["to"]}</time>{f'<strong data-i="{BIG[rule(ti)]}">{RU(BIG[rule(ti)])}</strong><small class="rl tn">{ti}</small>' if rule(ti) in BIG else f'<strong>{ti}</strong>'+(f'<small class="rl" data-i="{rule(ti)}">{RU(rule(ti))}</small>' if rule(ti) else '')}</span></span><span class="s">{st(g)}<span class="j" data-i="{k}">{RU(k)}</span></span></a></li>'
    if g is NX:
        nx=f'<a class="nx" href="{g["url"]}"><span><small data-i="{NXK}">{RU(NXK)}</small><b><span data-i="d{i}">{RU(f"d{i}")}</span> {dm}, {g["from"]}</b><span class="t">{ti}</span></span><span class="j" data-i="join">{RU("join")}</span></a>'
    if 'ALL LEVELS' in g['title'] and g['free'] and near.count('<a')<3:
        near+=f'<a href="{g["url"]}"><b><span data-i="d{i}">{RU(f"d{i}")}</span> {g["from"]}</b><span>{ti}</span>{st(g).replace("span","i").replace(chr(34)+"f"+chr(34),chr(34)*2)}</a>'
SL=['padel-rules-how-to-play','padel-vs-tennis','what-is-padel','padel-racket-ball-guide','kids-padel-antalya','indoor-padel-antalya','padel-lara-antalya','padel-belek','padel-kemer','padel-side','konyaalti-padel-kortlari','padel-in-turkey']
KY=['g0','g1','g2','g3','g4','g5','lara','belek','kemer','side','kon','g11']
stl=''.join(f'<li><a data-g="{s}"><span class="stp"><svg viewBox="0 6 140 158" style="background:{b}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{i}</svg></span><span data-i="{k}">{RU(k)}</span></a></li>' for (t,b,i),s,k in zip(stamps(),SL,KY))
XT=''.join(f'<a data-g="{s}" data-i="x{n}">{RU(f"x{n}")}</a>' for n,s in enumerate(['best-padel-antalya','padel-court-prices-antalya','padel-lessons-antalya','padel-antalya-open-play','tournaments-antalya-this-week']))
SLA=SL+re.findall('data-g="([^"]+)"',XT)
def ic(bg,inner): return f'<svg viewBox="0 0 220 190" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect width="220" height="190" fill="{bg}"/>{inner}</svg>'
ICL=ic(C['apr'],f'<circle cx="146" cy="72" r="38" fill="{C["coral"]}"/><path d="M0 104H220V190H0Z" fill="{C["sea"]}"/>'+waves(0,220,108,140,C['tl'],5,10,.8,.5)+f'<path d="M0 146Q110 124 220 140V190H0Z" fill="{C["sand"]}"/>'+palm(48,156,104,16,.6,C['teal'],C['td'],C['brick'],3)+court_ic(98,144,.72,'oop'))
ICP=ic(C['tl'],f'<circle cx="160" cy="44" r="22" fill="{C["cream"]}"/>'+ridge([(-20,110),(30,70),(66,96),(112,52),(150,92),(190,64),(240,104)],130,'#35908A','#1D7472',5)+f'<path d="M0 118Q110 96 220 118V190H0Z" fill="{C["sand"]}"/>'+court_ic(30,126,.6,'ro')+court_ic(96,140,.6,'ro')+court_ic(160,122,.6,'ro')+palm(200,176,66,-8,.4,C['teal'],C['td'],C['brick'],8))
CI=f'<svg viewBox="0 0 300 206" role="img" aria-label="{RU('sca')}"><path d="M6 66L107 16L208 66" fill="none" stroke="{C["brick"]}" stroke-width="11" stroke-linejoin="round" stroke-linecap="round"/><path d="M32 60V48M57 60V36M82 60V24M107 60V14M132 60V24M157 60V36M182 60V48" stroke="{C["brick"]}" stroke-width="3"/><path d="M10 66H204" stroke="{C["brick"]}" stroke-width="5"/>'+ball(262,38,24,C["coral"],C["cream"],3)+''.join(f'<path d="M262 6V-2" transform="rotate({a} 262 38)" stroke="{C["coral"]}" stroke-width="5" stroke-linecap="round"/>' for a in(-135,-90,-45,45,90,135,180))+f'<g transform="translate(14 78)">{court_ic(0,2,1.98,"rrr",0)}</g>{court_ic(236,80,1.98,"o",0)}<g font-family="Jost,sans-serif" font-weight="800" font-size="30" text-anchor="middle" fill="{C["ink"]}"><text x="107" y="203">3</text><text x="262" y="203">1</text></g></svg>'
# корт сверху на пляже
def ctop():
    W,H=900,600;x0,x1,y0,y1=130,770,112,488;m=(x0+x1)/2;ym=(y0+y1)/2;s=164/2
    o=f'<rect width="{W}" height="{H}" fill="{C["sand"]}"/>'+stip(f'<rect width="{W}" height="{H}" fill="FILL"/>','brick','dn',.3)
    o+=f'<path d="M0 556Q120 530 240 552T480 548T720 554T900 540V600H0Z" fill="{C["cream"]}"/><path d="M0 570Q120 546 240 566T480 562T720 568T900 554V600H0Z" fill="{C["sea"]}"/>'
    o+=f'<rect x="{x0-14}" y="{y0-2}" width="{x1-x0+22}" height="{y1-y0+18}" fill="{C["brick"]}" opacity=".3"/><rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="{C["court"]}"/><path d="M{x0} {y0}H{m}L{m-120} {y1}H{x0}Z" fill="#174B7E" opacity=".5"/>'
    sl=x0+44;sr=x1-44
    o+=f'<path d="M{sl} {y0}V{y1}M{sr} {y0}V{y1}M{sl} {ym}H{sr}" stroke="{C["cream"]}" stroke-width="5"/>'
    o+=f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="none" stroke="{C["cream"]}" stroke-width="7"/><rect x="{x0-8}" y="{y0-8}" width="{x1-x0+16}" height="{y1-y0+16}" fill="none" stroke="{C["ink"]}" stroke-width="5"/>'
    o+=''.join(f'<path d="M{x} {y0-14}v10M{x} {y1+4}v10" stroke="{C["ink"]}" stroke-width="7"/>' for x in range(x0,x1+1,80))
    o+=f'<path d="M{m-6} {y0-16}V{y1+16}" stroke="{C["ink"]}" stroke-width="3" opacity=".35"/><path d="M{m} {y0-18}V{y1+18}" stroke="{C["cream"]}" stroke-width="13"/>'
    tw=lambda x,y,r,a,b:f'<g transform="translate({x} {y}) rotate({r})"><rect x="-24" y="-44" width="48" height="88" fill="{b}"/><path d="M-24 -30H24M-24 -10H24M-24 10H24M-24 30H24" stroke="{a}" stroke-width="9"/></g>'
    o+=tw(200,50,72,C['coral'],C['cream'])+tw(852,300,8,C['teal'],C['cream'])+tw(610,46,96,C['cop'],C['cream'])
    o+=topparasol(66,72,62,C['coral'],C['cream'])+topparasol(838,84,66,C['teal'],C['cream'])+topparasol(54,452,56,C['cream'],C['cop'])+topparasol(846,470,44,C['coral'],C['cream'])
    return f'<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{o}{ball(352,262,11,"#E5FF2B",C["cream"],2)}</svg>'
def fin():
    W,H=1440,620
    o=f'<rect width="{W}" height="{H}" fill="{C["apr"]}"/>'+rays(980,360,1400,C['peach'],26,.75)+cloud(180,70,.6,C['cream'],.9)+cloud(760,80,.5,C['cream'],.8)+ball(980,340,190,C['coral'],C['cream'],13)+stip('<circle cx="980" cy="340" r="190" fill="FILL"/>','brick','dn',.8)
    o+=ridge([(-40,400),(60,330),(150,376),(260,300),(360,372),(470,340),(600,410),(760,392),(900,440)],470,G1,G2,14,snow=C['cream'],snowy=326)+ridge([(560,450),(700,410),(840,436),(990,396),(1130,430),(1290,384),(1470,420)],470,G3,'#1D7472',19)
    o+=f'<path d="M0 440H{W}V{H}H0Z" fill="{C["sea"]}"/>'+waves(0,W,452,H,C['tl'],41,36,.75)+waves(0,W,452,H,C['td'],42,22,.4)+glint(980,452,560,170,C['apr'],5,10)+boat(640,540,.7)+boat(1370,500,.45,sail2=C['apr'])
    return f'<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice" aria-hidden="true">{o}</svg>'
logo=f'<svg viewBox="0 0 60 60" width="42" height="42" aria-hidden="true"><clipPath id="lg"><path d="M4 8Q4 4 8 4H52Q56 4 56 8V52Q56 56 52 56H8Q4 56 4 52Z"/></clipPath><g clip-path="url(#lg)"><rect width="60" height="60" fill="{C["peach"]}"/>{ball(35,26,14,C["coral"],C["cream"],2.2)}<path d="M0 36L15 20L25 33L33 27L46 40H60V60H0Z" fill="{C["td"]}"/><path d="M0 46Q8 41 15 46T30 46T45 46T60 46V60H0Z" fill="{C["tl"]}"/></g><rect x="4" y="4" width="52" height="52" rx="4" fill="none" stroke="{C["cream"]}" stroke-width="4"/></svg>'
WI='<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15l-1.3 4.9 5-1.3A10 10 0 1 0 12 2Zm0 18.2c-1.5 0-3-.4-4.200-1.200l-.3-.2-3 .8.8-2.900-.2-.3A8.200 8.200 0 1 1 12 20.200Zm4.500-6.100c-.2-.1-1.500-.7-1.700-.8s-.4-.1-.6.100-.6.800-.8 1-.3.200-.5.100a6.700 6.700 0 0 1-3.300-2.900c-.3-.4.200-.4.700-1.300v-.5l-.8-1.800c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.300c-.200.300-.9.900-.9 2.200s.9 2.500 1.100 2.700a10 10 0 0 0 3.800 3.400c1.400.6 2 .7 2.700.6.4-.1 1.300-.5 1.500-1.100s.2-1 .1-1.100-.200-.2-.5-.3Z"/></svg>'
PM=f'<svg class="pm" viewBox="0 0 200 110" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="2.6"><circle cx="54" cy="55" r="46"/><circle cx="54" cy="55" r="31"/><path d="M104 32Q122 22 140 32T176 32T210 32M106 48Q124 38 142 48T178 48T210 48M106 64Q124 54 142 64T178 64T210 64M102 80Q120 70 138 80T174 80T210 80"/></g><path id="pmc" d="M54 55m-35.500 0a35.500 35.500 0 1 1 71 0a35.500 35.500 0 1 1 -71 0" fill="none"/><text font-family="Jost,sans-serif" font-weight="800" font-size="13" letter-spacing="2.200" fill="currentColor"><textPath href="#pmc">PADEL ANTALYA · ANTALYA ·</textPath></text><text x="54" y="59.5" text-anchor="middle" font-family="Jost,sans-serif" font-weight="800" font-size="13" fill="currentColor">25.12.26</text></svg>'
(_,sb,si)=list(stamps())[3]
PHS=dict(
 F_s1=im('s1','(max-width:600px) 160px,(max-width:1100px) 44vw,460px','s1','--r:2.2deg','c_frd',False),
 F_s2=im('s2','(max-width:600px) 125px,(max-width:1100px) 23vw,290px','s2','--r:-4deg','c_run',False),
 F_s3=im('s3','(max-width:600px) 125px,(max-width:1100px) 23vw,330px','s3','--r:-2deg','c_joy',False),
 F_t1=im('t1','(max-width:600px) 300px,(max-width:1100px) 34vw,600px','t1','--r:1.4deg',''),
 F_t2=im('t2','(max-width:600px) 190px,(max-width:1100px) 34vw,300px','t2','--r:-2.4deg','c_win'),
 F_t3=im('t3','(max-width:600px) 200px,(max-width:1100px) 34vw,300px','t3','--r:2.6deg','c_sm',False),
 F_one=im('one','(max-width:600px) 340px,(max-width:1100px) 44vw,600px','','','c_five'),
 F_club=im('club','(max-width:600px) 360px,520px',fig=False),
 F_roof=im('roof','(max-width:820px) 52vw,640px','','','ra'),
 F_sky=im('sky','(max-width:820px) 45vw,420px','','','rb'),
 F_four=im('four','(max-width:600px) 250px,420px','fo','--r:-2.5deg','c_four'),
 F_l1=im('l1','(max-width:600px) 190px,360px','','','c_co'),
 F_l2=im('l2','(max-width:600px) 180px,330px','','','c_sw'),
 F_f1=im('f1','(max-width:600px) 330px,500px','','','c_cof'),
 F_f2=im('f2','(max-width:600px) 280px,440px','','','c_ev'))
# Hub 09:40 п.2: «падел за минуту» — три рисованные марки макета 57 и марка ракеток гида (рисунки, не фото)
import subprocess
MS=json.loads(subprocess.run([sys.executable,'-c','import hero,json;print(json.dumps(hero.minute()))'],cwd='../tr',capture_output=True,text=True,check=True).stdout)
MS=MS[:3]+[f'<svg viewBox="0 6 140 158" style="background:{sb}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{si}</svg>']
MIN=''.join(f'<li><div class="stp">{s}</div><div class="mx"><h3 data-i="m{n}">{RU(f"m{n}")}</h3><p data-i="m{n}p">{RU(f"m{n}p")}</p></div></li>' for n,s in enumerate(MS,1))
YL=''.join(f'<a data-g="{s}" data-i="y{n}">{RU(f"y{n}")}</a>' for n,s in enumerate(ocenka.YS))
SLA+=ocenka.YS
MPL=RU('mp').replace('{mp}',f'<a href="{ocenka.MP}">Matchpoint</a>')
def _g(m):
    u,own=live.guide_href(m[2],LANG)
    a=m[1]
    if not own: a=a.replace(' class="',' class="en ') if ' class="' in a else a+' class="en"'
    return f'<a{a} href="{u}"'+('' if own else ' hreflang="en"')
for _k in T:  # ссылки на гиды внутри текстов (7: «с ребёнком»)
    if 'data-g=' in T[_k][LANG]: T[_k][LANG]=re.sub(r'<a((?: class="[^"]*")?(?: style="[^"]*")?) data-g="([\w-]+)"',_g,T[_k][LANG])
R=dict(**PHS,XT=XT,GRV=ocenka.GRV,MIN=MIN,YL=YL,MPL=MPL,LQ=RU('lq'),PGS='{}',SLA='[]',SPI=f'<svg viewBox="0 6 140 158" style="background:{sb}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{si}</svg>',DEFS=DEFS.replace('href="img/','href="'+AP+'img/'),LOGO=logo,WI=WI,PM=PM,MAPW=wide(RU('h1s'),RU('h1b')),MAPT=tall(RU('h1s'),RU('h1b')),TK=tk,NX=nx,NEAR=near,STAMPS=stl,ICL=ICL,ICP=ICP,CI=CI,COURT=ctop(),FIN=fin(),
 LGU=LANG.upper(),LANGS=''.join(f'<a href="{live.rel(LANG,l)}" lang="{l}" hreflang="{l}"'+(' aria-current="true"' if l==LANG else '')+f' aria-label="{pravki.LN[l]}">{l.upper()}</a>' for l in LG),
 HEADX=live.head_extra(LANG,RU('title'),RU('meta'),RU('h1')),MORE=f'{RU("more")} (+{HID})',MAPS=live.MAPS,CONTACT=live.contact_line(),
 ALT=''.join(f'<link rel="alternate" hreflang="{l}" href="{live.page_url(l)}">' for l in LG)+f'<link rel="alternate" hreflang="x-default" href="{live.page_url("en")}"><link rel="canonical" href="{live.page_url(LANG)}">',
 AP=AP,LG1=LANG,PR2=live.two_line(LANG),PR2JS=live.two_js('dur'),WAJ=json.dumps(WA),PJ=json.dumps([[pp,c,f'm{m}']+([e,ec] if e else [])+([a,ac] if a else []) for m,pp,c,e,ec,a,ac in live.pj_rows()]).replace('[[','[ ['),Q0=str(PR[0][1]),C0=str(PR[0][2]),TLB=(f'<p class="tlab" style="font-size:15px;font-weight:700;margin:0 0 6px">{live.main_label(LANG)}:</p>' if live.main_label(LANG) else ''),HP=live.hero_pair(LANG),MLB=(f'<p class="mlab" style="font-size:clamp(18px,1.6vw,22px);font-weight:700;margin:10px 0 0">{live.main_label(LANG)}</p>' if live.main_label(LANG) else ''),
 CRT=RU('crt').replace('{x}',str(PR[0][2])).replace('{l}',RU('m60')).replace(' ₺','&nbsp;₺'),
 TABS=''.join(f'<button aria-pressed="{"true" if i==0 else "false"}"><span data-i="{k}">{RU(k)}</span><b>{p}&nbsp;₺</b><small><span data-i="cw">{RU("cw")}</span> {p*4}&nbsp;₺</small></button>' for i,(k,p) in enumerate((f'm{m}',pp) for m,pp,_ in PR)),
 JSON=json.dumps({k:[v[LANG]] for k,v in T.items()},ensure_ascii=False,separators=(',',':')).replace('</','<\\/'),LGS=json.dumps([LANG]))
for i in (0,1,2,3,5,6): R[f'W{i}']=WA+quote(RU(f'w{i}'))
R['W4']=WA+quote(RU('w4').replace('{t}',RU('m60')))
h=open('src.html',encoding='utf8').read()
import kluby   # полный список клубов Антальи (владелец 02.01): en, ru, tr
R['KLUBY']='<!--KLUBY-->'   # «открытки районов» ставим после сборки: марки тем берём с готовой страницы (макет Hub 12:13)
R['KLJ']=''   # первый экран как на живом сайте, без пятой кнопки (макет Hub 12:13)
for k,v in R.items(): h=h.replace('{{'+k+'}}',v)
h=h.replace('<!--KLUBY-->',kluby.otkrytki(LANG,h)).replace('<h3>V7 Padel Antalya</h3>','<h3>V7 Padel Antalya*</h3>',1)
if R['KLUBY']: h=h.replace('</style>',kluby.CSS2+'</style>',1)
if R['KLUBY']: h=re.sub(r'<article class="oc" id="c[23]">.*?</article>\n?','',h,flags=re.S)
if R['KLUBY']: h=h.replace('href="#c2"','href="#'+kluby.kid('Padel Park Lara')+'"').replace('href="#c3"','href="#'+kluby.kid('Padel Park Efeler Arena')+'"')   # метки карты — на строку клуба (Dev 12:07)   # Padel Park Lara и Efeler — только в полном списке (Hub 11:55)
h=re.sub(r'\{\{(\w+)\}\}',lambda m:RU(m[1]),h)
h=re.sub(r'<a((?: class="[^"]*")?(?: style="[^"]*")?) data-g="([\w-]+)"',_g,h)
assert 'data-g=' not in h and '{{' not in h
open(OUT,'w',encoding='utf8').write(h);print(len(h.encode())//1024,'КБ')
