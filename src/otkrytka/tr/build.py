"""Турецкая главная: python3 build.py собирает index.html из src.html, tr.py, ph.py, map.py, hero.py."""
import json,re,sys,datetime as dt
sys.path.insert(0,'..')
import live
OUT,AP=sys.argv[1],sys.argv[2]
from urllib.parse import quote
from map import *
import hero
from tr import T,LG,DAY
def _pravki(name='pravki'):
    # общие с 56 тексты правок новичка 26.12; грузим из tourist/, не трогая здешние tr, ph, map
    import importlib.util,pathlib
    d=pathlib.Path(__file__).resolve().parent.parent/'tourist';own=sys.modules.pop('tr')
    sys.path.insert(0,str(d))
    try:
        s=importlib.util.spec_from_file_location(name,d/f'{name}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    finally:
        sys.path.remove(str(d));sys.modules['tr']=own
    return m
pravki=_pravki();ocenka=_pravki('ocenka')
LNT=dict(en='İngilizce',tr='Türkçe',ru='Rusça',de='Almanca',es='İspanyolca',fr='Fransızca',uk='Ukraynaca',pl='Lehçe')  # без кириллицы на турецкой странице
for _k,_v in pravki.N.items():
    if not _k.startswith('a_') and _k not in ('lead','c_co','pst1','sh','fp'): T[_k]=_v['tr']  # вводный текст 57 остаётся свой (Hub: турецкий текст и блок «Hiç oynamadın mı?» не трогать)
T.update(fee='Katılım ücreti racket.id’de',nxt='Her seviyeye açık sıradaki akşam oyunu',lb='Ders ayırt',fb='İlk dersini planla',eve='Öğleden sonra ve akşam',free='{n} kişilik yer var',
 m3p='Topu yere sektir, bel hizasında ya da daha aşağıda vur. Sayılar tenisteki gibi.',sch='Ölçeksiz kroki',mg='Diğer konular:',nxt_any='Boş yeri olan ilk oyun',
 m4p='Raket ve top kulüpte kiralanır. Spor ayakkabını giy, gel.',ppp='Üç noktada üstü kapalı ve açık kortlar.',
 # 26.12: кадры заменены (Hub 08:11) — подписи под новые снимки
 a_s1='Açık kortta oynayan iki kadın, uzaktan',a_s3='Açık kortta topa vuran beyazlı bir kadın',
 a_t2='Tente altındaki kortta topa vuran bir adam',a_t3='Cam duvarın önünde topa uzanan bir oyuncu',
 a_sky='Gökyüzü altında açık kortta iki kadın',a_l1='File başında el çakan dört kadın',
 a_l2='Gün batımında çatı altındaki kortta oynayan iki kişi',a_f2='Kortun yanında kahve masasında oturan arkadaşlar',
 # Hub 26.12 10:48: o akşamın kareleri kaldırıldı — gündüz çekiminden yeni kareler
 a_s2='Kortta el çakan iki kadın',c_s2='güzel puandı!',
 a_t1='Mavi kortta vuruşa hazırlanan bir kadın, arkadan',c_t1='sıra bizde',
 a_f1='Maçtan sonra kort kenarında masada oturan iki kadın',c_f1='maç bitti, sohbet bitmedi')
# Hub 26.12 09:40: шесть переделок — общие тексты из tourist/ocenka.py
for _k in ('ppl','ppe','kep','tf0','rv','disc','ppd','ppp','j_4','qh','qp','gm','ga','tf','mp','l1','pq','w4','w5','lq','sar_t','sar_d','sar_b','sar_m','w6','m4p'): T[_k]=ocenka.N[_k]['tr']
T['more']='Bu haftanın tüm oyunları';T['ppp']='İki noktada üstü kapalı ve açık kortlar.'
for _k,_c in ocenka.CODES.items(): T[_k]=ocenka.code1(T[_k],_c)
if not any(g['free'] and 'BEGINNER' in g['title'].upper() for g in __import__('live').games()[0]): T['tf']=T['tf0']
from ph import P as PH
from PIL import Image
RU=lambda k:T[k]
WA=live.WA+'?text='
G,GEN=live.games();days=sorted({g['date'] for g in G});col=[C['apr'],'#8FCDBF','#F3C98B','#F2A58A','#BBDDE0']
DAY.clear();DAY.update(live.day_names(days,'tr',full=True))
T['upd']=live.updated(GEN,'tr')
T['foot']=re.sub(r'\d\d\.\d\d\.20\d\d',live.FACTS_CHECKED,T['foot'])
T['meta']=live._gb.with_year(T['meta'])  # [[…]] цены — только с новой ценой (Hub 26.12 18:28)
if live.closed_note('tr'): T['hrs']+='. '+live.closed_note('tr')
PR=live.prices();LES=live.lesson_price()
if LES: T['lq']=ocenka.N['lqx']['tr'].replace('{x}',str(LES))
T['crt']=T['crt'].replace('2000',str(PR[0][2]))
def st(g):
    if g['free']==0: return f'<span class="st">{T["full"]}</span>'
    if not re.search(r'\d',g['label']): return f'<span class="f">{T["some"]}</span>'
    return f'<span class="f">{T["free"].replace("{n}",str(g["free"]))}</span>'
def im(k,sizes,cls='',cap='',lazy=True,fig=True):
    b,s=[Image.open(f'img/{k}{n}.webp').size for n in('','-s')]
    i=f'<img {"loading=lazy " if lazy else "fetchpriority=high " if k=="s1" else ""}decoding="async" src="{AP}img/{k}.webp" srcset="{AP}img/{k}-s.webp {s[0]}w,{AP}img/{k}.webp {b[0]}w" sizes="{sizes}" width="{b[0]}" height="{b[1]}" alt="{T["a_"+k]}" data-photo="{PH[k][1]}.jpg">'
    if PH[k][6] and not live.FACES:  # крупные лица — только после ответа Насти (Hub 26.12)
        i=f'<span class="noface" style="aspect-ratio:{b[0]}/{b[1]}" role="img" aria-label="V7 Padel Antalya"></span>'
    if not fig: return i
    return f'<figure class="print {cls}">{i}'+(f'<figcaption>{T[cap]}</figcaption>' if cap else '')+'</figure>'
BIG=dict(r_mex='gm',r_all='ga')  # Hub 09:40 п.3: крупно смысл, название мелко
OPEN=lambda g:g['free'] and ('ALL LEVELS' in g['title'].upper() or 'MEXICANO' in g['title'].upper()) and 'RANKED' not in g['title'].upper() and 'PAIR' not in g['title'].upper()
def rule(g):
    t=g['title'].upper()
    if 'MEXICANO' in t: return 'r_mex'
    if 'PAIR AMERICANO' in t: return 'r_pair'
    if 'RANKED' in t and '1100+' in t: return 'r_rk2'
    if 'RANKED' in t and 'TO 1100' in t: return 'r_rk1'
    if 'LADY' in t: return 'r_lady'
    if 'ALL LEVELS' in t: return 'r_all'
dm=lambda g:'.'.join(g['date'].split('-')[:0:-1]);ti=lambda g:g['title'].replace("'",'’')
def tkt(g,r=0):
    i=days.index(g['date']);x=g['free']==0
    return f'<li{" class=m" if id(g) in VIS else ""} style="--d:{i+1};--r:{r+1}"><a class="tkt{" x" if x else ""}{" o" if OPEN(g) else ""}" style="--c:{col[i%len(col)]}" href="{g["url"]}"><span class="b"><span class="dd"><b>{DAY[g["date"]]}</b> {dm(g)}</span><span class="w"><time>{g["from"]}–{g["to"]}</time>{f'<strong>{T[BIG[rule(g)]]}</strong><small class="rl tn">{ti(g)}</small>' if rule(g) in BIG else f'<strong>{ti(g)}</strong>'+(f'<small class="rl">{T[rule(g)]}</small>' if rule(g) else '')}</span></span><span class="s">{st(g)}<span class="j">{T["wait" if x else "join"]}</span></span></a></li>'
late=lambda g:g['from']>='16:00'
# 3: на телефоне видны три ближайшие игры с местами и одна заполненная, остальные под «Tüm program»
_byt=sorted(G,key=lambda g:(g['date'],g['from']))
# Hub 09:40 п.3: видны игры для любого уровня с местами, вечерние первыми; рейтинговые, парные и полные — под «Bu haftanın tüm oyunları»
VIS={id(g) for g in [g for g in _byt if OPEN(g)][:4]} or {id(g) for g in [g for g in _byt if g['free']][:2]}
HIDE=len(G)-len(VIS)
def band(L):
    # с местами раньше полных, внутри дня и на телефоне
    L=sorted(L,key=lambda g:(g['date'],g['from']));n={};o=''  # Hub 09:59 п.3: по датам
    for g in L: o+=tkt(g,n.get(g['date'],0));n[g['date']]=n.get(g['date'],0)+1
    return o
EVE,MOR=band([g for g in G if late(g)]),band([g for g in G if not late(g)])
# predvypusk 26.12: фото стояли во 2-м ряду и закрывали вторую вечернюю игру дня (вс 27.12 18:00) — фото ниже всех рядов игр
_ec={};[_ec.__setitem__(g['date'],_ec.get(g['date'],0)+1) for g in G if late(g)];PHR=max(_ec.values(),default=1)+1
wknd=lambda g:g['date'] in days[:2]
# 1: билет — ближайшая вечерняя ALL LEVELS с местами, иначе ближайшая с местами
G1=sorted(G,key=lambda g:(g['date'],g['from']))
n0=next((g for g in G1 if g['free'] and late(g) and 'ALL LEVELS' in g['title']),None);nk='nxt'
if n0 is None: n0=next((g for g in G1 if g['free']),None);nk='nxt_any'
nx='' if not n0 else f'<a class="nx" href="{n0["url"]}"><span><small>{T[nk]}</small><b>{DAY[n0["date"]]} {n0["from"]}</b><span class="t">{dm(n0)} · {ti(n0)}</span><small class="fe">{T["fee"]}</small></span><span class="j">{T["join"]}</span></a>'
near=''.join(f'<a href="{g["url"]}"><b>{DAY[g["date"]]} {g["from"]}</b><i>{re.sub("<[^>]+>","",st(g))}</i><span>{ti(g)}</span></a>' for g in sorted([g for g in G if 'ALL LEVELS' in g['title'] and g['free']],key=lambda g:(not late(g),g['date']))[:3])
SL=['padel-rules-how-to-play','padel-vs-tennis','what-is-padel','padel-racket-ball-guide','kids-padel-antalya','indoor-padel-antalya','padel-lara-antalya','padel-belek','padel-kemer','padel-side','konyaalti-padel-kortlari','padel-in-turkey']
stl=''.join(f'<li><a data-g="{s}"><span class="stp"><svg viewBox="0 6 140 158" style="background:{b}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{i}</svg></span><span>{T[f"g{n}"]}</span></a></li>' for n,((t,b,i),s) in enumerate(zip(stamps(),SL)))
XT=''.join(f'<a data-g="{s}">{T[f"x{n}"]}</a>' for n,s in enumerate(['best-padel-antalya','padel-court-prices-antalya','padel-lessons-antalya','padel-antalya-open-play','tournaments-antalya-this-week','padel-court-booking-antalya','padel-antalya-tourists','padel-sarisu-antalya']))
def ic(bg,inner): return f'<svg viewBox="0 0 220 190" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect width="220" height="190" fill="{bg}"/>{inner}</svg>'
ICL=ic(C['apr'],f'<circle cx="146" cy="72" r="38" fill="{C["coral"]}"/><path d="M0 104H220V190H0Z" fill="{C["sea"]}"/>'+waves(0,220,108,140,C['tl'],5,10,.8,.5)+f'<path d="M0 146Q110 124 220 140V190H0Z" fill="{C["sand"]}"/>'+palm(48,156,104,16,.6,C['teal'],C['td'],C['brick'],3)+court_ic(98,144,.72,'oop'))
ICP=ic(C['tl'],f'<circle cx="160" cy="44" r="22" fill="{C["cream"]}"/>'+ridge([(-20,110),(30,70),(66,96),(112,52),(150,92),(190,64),(240,104)],130,'#35908A','#1D7472',5)+f'<path d="M0 118Q110 96 220 118V190H0Z" fill="{C["sand"]}"/>'+court_ic(30,126,.6,'ro')+court_ic(96,140,.6,'ro')+court_ic(160,122,.6,'ro')+palm(200,176,66,-8,.4,C['teal'],C['td'],C['brick'],8))
CI=f'<svg viewBox="0 0 300 206" role="img" aria-label="{T['sca']}"><path d="M6 66L107 16L208 66" fill="none" stroke="{C["brick"]}" stroke-width="11" stroke-linejoin="round" stroke-linecap="round"/><path d="M32 60V48M57 60V36M82 60V24M107 60V14M132 60V24M157 60V36M182 60V48" stroke="{C["brick"]}" stroke-width="3"/><path d="M10 66H204" stroke="{C["brick"]}" stroke-width="5"/>'+ball(262,38,24,C["coral"],C["cream"],3)+''.join(f'<path d="M262 6V-2" transform="rotate({a} 262 38)" stroke="{C["coral"]}" stroke-width="5" stroke-linecap="round"/>' for a in(-135,-90,-45,45,90,135,180))+f'<g transform="translate(14 78)">{court_ic(0,2,1.98,"rrr",0)}</g>{court_ic(236,80,1.98,"o",0)}<g font-family="Jost,sans-serif" font-weight="800" font-size="30" text-anchor="middle" fill="{C["ink"]}"><text x="107" y="203">3</text><text x="262" y="203">1</text></g></svg>'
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
logo=f'<svg viewBox="0 0 60 60" width="42" height="42" aria-hidden="true"><clipPath id="lg"><path d="M4 8Q4 4 8 4H52Q56 4 56 8V52Q56 56 52 56H8Q4 56 4 52Z"/></clipPath><g clip-path="url(#lg)"><rect width="60" height="60" fill="{C["peach"]}"/>{ball(35,26,14,C["coral"],C["cream"],2.2)}<path d="M0 36L15 20L25 33L33 27L46 40H60V60H0Z" fill="{C["td"]}"/><path d="M0 46Q8 41 15 46T30 46T45 46T60 46V60H0Z" fill="{C["tl"]}"/></g><rect x="4" y="4" width="52" height="52" rx="4" fill="none" stroke="{C["cream"]}" stroke-width="4"/></svg>'
WI='<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15l-1.3 4.9 5-1.3A10 10 0 1 0 12 2Zm0 18.2c-1.5 0-3-.4-4.200-1.200l-.3-.2-3 .8.8-2.900-.2-.3A8.200 8.200 0 1 1 12 20.200Zm4.500-6.100c-.2-.1-1.500-.7-1.700-.8s-.4-.1-.6.100-.6.800-.8 1-.3.200-.5.100a6.700 6.700 0 0 1-3.300-2.900c-.3-.4.200-.4.700-1.300v-.5l-.8-1.800c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.300c-.200.300-.9.900-.9 2.200s.9 2.500 1.100 2.700a10 10 0 0 0 3.800 3.400c1.400.6 2 .7 2.700.6.4-.1 1.300-.5 1.500-1.100s.2-1 .1-1.100-.200-.2-.5-.3Z"/></svg>'
PM=f'<svg class="pm" viewBox="0 0 200 110" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="2.6"><circle cx="54" cy="55" r="46"/><circle cx="54" cy="55" r="31"/><path d="M104 32Q122 22 140 32T176 32T210 32M106 48Q124 38 142 48T178 48T210 48M106 64Q124 54 142 64T178 64T210 64M102 80Q120 70 138 80T174 80T210 80"/></g><path id="pmc" d="M54 55m-35.500 0a35.500 35.500 0 1 1 71 0a35.500 35.500 0 1 1 -71 0" fill="none"/><text font-family="Jost,sans-serif" font-weight="800" font-size="13" letter-spacing="2.200" fill="currentColor"><textPath href="#pmc">PADEL ANTALYA · ANTALYA ·</textPath></text><text x="54" y="59.5" text-anchor="middle" font-family="Jost,sans-serif" font-weight="800" font-size="13" fill="currentColor">25.12.26</text></svg>'
(_,sb,si)=list(stamps())[3]
(_,_sb,_si)=list(stamps())[3]
# Hub 26.12 17:32: в «Eli boş gel» рисунок ракетки, как на остальных языках; фото мячей — в «Dersler»
MS=hero.minute()+[f'<svg viewBox="0 6 140 158" style="background:{_sb}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{_si}</svg>']
MIN=''.join(f'<li><div class="stp">{s}</div><div class="mx"><span class="sec">{t}</span><h3>{T[f"m{n}"]}</h3><p>{T[f"m{n}p"]}</p></div></li>' for n,(s,t) in enumerate(zip(MS,('0:15','0:30','0:45','1:00')),1))
def _g(m):
    u,own=live.guide_href(m[2],'tr')
    a=m[1]
    if not own: a=a.replace(' class="',' class="en ') if ' class="' in a else a+' class="en"'
    return f'<a{a} href="{u}"'+('' if own else ' hreflang="en"')
R=dict(
 F_s1=im('s1','(max-width:600px) 190px,(max-width:1100px) 36vw,430px','s1','c_s1',False),
 F_s2=im('s2','(max-width:600px) 150px,(max-width:1100px) 23vw,300px','s2','c_s2',False),
 F_s3=im('s3','(max-width:600px) 150px,(max-width:1100px) 23vw,300px','s3','c_s3',False),
 F_t1=im('t1','(max-width:600px) 260px,(max-width:1100px) 40vw,520px','t1','c_t1'),
 F_t2=im('t2','(max-width:600px) 210px,(max-width:1100px) 20vw,270px','t2','c_t2'),
 F_t3=im('t3','(max-width:600px) 180px,(max-width:1100px) 20vw,270px','t3','c_t3'),
 F_one=im('one','(max-width:600px) 340px,(max-width:1100px) 48vw,640px','','c_one'),
 F_club=im('club','(max-width:600px) 360px,520px',fig=False),
 F_roof=im('roof','(max-width:820px) 52vw,640px','','ra'),
 F_sky=im('sky','(max-width:820px) 45vw,420px','','rb'),
 F_four=im('four','(max-width:600px) 230px,420px','fo','c_four'),
 F_l1=im('ball','(max-width:600px) 190px,360px','','c_l1'),
 F_l2=im('l2','(max-width:600px) 180px,330px','','c_l2'),
 F_f1=im('f1','(max-width:600px) 240px,480px','','c_f1'),
 F_f2=im('f2','(max-width:600px) 170px,330px','','c_f2'),
 XT=XT,SPI=f'<svg viewBox="0 6 140 158" style="background:{sb}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{si}</svg>',DEFS=DEFS.replace('href="img/','href="'+AP+'img/'),LOGO=logo,WI=WI,PM=PM,
 HERO=hero.eve()+hero.eve(True),MAPW=wide(T['h1s'],T['h1b']),MAPT=tall(T['h1s'],T['h1b']),TUR='<svg class="tur" viewBox="0 0 330 200" aria-hidden="true">'+hero.turunc(6,14,1,0)+'</svg>',
 EVE=EVE,PHR=str(PHR),MOR=MOR,MORE=f'{T["more"]} (+{HIDE})' if HIDE else '',NX=nx,NEAR=near,MIN=MIN,GRV=ocenka.GRV,MPL=T['mp'].replace('{mp}',f'<a href="{ocenka.MP}">Matchpoint</a>'),STAMPS=stl,ICL=ICL,ICP=ICP,CI=CI,COURT=ctop(),FIN=hero.fin(),
 LANGS=''.join(f'<a href="#top" lang="tr" aria-current="true">TR</a>' if l=='tr' else f'<a href="{live.rel("tr",l)}" lang="{l}" hreflang="{l}" aria-label="{LNT[l]}">{l.upper()}</a>' for l in LG),
 HEADX=live.head_extra('tr',T['title'],T['meta'],T['h1']),MAPS=live.MAPS,CONTACT=live.contact_line(),WAU=WA,
 ALT=''.join(f'<link rel="alternate" hreflang="{l}" href="{live.page_url(l)}">' for l in live.LG)+f'<link rel="alternate" hreflang="x-default" href="{live.page_url("en")}"><link rel="canonical" href="{live.page_url("tr")}">',
 AP=AP,PR2=live.two_line('tr'),PR2JS=live.two_js('i'),PJ=json.dumps([[pp,c,T[f'm{m}']]+([e,ec] if e else [])+([a,ac] if a else []) for m,pp,c,e,ec,a,ac in live.pj_rows()],ensure_ascii=False).replace('[[','[ ['),Q0=str(PR[0][1]),C0=str(PR[0][2]),TLB=(f'<p class="tlab" style="font-size:15px;font-weight:700;margin:0 0 6px">{live.main_label('tr')}:</p>' if live.main_label('tr') else ''),HP=live.hero_pair('tr',after_stamp=False),MLB=(f'<p class="mlab" style="font-size:clamp(18px,1.6vw,22px);font-weight:700;margin:10px 0 0">{live.main_label('tr')}</p>' if live.main_label('tr') else ''),
 TABS=''.join(f'<button aria-pressed="{"true" if i==0 else "false"}"><span>{T[k]}</span><b>{p}&nbsp;₺</b><small>{T["cw"]} {p*4}&nbsp;₺</small></button>' for i,(k,p) in enumerate((f'm{m}',pp) for m,pp,_ in PR)))
for i in range(7): R[f'W{i}']=WA+quote(T[f'w{i}'])
R['W4']=WA+quote(T['w4'].replace('{t}',T['m60']))
h=open('src.html',encoding='utf8').read()
import kluby   # полный список клубов Антальи (владелец 02.01): en, ru, tr
R['KLUBY']='<!--KLUBY-->'   # «открытки районов» ставим после сборки: марки тем берём с готовой страницы (макет Hub 12:13)
R['KLJ']=''   # первый экран как на живом сайте, без пятой кнопки (макет Hub 12:13)
for k,v in R.items(): h=h.replace('{{'+k+'}}',v)
h=h.replace('<!--KLUBY-->',kluby.otkrytki('tr',h)).replace('<h3>V7 Padel Antalya</h3>','<h3>V7 Padel Antalya*</h3>',1)
if R['KLUBY']: h=h.replace('</style>',kluby.CSS2+'</style>',1)
if R['KLUBY']: h=re.sub(r'<article class="oc" id="c[23]">.*?</article>\n?','',h,flags=re.S)
if R['KLUBY']: h=h.replace('href="#c2"','href="#'+kluby.kid('Padel Park Lara')+'"').replace('href="#c3"','href="#'+kluby.kid('Padel Park Efeler Arena')+'"')   # метки карты — на строку клуба (Dev 12:07)   # Padel Park Lara и Efeler — только в полном списке (Hub 11:55)
h=re.sub(r'\{\{(\w+)\}\}',lambda m:T[m[1]].replace(' ₺','&nbsp;₺'),h)
h=re.sub(r'<a((?: class="[^"]*")?(?: style="[^"]*")?) data-g="([\w-]+)"',_g,h)
h=re.sub(r'/\*[^*]*\*/\n?','',h)
assert 'data-g=' not in h and '{{' not in h
assert not re.search('[А-Яа-яЁё]',h),re.findall('.{20}[А-Яа-яЁё]+',h)[:5]
open(OUT,'w',encoding='utf8').write(h);print(len(h.encode())//1024,'КБ')
