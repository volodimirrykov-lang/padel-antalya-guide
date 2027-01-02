"""Страница «Турниры — эта неделя» в виде «Открытка». render(lang, events, gen) как у tournaments_page.render."""
import datetime as dt, re, sys
from html import escape as esc
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import obolochka as ob
from obolochka import C, I, K, Y, W, live, tp, raketka
import dni
HERE = Path(__file__).resolve().parent
DAY = dict(en=('today','tomorrow'), tr=('bugün','yarın'), ru=('сегодня','завтра'), uk=('сьогодні','завтра'), de=('heute','morgen'), pl=('dziś','jutro'), es=('hoy','mañana'), fr=('aujourd’hui','demain'))
SLOVO = dict(en='TOURNAMENTS', tr='TURNUVALAR')   # первое слово заголовка тут не о теме; ru и uk начинаются с «Турниры»
DENGI = dict(ru='Запись на racket.id; у турниров своя цена участия, она указана там.', uk='Запис на racket.id; у турнірів своя ціна участі, її вказано там.')
OPEN_MP = dict(ru=', на V7 Antalya Open — в MatchPoint;', uk=', на V7 Antalya Open — у MatchPoint;', en=', for V7 Antalya Open in MatchPoint;', tr=', V7 Antalya Open için MatchPoint’te;', de=', für V7 Antalya Open in MatchPoint;', pl=', na V7 Antalya Open w MatchPoint;', es=', para V7 Antalya Open en MatchPoint;', fr=', pour le V7 Antalya Open sur MatchPoint\u00a0;')
NET = dict(en='no games', tr='oyun yok', ru='игр нет', uk='ігор немає', de='keine Spiele', pl='brak gier', es='sin partidos', fr='pas de parties')

# ---------- значки игр 80×80: один контур 3,5
P = f'stroke="{I}" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"'
mb = lambda x,y,r: f'<circle cx="{x}" cy="{y}" r="{r}" fill="{Y}" {P}/>'
_ar = lambda a: f'<g transform="rotate({a} 40 40)"><path d="M22 11Q40 1 57 11" fill="none" {P}/><path d="M59 3V13H49" fill="none" {P}/></g>'
ICONS = dict(
 mex=''.join(map(_ar,(0,90,180,270)))+''.join(f'<circle cx="{x}" cy="{y}" r="10" fill="{c}" {P}/>' for x,y,c in((28,28,C['coral']),(52,28,C['teal']),(28,52,C['teal']),(52,52,C['coral'])))+mb(40,40,6),
 rank=f'<path d="M5 74V54H28V74Z" fill="{C["teal"]}" {P}/><path d="M52 74V48H75V74Z" fill="{C["apr"]}" {P}/><path d="M28 74V38H52V74Z" fill="{C["coral"]}" {P}/>'+mb(40,19,12),
 pair=raketka(26,31,-20,C['coral'],1)+raketka(54,31,20,C['teal'],1)+mb(40,70,7),
 lady=f'<path d="M40 46V75" fill="none" {P}/><path d="M40 74Q20 70 17 50Q37 54 40 74ZM40 74Q60 70 63 50Q43 54 40 74Z" fill="{C["teal"]}" {P}/><path d="M40 48C20 46 18 26 23 8L32 19L40 4L48 19L57 8C62 26 60 46 40 48Z" fill="{C["coral"]}" {P}/><path d="M40 4L48 19Q50 36 40 48Q30 36 32 19Z" fill="{C["apr"]}" {P}/>',
 cup=f'<path d="M56 36H64A10 10 0 0 1 64 58H54" fill="none" {P}/><path d="M10 28H57V52Q57 72 40 72H27Q10 72 10 52Z" fill="{K}" {P}/><path d="M10 40H57V52H10Z" fill="{C["coral"]}" {P}/><path d="M24 7q-6 6 0 13M41 7q-6 6 0 13" fill="none" {P}/>',
 all=f'<path d="M10 20H70V58H10Z" fill="#BBDDE0" {P}/><path d="M40 20V58" fill="none" {P}/><path d="M4 58H76V73H4Z" fill="{C["court"]}" {P}/>'+mb(40,40,11),
 fun=''.join(f'<path d="M40 13V4" transform="rotate({a} 40 40)" fill="none" {P}/>' for a in range(0,360,45))+f'<circle cx="40" cy="40" r="19" fill="{C["coral"]}" {P}/>'+mb(40,40,8))
SYM = '<svg width="0" height="0" style="position:absolute" aria-hidden="true">' + ''.join(f'<symbol id="i-{k}" viewBox="0 0 80 80">{v}</symbol>' for k,v in ICONS.items()) + f'<symbol id="mb" viewBox="0 0 20 20"><circle cx="10" cy="10" r="8.2" fill="{Y}" stroke="{I}" stroke-width="2.6"/></symbol></svg>'
clean = lambda s: re.sub(r"\s+", " ", live._EMOJI.sub("", s)).strip().replace("'", '’')
def rule(s):
    s = s.upper(); r = None; k = 'fun'
    if 'MEXICANO' in s: r, k = 'gm', 'mex'
    elif 'PAIR AMERICANO' in s: r, k = 'r_pair', 'pair'
    elif 'RANKED' in s and '1100+' in s: r, k = 'r_rk2', 'rank'
    elif 'RANKED' in s and 'TO 1100' in s: r, k = 'r_rk1', 'rank'
    elif 'LADY' in s: r, k = 'r_lady', 'lady'
    elif 'ALL LEVELS' in s: r, k = 'ga', 'all'
    return r, 'cup' if 'COFFEE' in s else k
opened = lambda e: not e['full'] and 'ALL LEVELS' in e['title'].upper()
COL = [C['apr'],'#8FCDBF','#F3C98B','#F2A58A','#BBDDE0','#E3C58F','#A9D3C2','#F0B48C']

def shagi(s):
    """Три шага из существующей строки how_text: по предложениям, а если их два, последнее делится у «или»."""
    p = re.split(r'(?<=[.!])\s+', s.strip())
    if len(p) == 2:
        m = re.search(r'(?:,| —)\s+(or|veya|или|або|oder|lub|albo|o|ou)\s', p[1])
        if m: a, b = p[1][:m.start()], p[1][m.start(1):]; p = [p[0], a + '.', b[0].upper() + b[1:]]
    return p

def render(lang, events, gen):
    t = tp.L10N[lang]; w = lambda k: W(k, lang); wds = live.WD[lang]
    wa_text = t['wa_text'] + ' [HUB-TURNUVA]'; WA = ob.wa(wa_text)
    adresa = ob.adresa_temy(tp.SLUG, list(tp.L10N)); iso = lambda e: e['start'].strftime('%Y-%m-%dT%H:%M:00+03:00')
    ico = lambda k: f'<svg class="ic" viewBox="0 0 80 80" aria-hidden="true"><use href="#i-{k}"/></svg>'
    def pair_wa(s):  # «Сначала напишите нам» / «Message us first» — ссылкой WhatsApp
        m = re.match(r'(.*[?;]\s)([^?;]+)$', s)
        return f'{esc(m[1])}<a class="wl" href="{WA}" rel="nofollow">{esc(m[2])}</a>' if m else esc(s)
    def seats(e):  # мячи — только когда занята хотя бы половина, как и число мест
        if not (0 < e['free']*2 <= e['slots']) or e['slots'] > 16: return ''
        return f'<span class="bl" aria-hidden="true"><i class="o" style="--k:{e["slots"]-e["free"]}"></i><i class="y" style="--k:{e["free"]}"></i></span>'
    def parts(e):
        ti = clean(e['title']); r, k = rule(ti)
        if r in ('gm','ga'): tx = f'<strong>{esc(w(r))}</strong><small class="tn">{esc(ti)}</small>'
        else: tx = f'<strong>{esc(ti)}</strong>' + (f'<small class="tn">{pair_wa(w(r)) if r == "r_pair" else esc(w(r))}</small>' if r else '')
        pr = tp.price_text(e)   # 5f14ef: цена видна там же, где в разметке offers
        if pr: tx += f'<small class="tn pr">{esc(pr)}</small>'
        tm = f'<time datetime="{iso(e)}">{e["start"]:%H:%M}' + (f'–{esc(e["end"])}' if e['end'] else '') + '</time>'
        st = f'<span class="st">{esc(t["full"])}</span>' if e['full'] else f'<span class="f">{esc(tp.status_text(e, t))}</span>'
        lab = (t['waitlist'] if e['full'] else t['signup']) if e['link'] else t['wa_short']
        return k, tx, tm, st, esc(lab), esc(e['link'] or WA)
    # верхний билет
    nx = next((e for e in events if opened(e)), None) or next((e for e in events if not e['full'] and not e.get('closed')), None); hero = ''
    if nx:
        k, tx, tm, st, lab, href = parts(nx); d = nx['start']
        hero = (f'<div class="big" id="nx" data-any="{esc(w("nxt_any"))}" data-all="{esc(w("nxt"))}"><article class="bt"><div class="m"><small class="nl">{esc(w("nxt") if opened(nx) else w("nxt_any"))}</small>'
                f'<span class="lf"><i>{wds[d.weekday()]}</i> <b>{d:%d}<u>.{d:%m}</u></b></span><div>{tm}<div class="tx">{tx}</div></div></div>'
                f'<div class="s"><div class="q">{st}{seats(nx)}</div><div class="go"><a href="{href}" class="j" rel="nofollow">' + (lab if nx['link'] else f'<span>{lab}</span>') + '</a>'
                + (f'<a class="jw" href="{WA}" rel="nofollow">{esc(t["wa_short"])}</a>' if nx['link'] else '') + '</div></div></article></div>')
    # лента недели и дни
    dates = sorted({e['start'].date() for e in events}); first = min([dt.datetime.now(tp.ANTALYA).date()] + dates); lent = days = ''; n = 0
    for i in range(((dates[-1] if dates else first) - first).days + 1):
        d = first + dt.timedelta(i); wd = d.weekday(); ev = [e for e in events if e['start'].date() == d]
        net = f'<i>{wds[wd]}</i><b>{d.day}</b><em>{NET[lang]}</em>'
        if not ev: lent += f'<span class="no" data-date="{d}">{net}</span>'; continue
        c = COL[n % len(COL)]; n += 1; idd = f'd{d:%m%d}'; bs = '<svg><use href="#mb"/></svg>' * len(ev)
        lent += f'<a href="#{idd}" data-date="{d}" style="--c:{c}" aria-label="{esc(t["days"][wd])} {d:%d.%m}"><span class="ds"><i>{wds[wd]}</i><b>{d.day}</b><span class="mk" aria-hidden="true">{bs}</span></span></a>'
        li = ''
        for e in ev:
            k, tx, tm, st, lab, href = parts(e)
            li += (f'<li data-start="{iso(e)}" data-free="{0 if e["full"] or e.get("closed") else 1}"{" data-open" if opened(e) else ""}><article class="tkt{" x" if e["full"] else ""}" style="--c:{c}"><div class="b"><div class="w">{tm}{tx}</div>{ico(k)}</div>'
                   f'<div class="s">{st}{seats(e)}<a href="{href}" class="j" rel="nofollow">{lab}</a>'
                   + (f'<a class="jw" href="{WA}" rel="nofollow" aria-label="{esc(t["wa_short"])}"><span>{esc(t["wa_short"])}</span></a>' if e["full"] and e["link"] else '') + '</div></article></li>\n')
        days += (f'<section class="day" id="{idd}" data-date="{d}" data-wd="{wds[wd]}" data-dm="{d:%d}.{d:%m}"><div class="smp{" dk" if wd in dni.DARK else ""}" aria-hidden="true"><div class="sa"><svg viewBox="0 0 160 210" preserveAspectRatio="xMidYMax slice">{dni.stamp(wd)}</svg><b>{d.day}</b></div></div>'
                 f'<h2><span class="hand">{esc(t["days"][wd])}</span> <span class="dm">{d:%d.%m}</span></h2><ul class="tks n{1 if len(ev)==1 else 3 if len(ev) in (3,6) else 2}">\n{li}</ul></section>\n')
    lead = f'<div class="lead"><p>{esc(t["intro"])}</p><span class="upd">{t["asof"]} {gen.astimezone(tp.ANTALYA):%d.%m.%Y %H:%M} (UTC+3)</span></div>'
    week = (f'<div class="wk" id="nd" data-today="{DAY[lang][0]}" data-tomorrow="{DAY[lang][1]}" data-none="{NET[lang]}">' + (f'<nav class="days perf0" aria-label="{esc(w("th"))}"><div class="in">{lent}</div></nav>' if lent and events else '')
            + f'<div class="in lst">{lead}<p class="none"{" hidden" if events else ""} data-t="{esc(t["none"])}">{"" if events else esc(t["none"])}</p>\n{days}</div></div>')
    # как участвовать
    dengi = DENGI.get(lang) or re.split(r'(?<=\.)\s+', w('tp'))[1]
    if tp.open_signup(events): dengi = re.sub(r'[\u00a0\u202f ]?;', lambda m: OPEN_MP[lang], dengi, count=1)   # fr: узкий пробел перед «;» уходит вместе с ним
    q, a = w('tf0').split('? ', 1); q += '?'
    how = ('<ol class="sh">' + ''.join(f'<li>{esc(x)}</li>' for x in shagi(tp.how_text(lang, events))) + f'</ol><p class="ex">{esc(dengi)}</p>'
           f'<a class="btn" href="{WA}" rel="nofollow">{ob.WI}<span>{esc(t["cta"])}</span></a><p class="tf">{esc(q)} <a href="{live.guide_href("padel-lessons-antalya", lang)[0]}">{esc(a)}</a></p>')
    g = lambda s, k: (live.guide_href(s, lang)[0], w(k))
    h1 = t['h1'].split(' ', 1)
    telo = SYM + week + ob.oborot(lang, t['how'], how, fon='beach', prev='paper') + ob.marki(lang, ['tl','solo','pravila'], prev='sand', ssylki=[g('best-padel-antalya','x0'), g('padel-court-prices-antalya','x1')])
    html = ob.stranica(lang, t['title'], t['desc'], adresa, ob.oblozhka(lang, SLOVO.get(lang, h1[0]), h1[1], hero, h1=t['h1'] if lang in SLOVO else ''), telo, wa_text, aktiv='t',
                       schema=tp.event_schema([{**e, 'title': clean(e['title'])} for e in events], lang), css=ob.css('turniry.css'), js=JS, turniry='#nd')
    return adresa[lang], html

JS = '''(function(d){var n=d.getElementById('nx'),K=d.getElementById('nd'),q=function(s,r){return[].slice.call((r||d).querySelectorAll(s))};
function day(k){return new Date(Date.now()+108e5+k*864e5).toISOString().slice(0,10)}
function link(id){return d.querySelector('.days a[href="#'+id+'"]')}
function go(){var now=Date.now(),L=q('.tks li'),T=day(0),M=day(1);L.forEach(function(l){l.hidden=Date.parse(l.dataset.start)<=now});
q('.days [data-date]').forEach(function(a){a.hidden=a.dataset.date<T});
q('.day').forEach(function(s){var c=q('li',s).filter(function(l){return!l.hidden}).length,a=link(s.id);s.hidden=!c;
var h=s.querySelector('h2'),b=h.querySelector('.yl'),w=s.dataset.date==T?K.dataset.today:s.dataset.date==M?K.dataset.tomorrow:'';
if(w&&!b){b=d.createElement('span');b.className='yl';h.appendChild(b)}if(b){b.textContent=w;b.hidden=!w}
if(!a)return;if(!c){var x=d.createElement('span'),e=d.createElement('em');x.className='no';x.dataset.date=s.dataset.date;x.hidden=a.hidden;x.appendChild(a.querySelector('i'));x.appendChild(a.querySelector('b'));e.textContent=K.dataset.none;x.appendChild(e);a.replaceWith(x)}
else q('.mk svg',a).slice(c).forEach(function(m){m.remove()})});
var live=L.filter(function(l){return!l.hidden});var Z=d.querySelector('.none');Z.hidden=!!live.length;Z.textContent=live.length?'':Z.dataset.t;if(!n)return;
var o=live.filter(function(l){return l.dataset.open!==undefined})[0],e=o||live.filter(function(l){return l.dataset.free=='1'})[0];n.hidden=!e;if(!e)return;
if(n.querySelector('time').dateTime==e.dataset.start)return;var g=function(s){return e.querySelector(s)},s=e.closest('.day'),p=s.dataset.dm.split('.');
n.querySelector('.nl').textContent=o?n.dataset.all:n.dataset.any;n.querySelector('time').outerHTML=g('time').outerHTML;
n.querySelector('.tx').innerHTML=q('strong,small',g('.w')).map(function(x){return x.outerHTML}).join('');
n.querySelector('.q').innerHTML=q('.f,.bl',e).map(function(x){return x.outerHTML}).join('');
n.querySelector('.j').href=g('.j').href;n.querySelector('.j').textContent=g('.j').textContent;
n.querySelector('.lf i').textContent=s.dataset.wd;n.querySelector('.lf b').innerHTML=p[0]+'<u>.'+p[1]+'</u>'}
function cur(){var S=q('.day:not([hidden])'),c=null,bar=d.querySelector('.days');if(!bar)return;var y=(getComputedStyle(bar).position=='sticky'?bar.offsetHeight:0)+90;
S.forEach(function(s){if(s.getBoundingClientRect().top<=y)c=s});c=c||S[0];q('.days a').forEach(function(a){if(c&&a.hash=='#'+c.id)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current')})}
var w=0;function on(){if(!w)w=requestAnimationFrame(function(){w=0;cur()})}
go();cur();setInterval(function(){go();cur()},60000);addEventListener('scroll',on,{passive:true});addEventListener('resize',on);
d.addEventListener('click',function(e){q('details[open]').forEach(function(x){if(!x.contains(e.target)||e.target.closest('.mn nav a'))x.open=false})})})(document)'''
