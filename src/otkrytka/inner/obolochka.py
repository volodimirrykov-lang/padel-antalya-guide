"""Общая оболочка внутренних страниц гида в виде «Открытка»: голова, шапка, обложка, оборот, марки, подвал.
Рисунки, слова и цвета — новой главной (../tourist), шрифты и текстуры — её же docs/otk/t (кладёт build_home.py).

Порядок сборки страницы:
    import obolochka as ob
    html = ob.stranica(lang, title=…, desc=…, adresa=ob.adresa_temy(slug, ['en','ru']), aktiv='p',
                       hero=ob.oblozhka(lang, 'Цены', 'на падел в Анталье', bilet=html_bileta),
                       telo=… + ob.oborot(lang, 'Заголовок', '<p>…</p>') + ob.marki(lang, ['x1','g0','tl']),
                       wa_text='текст для WhatsApp [HUB-KORT]', schema=dict_или_строка, css='свой css')
Все тексты приходят параметрами или из словаря новой главной (T); HTML в параметрах с «html» в описании
вставляется как есть, остальное экранируется.
"""
import datetime as dt, json, re, sys
from html import escape as esc
from pathlib import Path
from urllib.parse import quote
HERE = Path(__file__).resolve().parent
SRC = HERE.parents[1]
_T = SRC / 'otkrytka/tourist'
# src — первым: build.py есть и в src, и в tourist, нужен первый
sys.path[:0] = [p for p in map(str, (SRC, SRC/'otkrytka', _T)) if p not in sys.path]
import live, pravki, ocenka
import tournaments_page as tp
from art import C, DEFS, ball, birds, boat, cloud, glint, palm, parasol, rays, ridge, stamps, stip, topparasol, waves
from map import court_ic, G1, G2, G3
from tr import T
from disclosure import DISCLOSURE, _shown_lang
import check_phones as cp
if not getattr(pravki, '_ob_done', False):
    pravki.apply(T); ocenka.apply(T, live.lesson_price()); pravki._ob_done = True
_SRC = (_T/'src.html').read_text(encoding='utf-8')
WI = re.search(r"^WI='(.*)'$", (_T/'build.py').read_text(encoding='utf-8'), re.M)[1]   # значок WhatsApp
BASE = 'https://padelantalya.org/'
I, K, Y = C['ink'], C['cream'], '#E5FF2B'
MENU = dict(en='Menu', tr='Menü', ru='Меню', uk='Меню', de='Menü', es='Menú', fr='Menu', pl='Menu')
YAZ = dict(en='Language', tr='Dil', ru='Язык', uk='Мова', de='Sprache', es='Idioma', fr='Langue', pl='Język')

# свои строки внутренних страниц поверх словаря главной: подпись без фото людей; на турецкой странице одно обращение на «вы»
SVOI = {('c_frd','pl'): 'przyjechaliśmy grać', ('c_frd','en'): 'Here to play padel', ('rh','de'): 'Mit und ohne Dach',
        ('gm','tr'): 'Her seviyeye açık, partnerler değişir, tek gelebilirsiniz', ('r_pair','tr'): 'sabit çiftler; partneriniz yoksa önce bize yazın',
        ('tf0','tr'): 'Hiç oynamadınız mı? Deneme dersiyle başlayın.'}
def W(k, lang):
    """Строка новой главной по ключу, без разметки."""
    return SVOI.get((k, lang)) or re.sub(r'<[^>]+>', '', T[k][lang])
def dom(lang): return BASE + live.PREFIX[lang]
def ap(lang): return '../otk/t/' if lang == 'en' else '../../otk/t/'
def adresa_temy(slug, langs): return {l: f'{dom(l)}{slug}/' for l in langs}
def wa(text): return f'{live.WA}?text=' + quote(text)
def css(name='obolochka.css'): return (HERE/name).read_text(encoding='utf-8')

# ---------- голова документа
def og(title, desc, url, tip='article'):
    e = esc; b = BASE + 'og-banner.png'
    return (f'<meta property="og:title" content="{e(title)}"><meta property="og:type" content="{tip}"><meta property="og:url" content="{url}">'
            f'<meta property="og:image" content="{b}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            f'<meta property="og:description" content="{e(desc)}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{b}">')
def golova(lang, title, desc, adresa, schema=None, css_extra='', head=''):
    """adresa: {язык: полный адрес этой страницы}. schema: dict/list или готовая строка JSON."""
    url = adresa[lang]; a = ap(lang)
    alt = ''.join(f'<link rel="alternate" hreflang="{l}" href="{u}">' for l, u in adresa.items())
    if 'en' in adresa: alt += f'<link rel="alternate" hreflang="x-default" href="{adresa["en"]}">'
    fonts = re.search(r'<style>(@font-face.*?)</style>', _SRC, re.S)[1].replace('{{AP}}', a)
    pre = ['jost-latin.woff2'] + (['jost-cyrillic.woff2'] if lang in ('ru','uk') else ['jost-latin-ext.woff2'] if lang in ('tr','pl') else [])
    sch = '' if schema is None else '<script type="application/ld+json">' + (schema if isinstance(schema, str) else json.dumps(schema, ensure_ascii=False)).replace('</', '<\\/') + '</script>'
    return (f'<!DOCTYPE html>\n<html lang="{lang}"><head><meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            + ''.join(f'<link rel="preload" href="{a}{f}" as="font" type="font/woff2" crossorigin>' for f in pre)
            + f'\n<title>{esc(title)}</title>\n<meta name="description" content="{esc(desc)}"><meta name="theme-color" content="#A8431F">\n'
            f'<link rel="canonical" href="{url}">{alt}\n{og(title, desc, url)}\n{sch}{head}\n<style>{fonts}\n{css()}\n{css_extra}</style></head><body>\n'.replace('url(img/', f'url({a}img/')
            + DEFS.replace('img/', a + 'img/') + '\n')

# ---------- шапка
LOGO = f'<svg viewBox="0 0 60 60" width="42" height="42" aria-hidden="true"><clipPath id="lg"><rect x="4" y="4" width="52" height="52" rx="4"/></clipPath><g clip-path="url(#lg)"><rect width="60" height="60" fill="{C["peach"]}"/>{ball(35,26,14,C["coral"],K,2.2)}<path d="M0 36L15 20L25 33L33 27L46 40H60V60H0Z" fill="{C["td"]}"/><path d="M0 46Q8 41 15 46T30 46T45 46T60 46V60H0Z" fill="{C["tl"]}"/></g><rect x="4" y="4" width="52" height="52" rx="4" fill="none" stroke="{K}" stroke-width="4"/></svg>'
RAZDELY = (('t','tour'),('c','clubs'),('p','price'),('u','lh'),('g','gds'))
# короткая подпись шапки на телефоне (de, pl, tr — длинная не влезает); пометка «реклама» видна и здесь (Codex/Dev 02.01)
KOR = {'de': 'V7 Padel · Werbung', 'pl': 'V7 Padel · reklama', 'tr': 'V7 Padel · Reklam'}
def shapka(lang, adresa, aktiv=''):
    """aktiv: 't' турниры, 'c' клубы, 'p' цены, 'u' уроки, 'g' гиды или ''."""
    nav = ''.join(f'<a href="{dom(lang)}#{a}"' + (' aria-current="true"' if a == aktiv else '') + f'>{esc(W(k, lang))}</a>' for a, k in RAZDELY)
    ls = ''.join(f'<a href="{u}" lang="{l}" hreflang="{l}"' + (' aria-current="true"' if l == lang else '') + f' aria-label="{pravki.LN[l]}">{l.upper()}</a>' for l, u in adresa.items())
    m = MENU[lang]; kor = f'<small class="kr">{KOR[lang]}</small>' if lang in KOR else ''   # на телефоне длинная подпись не влезает в строку
    return (f'<div class="in top"><a class="logo" href="{dom(lang)}">{LOGO}<span>Padel Antalya<small>{esc(W("sub", lang))}</small>{kor}</span></a>'
            f'<nav class="nav" aria-label="{m}">{nav}</nav><div class="lang" role="group" aria-label="{YAZ[lang]}">{ls}</div>'
            f'<details class="lm" name="top"><summary aria-label="{YAZ[lang]}: {lang.upper()}">{lang.upper()}<span aria-hidden="true">▾</span></summary><div role="group" aria-label="{YAZ[lang]}">{ls}</div></details>'
            f'<details class="mn" name="top"><summary><svg viewBox="0 0 20 16" aria-hidden="true"><path d="M1 2H19M1 8H19M1 14H19"/></svg>{m}</summary><nav aria-label="{m}">{nav}</nav></details></div>')

# ---------- сцена обложки: задний план, заголовок, передний план
def scena_zad(god='2027'):
    o = f'<rect width="1440" height="540" fill="{C["peach"]}"/>' + rays(985,205,1300,K,26,.6)
    o += cloud(420,46,.5,K,.95) + cloud(760,60,.42,K,.85) + birds(560,44,.6,C['td'])
    o += ball(985,205,158,C['coral'],K,11,'sun') + stip('<circle cx="985" cy="205" r="158" fill="FILL"/>','brick','dn',.6)
    if god: o += f'<g class="god" transform="translate(1352 74) rotate(7) scale(.92)"><path d="M-66 -46H66V46H-66Z" fill="#0b3a42" opacity=".22" transform="translate(5 7)"/><path d="M-66 -46H66V46H-66Z" fill="#FFFDF6" stroke="#FFFDF6" stroke-width="7" stroke-dasharray="0.1 11" stroke-linecap="round"/><path d="M-57 -37H57V37H-57Z" fill="{C["td"]}"/><text x="0" y="15.5" text-anchor="middle" font-family="Jost,sans-serif" font-weight="800" font-size="43" fill="{C["apr"]}">{god}</text></g>'
    return o
def scena_pered(korty=True):
    o = ridge([(560,330),(640,292),(730,312),(820,270),(900,304),(985,268),(1070,306),(1150,262),(1240,300),(1330,258),(1470,290)],380,G1,G2,31)
    o += ridge([(-40,300),(40,262),(110,292),(196,226),(262,276),(330,250),(410,300),(500,276),(590,322),(700,352)],390,G1,G2,4,snow=K,snowy=262)
    o += ridge([(-60,356),(30,322),(110,352),(200,310),(300,356),(390,334),(500,372)],420,G3,'#1D7472',22)
    o += f'<path d="M0 366H1440V540H0Z" fill="{C["sea"]}"/>' + waves(0,1440,374,540,C['tl'],31,40,.75) + waves(0,1440,374,540,C['td'],32,22,.4) + glint(985,372,500,130,C['apr'],5,9)
    sh = 'M1440 372Q1290 380 1180 412T980 540H1440Z'
    o += f'<path d="{sh}" transform="translate(-26 4)" fill="{C["tl"]}" opacity=".5"/><path d="{sh}" transform="translate(-12 2)" fill="{K}"/><path d="{sh}" fill="{C["sand"]}"/>' + stip(f'<path d="{sh}" fill="FILL"/>','brick','dn',.3)
    if korty: o += court_ic(1212,420,1.5,'oo')
    o += parasol(1168,500,.72,C['coral'],K) + parasol(1086,528,.6,C['teal'],K)
    o += palm(1398,520,190,-34,.95,C['teal'],C['td'],C['brick'],3) + palm(1340,470,110,14,.6,C['teal'],C['td'],C['brick'],6)
    o += boat(966,416,.5) + boat(876,390,.28,sail2=C['apr'])
    return o
def _sv(o): return f'<svg viewBox="0 0 1440 540" preserveAspectRatio="xMidYMax slice" aria-hidden="true">{o}</svg>'
def reklama(lang):
    """Полная строка о рекламе (для турецкого пока показывается английская, как на живом гиде)."""
    return ''   # 02.01 Legal/Hub: строки на первом экране нет — «гид клуба V7 Padel · реклама» в шапке, полная — в подвале
    d = _shown_lang(lang)
    return f'<p class="dis v7-disclosure" role="note"{"" if d == lang else f" lang={d}"}>{esc(DISCLOSURE[d], quote=False)}</p>'
def oblozhka(lang, slovo, stroka='', bilet='', scena=None, szadi='', h1=''):
    """slovo: крупное слово (1 слово, до ~12 знаков хорошо; длиннее само мельчает); stroka: рукописная полоска;
    вместе они один h1; h1: полный заголовок на полоске, тогда слово только рисунок. bilet: html главного ответа поверх открытки. scena: (задний svg, передний svg) 1440×540 без тега svg;
    szadi: html под строкой о рекламе. Шапку добавляет stranica()."""
    zad, per = scena or (scena_zad(), scena_pered())
    n = max(len(slovo), 5); s = f' <span>{esc(stroka)}</span>' if stroka else ''
    zg = f'<div class="h1w" style="--n:{n}" aria-hidden="true"><b>{esc(slovo)}</b></div><h1><span>{esc(h1)}</span></h1>' if h1 else f'<h1 style="--n:{n}"><b>{esc(slovo)}</b>{s}</h1>'
    return (f'<div class="pcd"><div class="fold"><div class="scn">{_sv(zad)}<div class="cre c0"></div>{zg}{_sv(per)}<div class="cre"></div></div></div></div>\n'
            f'<div class="in ans{"" if bilet else " bez"}">{bilet}{reklama(lang)}{szadi}</div>')

# ---------- оборот открытки с адресом клуба
def _pm(now): return f'<svg class="pm" viewBox="0 0 200 110" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="2.6"><circle cx="54" cy="55" r="46"/><circle cx="54" cy="55" r="31"/><path d="M104 32Q122 22 140 32T176 32T210 32M106 48Q124 38 142 48T178 48T210 48M106 64Q124 54 142 64T178 64T210 64M102 80Q120 70 138 80T174 80T210 80"/></g><path id="pmc" d="M54 55m-35.5 0a35.5 35.5 0 1 1 71 0a35.5 35.5 0 1 1 -71 0" fill="none"/><text font-family="Jost,sans-serif" font-weight="800" font-size="13" letter-spacing="2.2" fill="currentColor"><textPath href="#pmc">PADEL ANTALYA · ANTALYA ·</textPath></text><text x="54" y="59.5" text-anchor="middle" font-family="Jost,sans-serif" font-weight="800" font-size="13" fill="currentColor">{now:%d.%m.%y}</text></svg>'
def marka(bg, inner): return f'<span class="stp"><svg viewBox="0 6 140 158" style="background:{bg}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{inner}</svg></span>'
def adres(lang, zakryto=True):
    cn = live.closed_note(lang) if zakryto else ''  # на темах не показываем: их пишет только полная сборка (Hub 26.12 18:15)
    return f'<ul class="adr"><li>V7 Padel Antalya</li><li>{esc(live.CLUB["address"])}</li>' + (f'<li><b>{esc(cn)}</b></li>' if cn else '') + f'<li><a class="lk" href="{live.MAPS}">{esc(W("map_l", lang))}</a></li></ul>'
def oborot(lang, zag, html, fon='sky', prev='paper', ident='', zakryto=True):
    """Карточка: слева заголовок и html, справа марка, штемпель и адрес клуба.
    fon: 'sky' голубой или 'beach' рисованный пляж сверху; prev: цвет предыдущего блока (paper/sky/tl/brick/sand)."""
    st = stamps()[10]
    return (f'<section class="back perf {fon}" style="--prev:var(--{prev})"{f" id={ident}" if ident else ""}>{plyazh() if fon == "beach" else ""}<div class="in"><div class="card"><div class="l"><h2>{esc(zag)}</h2>{html}</div>'
            f'<div class="r"><div class="pst">{_pm(dt.datetime.now(tp.ANTALYA))}<div class="sw">{marka(st[1], st[2])}</div></div>{adres(lang, zakryto)}</div></div></div></section>')
def raketka(x, y, ro, c, s=1): return f'<g transform="translate({x} {y}) rotate({ro}) scale({s})"><path d="M-3 18H3V42H-3Z" fill="{I}"/><path d="M0 -26C20 -26 23 -7 17 7C13 17 7 21 0 22C-7 21 -13 17 -17 7C-23 -7 -20 -26 0 -26Z" fill="{c}" stroke="{I}" stroke-width="3.5"/><g fill="{I}">' + ''.join(f'<circle cx="{a}" cy="{b}" r="2"/>' for a in (-8,0,8) for b in (-14,-6,2)) + '</g></g>'
def plyazh():
    """Берег сверху: полотенца, зонты, ракетки (фон широких блоков)."""
    w, h = 1440, 560
    o = f'<rect width="{w}" height="{h}" fill="{C["sand"]}"/>' + stip(f'<rect width="{w}" height="{h}" fill="FILL"/>','brick','up',.3)
    o += f'<path d="M1440 0V560H1130Q1210 470 1180 380T1236 200T1190 0Z" fill="{K}"/><path d="M1440 0V560H1156Q1236 470 1206 380T1262 200T1216 0Z" fill="{C["tl"]}"/><path d="M1440 0V560H1204Q1284 470 1254 380T1310 200T1264 0Z" fill="{C["sea"]}"/>'
    def towel(x,y,ro,c,c2): return f'<g transform="translate({x} {y}) rotate({ro})"><rect x="-50" y="-100" width="100" height="200" rx="5" fill="{c}"/>' + ''.join(f'<rect x="-50" y="{-100+200*k:.0f}" width="100" height="14" fill="{c2}"/>' for k in (.1,.24,.7,.84)) + '</g>'
    o += towel(900,176,14,K,C['coral']) + towel(1080,404,-12,C['teal'],K) + raketka(902,172,36,C['coral'],1.7) + raketka(1080,402,-30,K,1.7)
    o += topparasol(1066,140,104,C['coral'],K) + topparasol(884,440,88,C['teal'],K)
    o += ball(986,322,17,Y,K,3) + f'<path d="M1000 308Q1034 280 1030 258" stroke="{C["cop"]}" stroke-width="4" stroke-dasharray="1 12" stroke-linecap="round" fill="none"/>'
    return f'<svg class="shore" viewBox="0 0 {w} {h}" preserveAspectRatio="xMaxYMid slice" aria-hidden="true">{o}</svg>'

# ---------- марки со ссылками на гиды
_S = stamps()
_tourn = f'<circle cx="70" cy="70" r="50" fill="{C["apr"]}"/><path d="M14 150V112H52V150ZM52 150V84H90V150ZM90 150V100H126V150Z" fill="{K}" stroke="{I}" stroke-width="4" stroke-linejoin="round"/>' + ball(71,52,20,Y,K,3)
_solo = f'<path d="M0 116H140V170H0Z" fill="{C["court"]}"/><path d="M0 116H140" stroke="{K}" stroke-width="4"/>' + raketka(42,64,-16,C['coral'],1.1) + raketka(98,64,16,K,1.1).replace(f'stroke="{I}" stroke-width="3.5"', f'stroke="{I}" stroke-width="3.5" stroke-dasharray="6 5"') + ball(70,132,10,Y,K,1.6)
_ceny = f'<circle cx="70" cy="78" r="50" fill="{Y}" stroke="{I}" stroke-width="4"/><path d="M58 48V108Q92 108 96 78M44 74L82 58M44 90L82 74" fill="none" stroke="{I}" stroke-width="9" stroke-linecap="round"/>'
_vybor = f'<path d="M0 118H140V170H0Z" fill="{C["td"]}"/><path d="M70 136C36 96 32 80 32 66A38 38 0 0 1 108 66C108 80 104 96 70 136Z" fill="{C["coral"]}" stroke="{I}" stroke-width="4"/>' + ball(70,66,20,Y,I,3)
# ключ: (адрес страницы, ключ подписи в T, фон, рисунок). Остальные рисунки: ob.stamps() (18 марок новой главной).
MARKI = dict(tl=('padel-tournaments-antalya','tl',C['coral'],_tourn), solo=('padel-antalya-open-play','x3',C['tl'],_solo),
             pravila=('padel-rules-how-to-play','g0',_S[0][1],_S[0][2]), ceny=('padel-court-prices-antalya','x1',C['td'],_ceny),
             vybor=('best-padel-antalya','x0',C['peach'],_vybor))
def marki(lang, spisok, zag=None, ssylki=(), prev='sky'):
    """spisok: ключи MARKI или кортежи (slug, подпись, фон, рисунок). ssylki: [(адрес, подпись)] строкой под заголовком."""
    li = ''
    for m in spisok:
        slug, k, bg, ris = MARKI[m] if isinstance(m, str) else m
        li += f'<li><a href="{live.guide_href(slug, lang)[0]}">{marka(bg, ris)}{esc(W(k, lang) if k in T else k)}</a></li>'
    xt = ''.join(f'<a class="lk" href="{u}">{esc(s)}</a>' for u, s in ssylki)
    return (f'<section class="gd perf" style="--prev:var(--{prev})"><div class="in gg"><div><h2>{esc(zag or W("gh", lang))}</h2>' + (f'<p class="xt">{xt}</p>' if xt else '')
            + f'</div><ul class="stl" style="--k:{min(len(spisok), 4)}">{li}</ul></div></section>')

# ---------- подвал и нижняя полоса
def podval(lang, data=True, zakryto=True):
    """data=False: без последней фразы с датой (на страницах тем дата уже стоит строкой выше)."""
    foot = re.sub(r'\d\d\.\d\d\.20\d\d', live.FACTS_CHECKED, W('foot', lang))  # дата сверки, не сборки (Hub 26.12 17:32)
    if not data: foot = foot.rsplit('. ', 1)[0] + '.'
    ct = ''.join(f'<span>{x}</span>' for x in live.contact_line().split(' · '))
    cn = live.closed_note(lang) if zakryto else ''  # «1 января закрыто» с 28.12 по 01.01 (#41); на темах — нет
    if cn: ct += f'<span><b>{esc(cn)}</b></span>'
    return f'<footer><div class="in"><div><p>{esc(foot, quote=False)}</p><p class="ct">{ct}</p></div><img src="{ap(lang)}v7-wordmark-light.svg" width="104" height="40" alt="V7 Padel"></div></footer>'
def polosa(lang, wa_text, turniry=None, ceny=None):
    """Нижняя полоса на телефоне, как на новой главной: WhatsApp, турниры, цена."""
    d = dom(lang)
    return (f'<nav class="bar" aria-label="WhatsApp"><a class="btn w" href="{wa(wa_text)}" rel="nofollow">{WI}<span>WhatsApp</span></a>'
            f'<a class="btn" href="{turniry or d + "#t"}">{esc(W("tour", lang))}</a><a class="btn g" href="{ceny or d + "#p"}">{esc(W("price", lang))}</a></nav>')

def metka(html):
    """Строка с публичным номером клуба получает метку для ворот ПД, как карточка клуба в build.club_card().
    Есть в строке хоть один чужой номер — метки нет, и ворота его поймают."""
    club = cp.digits(live.CLUB["phone"])
    def one(s):
        if cp.foreign(s, club) or not cp.foreign(s, set()): return s
        assert s.rstrip().endswith('>'), s[-80:]
        return s + '<!-- pd-gate: allow публичный номер компании V7 -->'
    return '\n'.join(map(one, html.split('\n')))

def stranica(lang, title, desc, adresa, hero, telo, wa_text, aktiv='', schema=None, css='', js='', head='', turniry=None, ceny=None, data=True, zakryto=True):
    """Вся страница. js: код без тега script. Возвращает html."""
    return metka(golova(lang, title, desc, adresa, schema, css, head)
            + f'<header class="hero">\n{shapka(lang, adresa, aktiv)}\n{hero}\n</header>\n<main>\n{telo}\n</main>\n{podval(lang, data, zakryto)}\n{polosa(lang, wa_text, turniry, ceny)}\n'
            + (f'<script id="js">{js}</script>' if js else '') + '</body></html>\n')
