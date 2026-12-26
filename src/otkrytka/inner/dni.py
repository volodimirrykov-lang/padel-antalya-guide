"""Рисунки марок дней недели (160×210), 0 = понедельник. Верх спокойный: там число."""
from obolochka import C, I, K, Y, ball, birds, boat, glint, palm, parasol, rays, ridge, waves, raketka
TE=C['teal'];O=C['coral'];AP=C['apr'];BR=C['brick'];S=C['sand'];TD=C['td'];MI='#8FCDBF';PE=C['peach'];racket=raketka
sea=lambda y,c,c2,sd,w=160,h=210:f'<path d="M0 {y}H{w}V{h}H0Z" fill="{c}"/>'+waves(0,w,y+6,h,c2,sd,10,.6,.36)
def stamp(i):
    "Марка дня недели, 0 — понедельник. Верх спокойный: там стоит число."
    return [
     f'<rect width="160" height="210" fill="{MI}"/><circle cx="80" cy="142" r="56" fill="{O}"/>'+racket(72,136,26,K,1.75)+ball(126,100,13,Y,I,1.8),
     f'<rect width="160" height="210" fill="{AP}"/><circle cx="104" cy="126" r="36" fill="{O}"/>'+sea(158,TE,K,5)+f'<path d="M0 196Q60 168 160 190V210H0Z" fill="{K}"/>'+palm(66,202,80,16,.6,TD,'#2B7A6B',BR,4),
     f'<rect width="160" height="210" fill="{TD}"/><circle cx="112" cy="104" r="24" fill="{AP}"/>'+ridge([(-10,150),(20,122),(44,142),(80,112),(116,146),(170,124)],156,'#2A7D7C','#156468',3,)+sea(152,TE,MI,9)+boat(72,184,.78),
     f'<rect width="160" height="210" fill="{C["tl"]}"/>'+ridge([(-10,140),(26,100),(58,128),(100,92),(136,126),(170,108)],146,'#CDE3D2',TE,8)+f'<path d="M0 142H160V210H0Z" fill="{C["sea"]}"/><path d="M0 210V178Q70 140 160 150V210Z" fill="{K}"/><path d="M0 210V186Q70 148 160 158V210Z" fill="{S}"/>'+parasol(62,196,.62,O,K)+parasol(118,186,.46,TD,K),
     f'<rect width="160" height="210" fill="{S}"/><path d="M30 96H130V198H30Z" fill="{C["court"]}"/><path d="M30 96H130V198H30ZM80 96V198M30 122H130M30 172H130" stroke="{K}" stroke-width="3.500" fill="none"/><path d="M20 147H140" stroke="{I}" stroke-width="6"/>'+ball(106,110,11,Y,I,1.6)+f'<path d="M105 122Q72 140 58 180" stroke="{Y}" stroke-width="3" stroke-dasharray="1 8" stroke-linecap="round" fill="none"/>',
     f'<rect width="160" height="210" fill="#C9E4E2"/>'+ball(112,112,34,O,K,3)+ridge([(-10,176),(24,122),(52,150),(88,100),(126,154),(170,132)],180,'#5FA79B',TD,11,snow=K,snowy=128)+sea(178,TE,K,2)+f'<path d="M0 196Q80 180 160 198V210H0Z" fill="{S}"/>',
     f'<rect width="160" height="210" fill="{PE}"/>'+rays(80,150,240,AP,20,.7)+ball(80,144,50,O,K,4)+sea(162,TE,K,7)+glint(80,170,206,30,AP,3,6,.9)+birds(34,92,.34,I),
    ][i]
DARK={2}
DARK = {2}
