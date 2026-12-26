"""Рисунки страниц тем: сцены на открытке и вставки между ответами. Всё собрано из art.py и map.py новой главной."""
import json, re, subprocess, sys
from pathlib import Path
import obolochka  # пути к рисункам главной и её марки
from art import *            # noqa
from map import court_ic, birds, cloud, G1, G2, G3  # noqa
MIN = json.loads(subprocess.run([sys.executable, '-B', '-c', 'import hero,json;print(json.dumps(hero.minute()))'],
                                cwd=Path(__file__).resolve().parents[1]/'tr', capture_output=True, text=True, check=True).stdout)
I, K, Y = C['ink'], C['cream'], '#E5FF2B'
S = stamps()
inner = lambda s: re.sub(r'^<svg[^>]*>|</svg>$', '', s)
sand = lambda y=330: (f'<path d="M-150 440Q10 {y+4} 230 {y}T720 {y-14}V640H-150Z" fill="{K}" transform="translate(-8 -7)"/>'
                      f'<path d="M-150 440Q10 {y+4} 230 {y}T720 {y-14}V640H-150Z" fill="{C["sand"]}"/>')
rk = lambda x, y, ro, c, s=1, d='': (f'<g transform="translate({x} {y}) rotate({ro}) scale({s})"><path d="M-3 18H3V42H-3Z" fill="{I}"/>'
    f'<path d="M0 -26C20 -26 23 -7 17 7C13 17 7 21 0 22C-7 21 -13 17 -17 7C-23 -7 -20 -26 0 -26Z" fill="{c}" stroke="{I}" stroke-width="3" {d}/><g fill="{I}">'
    + ''.join(f'<circle cx="{a}" cy="{b}" r="2"/>' for a in (-8, 0, 8) for b in (-14, -6, 2)) + '</g></g>')
def man(x, y, H, pose, skin, top, bot, hair, flip=False):
    cam = type('Q', (), dict(p=lambda s, a, b, z=0: (x, y), k=lambda s, b: 1))()
    return player(cam, 0, 0, H, pose, skin, top, bot, hair, flip)
def pal(x, y, h, l, s, n, dark=False): return palm(x, y, h, l, s, C['teal'], I if dark else C['td'], C['brick'], n)
def stampart(i, x, y, s, ro):
    bg, a = S[i][1], S[i][2]
    return (f'<g transform="translate({x} {y}) rotate({ro}) scale({s})"><path d="M-78 -86H78V86H-78Z" fill="{I}" opacity=".25" transform="translate(4 7)"/>'
            f'<path d="M-78 -86H78V86H-78Z" fill="#FFFDF6" stroke="#FFFDF6" stroke-width="7" stroke-dasharray=".1 10.6" stroke-linecap="round"/>'
            f'<svg x="-70" y="-78" width="140" height="156" viewBox="0 6 140 156"><rect y="6" width="140" height="156" fill="{bg}"/>{a}</svg></g>')
podium = (f'<g transform="translate(60 40) scale(2.5)"><path d="M14 146V108H52V146ZM52 146V80H90V146ZM90 146V96H126V146Z" fill="{K}" stroke="{I}" stroke-width="3.4" stroke-linejoin="round"/>'
          f'<path d="M52 80H90V90H52ZM14 108H52V116H14ZM90 96H126V104H90Z" fill="{C["apr"]}" stroke="{I}" stroke-width="2.4"/>' + ball(71, 50, 22, Y, I, 3) + '</g>')
def person(x, y, H, top, pose='wait', flip=False, skin='#C98355', bot=None): return man(x, y, H, pose, skin, top, bot or I, C['wine'], flip)
def steklo(x0, x1, y0, y1, n):
    """стеклянная стена в n секций с рамой"""
    w = (x1 - x0)/n
    return (f'<path d="M{x0} {y0}H{x1}V{y1}H{x0}Z" fill="#EAF7F2" opacity=".62"/><path d="' + ''.join(f'M{x0+w*i+w*.2:.0f} {y1-8}L{x0+w*i+w*.62:.0f} {y0+10}' for i in range(n)) + f'" stroke="{K}" stroke-width="7" opacity=".8"/>'
            + f'<path d="M{x0} {y0}H{x1}M{x0} {y1}H{x1}' + ''.join(f'M{x0+w*i:.0f} {y0}V{y1}' for i in range(n+1)) + f'" stroke="{I}" stroke-width="4.5" fill="none"/>')
def roof():
    """корт под навесом: стекло сзади и по бокам, пол корта до самых столбов, игроки для масштаба"""
    o = f'<path d="M22 384L92 296H388L458 384Z" fill="{C["td"]}"/><path d="M50 376L104 300H376L430 376Z" fill="{C["court"]}"/>'
    o += f'<path d="M88 322H392M66 353H414M240 322V353" stroke="{K}" stroke-width="3.6" fill="none"/>'
    o += steklo(104, 376, 208, 300, 4)
    for q in (((44, 380), (104, 300), (104, 208), (44, 236)), ((436, 380), (376, 300), (376, 208), (436, 236))):
        m = ((q[0][0]+q[1][0])/2, (q[0][1]+q[1][1])/2, (q[2][1]+q[3][1])/2)
        o += f'<path d="{P(q)}" fill="#EAF7F2" opacity=".5"/><path d="{P(q)}M{m[0]} {m[1]}V{m[2]}" stroke="{I}" stroke-width="4.5" fill="none" stroke-linejoin="round"/>'
    o += person(300, 326, 66, C['apr'], 'ready', True, '#A9633A')
    o += f'<path d="M78 317H402V337H78Z" fill="{I}" opacity=".34"/><path d="M78 316H402" stroke="{K}" stroke-width="5"/><path d="M78 313V340M402 313V340" stroke="{I}" stroke-width="5"/>'
    o += person(172, 370, 92, C['coral'], 'fore', False, '#C98355', K) + ball(238, 262, 9, Y, I, 1.8)
    o += f'<path d="M44 384V150M436 384V150M104 208V140M376 208V140" stroke="{I}" stroke-width="8"/>'
    return o + f'<path d="M10 160L240 56L470 160L456 176L240 82L24 176Z" fill="{C["brick"]}"/><path d="M24 176L240 82L456 176Z" fill="{K}" opacity=".9"/><path d="M130 130V176M240 82V176M350 130V176M24 176H456" stroke="{C["brick"]}" stroke-width="6"/>'
def kort(n):
    """корт сверху-спереди: двое или четверо игроков, стекло сзади"""
    o = f'<path d="M-90 330H600V500H-90Z" fill="{C["sand"]}"/>' + steklo(96, 384, 92, 190, 4) + f'<path d="M96 190H384L468 384H12Z" fill="{C["court"]}"/>'
    o += f'<path d="M96 190H384L468 384H12ZM80 226H400M34 334H446M240 226V334" stroke="{K}" stroke-width="5" fill="none" stroke-linejoin="round"/>'
    back = [(158, 222, C['apr']), (326, 222, C['cream'])] if n == 4 else [(296, 226, C['apr'])]
    front = [(118, 366, C['coral']), (346, 366, C['tl'])] if n == 4 else [(150, 366, C['coral'])]
    for i, (x, y, t) in enumerate(back): o += person(x, y, 104, t, 'ready', True, '#A9633A' if i else '#D79867', I)
    o += f'<path d="M50 246H430V282H50Z" fill="{I}" opacity=".38"/><path d="M50 244H430" stroke="{K}" stroke-width="7"/><path d="M50 238V288M430 238V288" stroke="{I}" stroke-width="7"/>'
    for i, (x, y, t) in enumerate(front): o += person(x, y, 168, t, 'ready' if i else 'fore', bool(i), '#C98355', K if t != C['tl'] else I)
    return o + ball(236, 150, 11, Y, I, 2)
def metka(x, y, s, c, r=True):
    return f'<ellipse cx="{x}" cy="{y}" rx="{20*s}" ry="{6*s}" fill="{I}" opacity=".3"/><g transform="translate({x} {y}) scale({s})"><path d="M0 0C-34 -40 -38 -56 -38 -70A38 38 0 0 1 38 -70C38 -56 34 -40 0 0Z" fill="{c}" stroke="{I}" stroke-width="4"/>{ball(0, -70, 20, Y, I, 3)}</g>'
def karta():
    """карта города: берег, дорога и три метки"""
    o = f'<path d="M-90 290Q60 250 170 292T360 300T600 262V500H-90Z" fill="{C["sea"]}"/>' + waves(-60, 540, 318, 420, C['tl'], 9, 14, .8)
    o += f'<path d="M-90 290Q60 250 170 292T360 300T600 262" stroke="{K}" stroke-width="9" fill="none"/>'
    o += f'<path d="M-90 40Q70 60 150 0H-90Z" fill="{C["tl"]}"/><path d="M300 -10Q340 70 460 60T600 90V-10Z" fill="{C["tl"]}"/>'
    o += f'<path d="M-90 210C40 190 90 120 200 150S360 240 600 170" stroke="{K}" stroke-width="16" fill="none"/><path d="M-90 210C40 190 90 120 200 150S360 240 600 170" stroke="{C["cop"]}" stroke-width="4" stroke-dasharray="3 14" stroke-linecap="round" fill="none"/>'
    return o + metka(104, 236, 1.25, C['coral']) + metka(250, 168, .9, C['tl']) + metka(382, 262, 1.5, C['apr'])
def korzina(): return sand(330) + f'<g transform="translate(-562 -858) scale(3.4)">{basket}</g>' + ball(424, 340, 28, Y, I, 3.4) + ball(62, 352, 24, Y, I, 3)
def moneta(): return f'<g transform="translate(240 200) scale(3.1) translate(-70 -78)">{obolochka._ceny}</g>'
def kalendar():
    o = f'<g transform="rotate(-4 240 200)"><path d="M104 74H384V352H104Z" fill="{I}" opacity=".22" transform="translate(9 11)"/><path d="M104 74H384V352H104Z" fill="#FFFDF6"/><path d="M104 74H384V138H104Z" fill="{C["brick"]}"/><path d="M160 54V98M328 54V98" stroke="{I}" stroke-width="13" stroke-linecap="round"/>'
    o += ''.join(f'<path d="M{126+x*62} {158+y*62}h48v48h-48Z" fill="{C["apr"] if (x + y) % 3 else C["tl"]}"/>' for y in range(3) for x in range(4))
    return o + f'{ball(274, 244, 36, Y, I, 5)}</g>'
def chasy():
    o = f'<circle cx="240" cy="200" r="150" fill="{I}" opacity=".22" transform="translate(8 11)"/><circle cx="240" cy="200" r="150" fill="{C["coral"]}"/><circle cx="240" cy="200" r="122" fill="#FFFDF6"/>'
    o += f'<path d="M240 90V112M240 288V310M130 200H152M328 200H350" stroke="{I}" stroke-width="10" stroke-linecap="round"/><path d="M240 200V126" stroke="{I}" stroke-width="12" stroke-linecap="round"/><path d="M240 200L186 232" stroke="{I}" stroke-width="15" stroke-linecap="round"/>'
    return o + ball(240, 200, 17, Y, I, 3)
def sails(): return ''.join(f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{vb}" overflow="visible">{inner(s)}</svg>'
    for s, x, y, w, h, vb in ((sail(1), -52, 196, 150, 142, '-150 -236 320 302'), (sail(1.5), 68, 118, 190, 224, '-150 -311 320 377'), (sail(2), 224, 26, 230, 325, '-150 -386 320 452')))
basket = f'<g transform="translate(236 352)">' + ''.join(ball(x, y, 11, Y, I, 1.6) for x, y in ((-20, -44), (2, -50), (22, -44), (-9, -36), (13, -36))) + f'<path d="M-36 -36H38L28 8H-26Z" fill="{C["brick"]}"/><path d="M-32 -22H34M-29 -8H31" stroke="{K}" stroke-width="3"/></g>'

def scene(n):
    """передний предмет сцены, поле 480×420, низ стоит на берегу"""
    if n == 'beach': return sand() + court_ic(150, 262, 2.9, 'ro') + pal(420, 380, 250, -40, 1.05, 3) + pal(352, 356, 150, 18, .7, 6) + parasol(84, 372, .95, C['coral'], K) + parasol(306, 408, .8, C['teal'], K)
    if n == 'lesson': return sand(340) + f'<path d="M14 396L70 330H420L476 396Z" fill="{C["court"]}"/><path d="M42 362H450" stroke="{K}" stroke-width="5"/>' + man(110, 366, 262, 'fore', '#C98355', K, C['coral'], C['wine']) + man(372, 362, 262, 'ready', '#A9633A', C['apr'], I, I, True) + basket + ball(236, 150, 14, Y, I, 2) + f'<path d="M160 214Q190 160 222 152" stroke="{K}" stroke-width="5" stroke-dasharray="2 11" stroke-linecap="round" fill="none"/>'
    if n == 'kids': return (sand(340) + f'<path d="M398 196Q436 232 402 258T369 305" stroke="{I}" stroke-width="2.6" fill="none"/>'
        + f'<g transform="translate(406 98) scale(1.72) rotate(10)"><path d="M0 -46L30 -6L0 44L-30 -6Z" fill="{C["teal"]}" stroke="{K}" stroke-width="5" stroke-linejoin="round"/><path d="M0 -46V44M-30 -6H30" stroke="{K}" stroke-width="2.4"/><path d="M0 46L-9 58H9Z" fill="{C["coral"]}"/></g>'
        + man(120, 384, 196, 'fore', '#C98355', C['teal'], C['apr'], C['wine']) + man(396, 388, 170, 'wait', '#D79867', C['coral'], C['td'], I, True) + ball(242, 300, 13, Y, I, 2) + parasol(20, 384, .8, C['coral'], K))
    if n == 'rules': return sand(350) + f'<svg x="20" y="84" width="446" height="290" viewBox="24 28 192 142" overflow="visible"><g transform="rotate(-6 120 100)">{inner(MIN[0])}</g></svg>'
    if n == 'racket': return sand(350) + rk(180, 176, -20, C['coral'], 5.2) + ball(372, 300, 54, Y, I, 6)
    if n == 'roof': return sand(356) + roof()
    if n in RIS: return RIS[n]()
    if n == 'cup': return sand(356) + podium
    if n == 'sails': return sails()
    if n == 'solo': return sand(356) + rk(130, 190, -16, C['coral'], 4.3) + rk(344, 190, 16, K, 4.3, 'stroke-dasharray="6 5"') + ball(238, 344, 26, Y, I, 3.4)
    if n == 'tennis': return sand(356) + f'<g transform="translate(36 -10) scale(2.86)">{S[1][2]}</g>'
    if n == 'what': return sand(350) + f'<g transform="translate(14 -128) scale(3.2)">{S[2][2]}</g>'
    i = int(n[1:]); return sand(362) + pal(30, 400, 210, 26, .9, 3) + stampart(i, 250, 196, 2.0, 5) + parasol(92, 410, .8, C['coral'], K)

def sky(kind):
    """небо, солнце, горы и море под словом; оттенок по группе тем"""
    bg, sun, far, mid = {'day': (C['peach'], '#F58A66', (G1, G2), (G3, '#1D7472')), 'mint': ('#CFE6DC', C['apr'], ('#8DC4B4', G2), (G3, '#1D7472')),
                         'gold': ('#F8CF95', C['coral'], (G1, G2), (G3, '#1D7472')), 'blue': ('#C9E4E2', C['coral'], ('#8DC4B4', G2), (G3, '#1D7472'))}[kind]
    o = f'<path d="M0 0H1440V540H0Z" fill="{bg}"/>' + rays(1130, 190, 1400, K, 26, .55) + cloud(330, 50, .46, K, .95) + cloud(740, 58, .4, K, .85) + birds(1330, 96, .6, C['td'])
    o += ball(1130, 190, 150, sun, K, 10, 'sun')
    o += ridge([(560,340),(640,300),(730,322),(820,280),(900,312),(985,276),(1070,314),(1150,270),(1240,306),(1330,264),(1470,296)], 386, *far, 31)
    o += ridge([(-40,330),(40,300),(110,322),(196,270),(262,310),(330,290),(410,330),(500,310),(590,340),(700,360)], 392, *far, 4, snow=K, snowy=296)
    o += ridge([(-60,366),(30,340),(110,364),(200,332),(300,366),(390,350),(500,378)], 420, *mid, 22)
    o += f'<path d="M0 370H1440V540H0Z" fill="{C["sea"]}"/>' + waves(0, 1440, 380, 540, C['tl'], 31, 30, .75) + waves(0, 1440, 380, 540, C['td'], 32, 16, .4)
    return o + boat(720, 432, .5) + boat(560, 404, .3, sail2=C['apr'])

RIS = dict(duo=lambda: kort(2), quad=lambda: kort(4), karta=karta, korzina=korzina, moneta=moneta, kalendar=kalendar, chasy=chasy)
BGS = dict(duo='#C9E4E2', quad=C['peach'], karta=C['sand'], korzina=C['tl'], moneta=C['td'], kalendar=C['tl'], chasy=C['apr'], beach=C['peach'], lesson=C['tl'], kids='#C9E4E2', rules=C['apr'], racket=C['tl'], roof='#C9E4E2', cup=C['coral'], sails=C['peach'], solo=C['tl'], tennis=C['apr'], what=C['tl'])
def pic(n):
    """большая марка между ответами"""
    if n[0] == 'm' and n[1:].isdigit(): return re.sub(r'viewBox="[^"]*"', 'viewBox="0 6 240 188"', MIN[int(n[1:])])
    if n[0] == 's' and n[1:].isdigit():
        i = int(n[1:]); return f'<svg viewBox="0 20 140 118" preserveAspectRatio="xMidYMid slice" style="background:{S[i][1]}" aria-hidden="true">{S[i][2]}</svg>'
    e = f'<path d="M-90 300H600V500H-90Z" fill="{C["sea"]}"/>' + waves(0, 480, 312, 420, C['tl'], 5, 12, .8) if n in ('sails', 'beach') else ''
    return f'<svg viewBox="0 0 480 400" preserveAspectRatio="xMidYMid slice" style="background:{BGS[n]}" aria-hidden="true">{e}{scene(n)}</svg>'
