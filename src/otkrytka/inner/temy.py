"""Страницы тем гида (92) в виде «Открытка из Антальи». Тексты, факты и ссылки берутся из src/build.py, как в render_topic().
render_inner(topic, lang) → полный html; вызывает и пишет в docs build.render_topic()."""
import json, re, sys
from html import escape
from pathlib import Path
from urllib.parse import unquote
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import obolochka as ob
import temy_art as ta
b = ob.live._gb                       # src/build.py: единственный источник текстов
esc = b.esc; W = ob.W
MAIN = next(c for c in b.CLUBS if c.get('primary'))
PRICE = 'padel-court-prices-antalya'
NBFR = "\u00a0"   # fr: пробел перед двоеточием, как в остальном тексте (Dev 31.12)
LGS = ['en'] + b.TOPIC_LANGS
_w = lambda s: dict(zip(('en', 'tr', 'ru', 'uk', 'de', 'pl', 'es', 'fr'), s.split('|')))
# slug: слово на открытке (en|tr|ru|uk|de|pl|es|fr), сцена, оттенок неба, раздел шапки, вставки {номер вопроса: (рисунок по его теме, ключ готовой подписи новой главной)}
TEMY = {
 'best-padel-antalya': (_w('CLUBS|KULÜPLER|КЛУБЫ|КЛУБИ|CLUBS|KLUBY|CLUBES|CLUBS'), 'beach', 'day', 'c', {1: ('roof','rh'), 7: ('karta','x0')}),
 'padel-antalya-tourists': (_w('VISITORS|MİSAFİRLER|ГОСТЯМ|ГОСТЯМ|GÄSTE|GOŚCIE|VISITANTES|VISITEURS'), 'beach', 'blue', 'g', {1: ('roof','rh'), 4: ('korzina','c_co')}),
 PRICE: (_w('PRICES|FİYATLAR|ЦЕНЫ|ЦІНИ|PREISE|CENY|PRECIOS|TARIFS'), 'sails', 'gold', 'p', {1: ('quad','four'), 4: ('duo','opp')}),
 'padel-lessons-antalya': (_w('LESSONS|DERSLER|УРОКИ|УРОКИ|TRAINING|LEKCJE|CLASES|COURS'), 'lesson', 'mint', 'u', {1: ('korzina','c_co'), 4: ('kids','g4')}),
 'padel-antalya-open-play': (_w('SOLO|PARTNERSİZ|БЕЗ ПАРЫ|БЕЗ ПАРИ|SOLO|SOLO|SIN PAREJA|EN SOLO'), 'solo', 'gold', 'g', {1: ('m0','m1'), 4: ('quad','c_four')}),
 'padel-tournaments-antalya': (_w('TOURNAMENTS|TURNUVALAR|ТУРНИРЫ|ТУРНІРИ|TURNIERE|TURNIEJE|TORNEOS|TOURNOIS'), 'cup', 'day', 't', {1: ('m0','m1'), 4: ('cup','c_win'), 7: ('karta','x0')}),
 'padel-in-turkey': (_w('TÜRKİYE|TÜRKİYE|ТУРЦИЯ|ТУРЕЧЧИНА|TÜRKEI|TURCJA|TURQUÍA|TURQUIE'), 's11', 'mint', 'g', {1: ('s10','kon'), 4: ('beach','y2')}),
 'padel-rules-how-to-play': (_w('RULES|KURALLAR|ПРАВИЛА|ПРАВИЛА|REGELN|ZASADY|REGLAS|RÈGLES'), 'rules', 'day', 'g', {1: ('m0','m1'), 2: ('m2','m3'), 3: ('m1','m2')}),
 'padel-vs-tennis': (_w('VS TENNIS|FARKLAR|РАЗНИЦА|РІЗНИЦЯ|VS TENNIS|VS TENIS|VS TENIS|VS TENNIS'), 'tennis', 'mint', 'g', {1: ('m1','m2'), 4: ('quad','c_four')}),
 'padel-court-booking-antalya': (_w('BOOKING|REZERVASYON|БРОНЬ|БРОНЮВАННЯ|BUCHEN|REZERWACJA|RESERVA|RÉSERVER'), 'roof', 'gold', 'g', {1: ('kalendar','j_p'), 4: ('roof','rh'), 5: ('chasy','hrs')}),
 'indoor-padel-antalya': (_w('COVERED|ÇATI ALTI|ПОД КРЫШЕЙ|ПІД ДАХОМ|ÜBERDACHT|POD DACHEM|CUBIERTO|COUVERT'), 'roof', 'blue', 'g', {1: ('s5','g5'), 4: ('beach','rh')}),
 'kids-padel-antalya': (_w('KIDS|ÇOCUKLAR|ДЕТЯМ|ДІТЯМ|KINDER|DZIECI|NIÑOS|ENFANTS'), 'kids', 'blue', 'g', {1: ('s4','g4'), 4: ('korzina','c_co')}),
 'what-is-padel': (_w('PADEL?|PADEL?|ПАДЕЛ?|ПАДЕЛ?|PADEL?|PADEL?|¿PÁDEL?|PADEL ?'), 'what', 'day', 'g', {1: ('m0','m1'), 4: ('s11','g11')}),
 'padel-racket-ball-guide': (_w('RACKET|RAKET|РАКЕТКА|РАКЕТКА|SCHLÄGER|RAKIETA|PALA|RAQUETTE'), 'racket', 'mint', 'g', {1: ('s3','g3'), 4: ('korzina','c_co')}),
 'padel-lara-antalya': (_w('LARA|LARA|ЛАРА|ЛАРА|LARA|LARA|LARA|LARA'), 's6', 'day', 'g', {1: ('karta','lara')}),   # 02.01 районы: вопроса о цене здесь нет
 'padel-belek': (_w('BELEK|BELEK|БЕЛЕК|БЕЛЕК|BELEK|BELEK|BELEK|BELEK'), 's7', 'blue', 'g', {3: ('beach','kon')}),
 'padel-kemer': (_w('KEMER|KEMER|КЕМЕР|КЕМЕР|KEMER|KEMER|KEMER|KEMER'), 's8', 'mint', 'g', {3: ('beach','kon')}),
 'padel-side': (_w('SIDE|SİDE|СИДЕ|СІДЕ|SIDE|SIDE|SIDE|SIDE'), 's9', 'gold', 'g', {3: ('beach','kon')}),
 'padel-sarisu-antalya': (_w('SARISU|SARISU|САРЫСУ|САРИСУ|SARISU|SARISU|SARISU|SARISU'), 's10', 'gold', 'g', {1: ('beach','kon'), 4: ('moneta','x1'), 5: ('solo','x3')}),
 'konyaalti-padel-kortlari': (_w('KONYAALTI|KONYAALTI|КОНЬЯАЛТЫ|КОНЬЯАЛТИ|KONYAALTI|KONYAALTI|KONYAALTI|KONYAALTI'), 's10', 'day', 'g', {1: ('beach','kon'), 4: ('chasy','hrs'), 5: ('korzina','c_co')}),
 'english-speaking-padel-coach-antalya': (_w('COACH|ANTRENÖR|ТРЕНЕР|ТРЕНЕР|TRAINER|TRENER|ENTRENADOR|COACH'), 'lesson', 'gold', 'u', {1: ('korzina','c_co'), 2: ('m2','m3'), 3: ('racket','g3')}),
}
# в некоторых переводах вопросов больше или меньше, чем в английском
INACHE = {('what-is-padel','tr'): {1: ('m0','m1'), 2: ('s1','g1'), 5: ('s11','g11')}}
SHIRE = {('best-padel-antalya', l) for l in ('en','tr','ru','uk','pl','de','es','fr')}   # вопрос 2: список клубов по районам, карточка во всю ширину
FILL = ['var(--apr)', 'var(--tl)', '#F2A58A', '#F3C98B', '#BBDDE0', '#F6B26B', '#A9D3C2']
FON = [('var(--paper)', 'paper'), ('var(--sky)', 'sky'), ('#F6DFB9', 'sand2')]
CSS = (HERE/'temy.css').read_text(encoding='utf-8')
_urok = f'<path d="M0 118H140V170H0Z" fill="{ob.C["court"]}"/><path d="M0 118H140" stroke="{ob.K}" stroke-width="4"/>' + ta.man(66, 138, 112, 'fore', '#C98355', ob.K, ob.C['coral'], ob.C['wine']) + ob.ball(118, 72, 9, ob.Y, ob.I, 1.6)
_gost = f'<path d="M0 98H140V170H0Z" fill="{ob.C["sea"]}"/><path d="M0 128Q70 108 140 122V170H0Z" fill="{ob.C["sand"]}"/>' + ob.ball(104, 54, 20, ob.C['coral'], ob.K, 2) + ob.parasol(48, 142, .72, ob.C['coral'], ob.K) + f'<path d="M84 104H120V138H84Z" fill="{ob.C["brick"]}" stroke="{ob.I}" stroke-width="3.5"/><path d="M94 104V94H110V104M84 120H120" stroke="{ob.I}" stroke-width="3.5" fill="none"/>'
_sar = f'<path d="M0 104H140V170H0Z" fill="{ob.C["sea"]}"/>' + ob.ball(70, 92, 40, ob.C['apr'], ob.K, 3) + f'<path d="M0 104H140V170H0Z" fill="{ob.C["sea"]}"/>' + ob.waves(0, 140, 112, 150, ob.K, 4, 9, .7, .32) + ob.boat(92, 128, .42)
_rech = f'<path d="M16 32H100V88H52L34 106V88H16Z" fill="{ob.K}" stroke="{ob.I}" stroke-width="4" stroke-linejoin="round"/><path d="M30 50H84M30 66H68" stroke="{ob.C["coral"]}" stroke-width="7" stroke-linecap="round"/>' + ta.rk(104, 98, 16, ob.C['apr'], 1.05)
_S = lambda i, k: (ob._S[i][1], ob._S[i][2], k)
# марка каждой темы: (фон, рисунок, ключ короткой подписи новой главной)
MARK = {'best-padel-antalya': (*ob.MARKI['vybor'][2:], 'x0'), PRICE: (*ob.MARKI['ceny'][2:], 'x1'), 'padel-lessons-antalya': (ob.C['apr'], _urok, 'x2'),
        'padel-antalya-open-play': (*ob.MARKI['solo'][2:], 'x3'), 'padel-tournaments-antalya': (*ob.MARKI['tl'][2:], 'tl'),
        'padel-court-booking-antalya': (ob.C['tl'], f'<g transform="translate(-1 14) scale(.296)">{ta.kalendar()}</g>', 'y1'), 'padel-antalya-tourists': (ob.C['peach'], _gost, 'y2'),
        'padel-rules-how-to-play': _S(0,'g0'), 'padel-vs-tennis': _S(1,'g1'), 'what-is-padel': _S(2,'g2'), 'padel-racket-ball-guide': _S(3,'g3'), 'kids-padel-antalya': _S(4,'g4'),
        'indoor-padel-antalya': _S(5,'g5'), 'english-speaking-padel-coach-antalya': (ob.C['teal'], _rech, 'y0'), 'konyaalti-padel-kortlari': _S(10,'kon'), 'padel-sarisu-antalya': (ob.C['coral'], _sar, 'y3'),
        'padel-lara-antalya': _S(6,'lara'), 'padel-belek': _S(7,'belek'), 'padel-kemer': _S(8,'kemer'), 'padel-side': _S(9,'side'), 'padel-in-turkey': _S(11,'g11')}
CHTENIE = dict(en='Breadcrumb', tr='Sayfa yolu', ru='Путь к странице', uk='Шлях до сторінки', de='Pfad', pl='Ścieżka', es='Ruta de la página', fr='Fil d’Ariane')

def shirina(w): return max(len(w) + (len(re.findall('[ЮЖШЩФМ]', w)) if len(w) > 9 else 0), 4)   # длинное слово с широкими буквами мельчает раньше

# слова о странице записи V7 Open нажимаются (Growth 29.12), текст прежний
MP_TURNIRY = 'https://v7padel-tur.matchpoint.com.es/tournaments'
MP_SLOVA = "club(?:'|&#x27;|&#39;)s MatchPoint tournament page|kulübün MatchPoint turnuva sayfasında|странице турниров клуба в MatchPoint|сторінці турнірів клубу в MatchPoint"

def tx(s, link):
    """Телефон и «1 000 TL» не рвутся между строк, номер клуба и адрес сайта клуба нажимаются; сам текст не меняется."""
    def one(m):
        w = m[0]
        if w.startswith('http'): return f'<a class="tl" href="{w}">{w}</a>'
        if 'MatchPoint' in w: return f'<a class="tl" href="{MP_TURNIRY}">{w}</a>'
        w = f'<span class="nw">{w}</span>'
        return f'<a class="tl" href="{link}" rel="nofollow">{w}</a>' if m[0][0] == '+' and ob.cp.digits(m[0]) == ob.cp.digits(ob.live.CLUB['phone']) else w
    return re.sub(MP_SLOVA + r'|https://v7padel\.com(?:/\w+)*|\+90[\d ]{9,}\d|\d{1,3}(?:[,.\s]\d{3})+ TL|\d+ TL', one, esc(s))

def rayony(h):
    """Список клубов по районам: каждый район с новой строки и жирным. Слова те же."""
    p = re.split(r'(?<=\. )(?=[^.:,()]{3,40}: |Padel Park (?!Lara|Efeler))', h)
    return ''.join('<span class="ry">' + re.sub(r'^([^.:,()]{3,40}:)(?= )', r'<strong>\1</strong>', x) + '</span>' for x in p)

def cennik(lang):
    """price_table(lang) как билеты: содержимое ячеек дословно, крупно с человека, ниже корт."""
    h = b.price_table(lang)
    if not h: return ''
    cap = re.search(r'<h2>(.*?)</h2>', h, re.S)[1]; note = re.search(r'</table><p>(.*?)</p>', h, re.S)[1]
    th = re.findall(r'<th>(.*?)</th>', h, re.S); rows = [re.findall(r'<td>(.*?)</td>', r, re.S) for r in re.findall(r'<tr>(<td>.*?)</tr>', h, re.S)]
    assert len(rows) == 3 and len(th) in (3, 4) and all(len(r) == len(th) for r in rows), h[:300]   # 4 колонки — три цены (с 01.01.2027)
    two = '<br>' in rows[0][1]
    if two: rows = [[r[0]] + [re.sub(r'<strong>([\d.,\s]+TL)', r'<strong><u>\1</u>', x) for x in r[1:]] for r in rows]
    q = lambda s: escape(s, quote=True)
    tr = ''.join(f'<tr role="row"><td role="cell">{r[0]}</td>' + ''.join(f'<td role="cell" class="{"p" if two or i == 1 else "k"}" data-l="{q(th[i])}">{r[i]}</td>' for i in range(1, len(th))) + '</tr>' for r in rows)
    return (f'<section class="pr perf"><div class="in"><h2>{cap}</h2><table role="table"{" class=two" if two else ""}><thead role="rowgroup"><tr role="row">' + ''.join(f'<th role="columnheader" scope="col">{x}</th>' for x in th)
            + f'</tr></thead><tbody role="rowgroup">{tr}</tbody></table><p class="nt">{note}</p></div></section>')

def bilet(slug, lang, link):
    btn = f'<a class="btn" href="{link}" rel="nofollow">{ob.WI}{esc(b.TOPIC_UI[lang]["wa"])}</a>'
    pr = MAIN.get('pricing') or {}
    if slug == PRICE and pr:
        b.per_person.check(pr); two = b.court_prices.two_prices(pr); three = b.court_prices.three_prices(pr); ui = b.PRICE_UI[lang]
        k = 'court_60_early' if three else 'court_60_day' if two else 'court_60'   # три цены — в билете самая ранняя (утро до 10:00)
        lab = b.PRICE_PERIODS[lang][2] if two else ui['pp']
        when = (b.PRICE_PERIODS_THREE[lang][0] if three else b.PRICE_PERIODS[lang][0]) if two else ''
        # владелец 28.12 (1016): у цены с человека всегда цена корта рядом
        a = (f'<i>{esc(ui["rows"][0])}</i><b>{pr[k + "_pp"]} TL</b><span>{esc(lab)}'
             + f'<br>{esc(ui["court"])}{NBFR if lang == "fr" else ""}: {pr[k]} TL' + (f'<br>{esc(when)}' if two else '') + '</span>')
    else:
        a = f'<i>V7 Padel Antalya</i><b>{esc(MAIN["hours"].replace(" daily", ""))}</b><span>{esc(MAIN["address"])}</span>'
    return f'<div class="tk"><div class="a">{a}</div><div class="b">{btn}</div></div>'

def voprosy(faqs, pics, lang, link, shire=False):
    """Вопрос с рисунком идёт широкой полосой, остальные парами карточек; каждая группа на своём поле бумаги."""
    n = len(faqs); i = w = 0; groups = []; cur = ''; assert max(pics) <= n
    def one(i, c='q'):
        q, a = faqs[i]; h = tx(a, link)
        if shire and i == 1: h = rayony(h)
        return f'<article class="q" style="--c:{FILL[i % len(FILL)]}"><span class="stp no" aria-hidden="true"><b>{i+1}</b></span><h2>{esc(q)}</h2><p>{h}</p></article>'
    while i < n:
        if i + 1 in pics:
            if cur: groups.append(cur); cur = ''
            p, k = pics[i + 1]
            cur += f'<div class="wd{" r" if w % 2 else ""}">{one(i)}<div class="fig" aria-hidden="true"><div class="pc"><span class="stp">{ta.pic(p)}</span></div><em>{esc(W(k, lang))}</em></div></div>'
            i += 1; w += 1
        elif shire and i == 1: cur += f'<div class="sh1">{one(i)}</div>'; i += 1
        else:
            assert i + 1 < n and i + 2 not in pics, (i, n, pics)   # карточка без пары
            cur += one(i) + one(i+1); i += 2
    groups.append(cur); out = ''
    for j, g in enumerate(groups):
        bg = FON[j % 3][0]
        out += f'<section class="qs{" f" if not j else " perf"}" style="--bg:{bg};--prev:{FON[(j-1) % 3][0]}"><div class="in"><div class="qg">{g}</div></div></section>'
    return out, bg

def kluby_sekciya(slug, lang, bg):
    """Открытки районов на «лучших клубах»."""
    sys.path.insert(0, str(HERE.parent)); import kluby
    if slug in kluby.RAYONY and slug in MARK:   # страница района: «Корты рядом»
        r = kluby.ryadom(slug, lang, ob.marka(*MARK[slug][:2])[len('<span class="stp">'):-len('</span>')])
        return f'<section class="qs perf" style="--bg:{bg};--prev:{bg}"><div class="in">{r}</div></section>' if r else ''
    if slug != 'best-padel-antalya' or lang not in kluby.LANGS: return ''
    # те же четыре открытки, что на главной (Hub 12:21); марки — как в списке «Гиды»
    st = {s: ob.marka(*MARK[s][:2])[len('<span class="stp">'):-len('</span>')] for s in ('padel-lara-antalya', 'padel-belek', 'padel-side', 'padel-kemer') if s in MARK}
    return f'<section class="qs perf" style="--bg:{bg};--prev:{bg}"><div class="in">{kluby.otkrytki(lang, stamps=st, star=False, notall=True)}</div></section>'


def render_inner(topic, lang='en'):
    slug = topic['slug']; t = b.topic_facts(topic, lang); ui = b.TOPIC_UI[lang]; words, scn, neb, akt, pics = TEMY[slug]; pics = INACHE.get((slug, lang), pics); slovo = words[lang]
    adresa = ob.adresa_temy(slug, ['en'] + [l for l in b.TOPIC_LANGS if l in topic])
    link = b.wa_link(lang, topic.get('wa_code', 'HUB-GUIDE')); home = b.BASE + ui['back_url']; hn = ui['back'].replace('← ', '')
    J = lambda d: '\n<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    head = J({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t['faqs']]})
    if topic.get('wa_code', 'HUB-GUIDE') != 'HUB-GUIDE': head += J({"@context": "https://schema.org", **b._location_node(MAIN)})
    head += J({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": hn, "item": home}, {"@type": "ListItem", "position": 2, "name": t['h1'], "item": adresa[lang]}]})
    head += '\n<meta name="robots" content="index,follow">'
    hero = (f'<div class="pcd"><div class="fold"><div class="scn" style="--n:{shirina(slovo):g}">{ob._sv(ta.sky(neb))}<div class="tw" aria-hidden="true">{slovo}</div>'
            f'<svg class="ob" viewBox="0 0 480 420" aria-hidden="true">{ta.scene(scn)}</svg><div class="cre"></div><div class="th"><h1><span>{esc(t["h1"])}</span></h1></div></div></div></div>\n'
            f'<div class="in ans"><div class="int"><p>{tx(t["intro"], link)}</p></div>{bilet(slug, lang, link)}{ob.reklama(lang)}</div>')
    qa, bg = voprosy(t['faqs'], pics, lang, link, (slug, lang) in SHIRE)
    crumbs = f'<nav class="bc in" aria-label="{CHTENIE[lang]}"><ol><li><a href="{home}">{esc(hn)}</a></li><li aria-current="page">{esc(t["h1"])}</li></ol></nav>'
    links = [(u, l, en, u.rstrip('/').rsplit('/', 1)[1]) for u, l, en in b.topic_links(lang, exclude_slug=slug)]
    links.sort(key=lambda x: list(MARK).index(x[3])); note = b.NAV_UI[lang][1].strip(' ()')
    def mr(u, l, en, s):   # короткая подпись новой главной, полное название статьи — во всплывающей подсказке
        # подпись — на языке страницы, даже если статья только на английском: она стоит под заголовком
        # «(на английском)» (вычитка 26.12: на uk были латиницей «Coach who speaks English», «Konyaaltı»)
        bg, ris, k = MARK[s]; g = lang
        return f'<li><a href="{u}" title="{escape(l, quote=True)}"{" hreflang=en" if en else ""}>{ob.marka(bg, ris).replace("0 6 140 158", "0 16 140 126")}{esc(W(k, g))}</a></li>'
    svoi = ''.join(mr(*x) for x in links if not x[2]); angl = ''.join(mr(*x) for x in links if x[2])
    gd = (f'<section class="gd perf" style="--prev:{bg}"><div class="in"><div class="gt"><h2>{esc(b.NAV_UI[lang][0])}</h2><p class="see">{ui["see"].format(home=home)}</p></div><ul class="mrk">{svoi}</ul>'
          + (f'<h3>{esc(note[0].upper() + note[1:])}</h3><ul class="mrk">{angl}</ul>' if angl else '') + '</div></section>')
    back = ob.oborot(lang, W('fh', lang), f'<p>{esc(W("fp", lang))}</p><a class="btn" href="{link}" rel="nofollow">{ob.WI}{esc(ui["wa"])}</a>', prev='tl', zakryto=False)
    h = ob.stranica(lang, t['title'], t['desc'], adresa, hero, crumbs + (cennik(lang) if slug == PRICE else '') + qa + kluby_sekciya(slug, lang, bg) + gd + back,
                    unquote(link.split('text=', 1)[1]), aktiv=akt, css=CSS + (__import__('kluby').CSS2 if kluby_sekciya(slug, lang, bg) else ''), head=head, data=False, zakryto=False)
    h = h.replace('</style></head><body>', '</style></head><body class="tm">', 1).replace('<footer><div class="in"><div>', f'<footer><div class="in"><div><p class="fc">{ui["footer"].replace("{d}", f'<span class="nw">{ob.live.FACTS_CHECKED}</span>')}</p>', 1)
    a, z = h.split('<style>', 1); h = a.replace('&#x27;', "'") + '<style>' + z   # апостроф в title и описаниях как на живых страницах
    assert 'class="tm"' in h and 'class="fc"' in h
    return h
