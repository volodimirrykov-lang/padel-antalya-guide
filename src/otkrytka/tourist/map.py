from art import *
SKY='#BFE0E2'
def court_ic(x,y,s,kinds,rot=-14):
    """мини-корты сверху: r под крышей, o открытый, p пиклбол"""
    o='';cx=0
    for k in kinds:
        w,h=(26,46) if k!='p' else (18,32)
        col={'r':C['court'],'o':C['court'],'p':C['cop']}[k]
        g=f'<rect x="{cx}" y="{(46-h)/2}" width="{w}" height="{h}" fill="{col}" stroke="{C["cream"]}" stroke-width="2.4"/><path d="M{cx} 23H{cx+w}" stroke="{C["cream"]}" stroke-width="2.4"/>'
        if k=='r': g+=f'<path d="M{cx-2} -2H{cx+w+2}V48H{cx-2}Z" fill="{C["cream"]}" opacity=".5"/><path d="M{cx} 0L{cx+w} 46M{cx+w} 0L{cx} 46" stroke="{C["cream"]}" stroke-width="2.4"/>'
        o+=g;cx+=w+7
    return f'<g transform="translate({x} {y}) scale({s}) skewX({rot})">{o}</g>'
def house(x,y,w,h,c,roof): return f'<path d="M{x} {y}V{y-h}H{x+w}V{y}Z" fill="{c}"/><path d="M{x-3} {y-h}L{x+w/2} {y-h-w*.42:.0f}L{x+w+3} {y-h}Z" fill="{roof}"/><path d="M{x+w*.3:.0f} {y}V{y-h*.5:.0f}h{w*.28:.0f}V{y}Z" fill="{C["wine"]}" opacity=".75"/>'
def temple(x,y,s): return f'<g transform="translate({x} {y}) scale({s})"><path d="M-34 0V-6H34V0ZM-30 -44V-52H30V-44ZM-32 -52L0 -70L32 -52Z" fill="{C["cream"]}"/><path d="M-28 -6V-44h8V-6ZM-12 -6V-44h8V-6ZM4 -6V-44h8V-6ZM20 -6V-44h8V-6Z" fill="{C["cream"]}"/></g>'
def plane(x,y,s,r=-14): return f'<g transform="translate({x} {y}) rotate({r}) scale({s})"><path d="M-40 4Q-30 -6 30 -7Q48 -6 50 0Q48 6 30 7Q-10 9 -40 4Z" fill="{C["cream"]}"/><path d="M8 0L-18 34H-6L24 2ZM6 -4L-10 -24H0L20 -5ZM-34 0L-50 -20H-40L-22 -2Z" fill="{C["brick"]}"/></g>'
def compass(x,y,s): return f'<g transform="translate({x} {y}) scale({s})"><circle r="46" fill="{C["cream"]}"/><circle r="39" fill="none" stroke="{C["td"]}" stroke-width="2"/><path d="M0 -58L11 0L0 58L-11 0Z" fill="{C["td"]}"/><path d="M0 -58L11 0H-11Z" fill="{C["coral"]}"/><path d="M-30 0H30" stroke="{C["td"]}" stroke-width="2"/></g>'
def foam(coast,c,dy,w,op,dash=''): return f'<path d="{coast}" transform="translate(0 {dy})" fill="none" stroke="{c}" stroke-width="{w}" opacity="{op}" stroke-linecap="round" {dash}/>'
TW=lambda x,y,s,w,t,c,k:f'<text x="{x}" y="{y}" data-tx="{k}" font-family="Jost,sans-serif" font-weight="800" font-size="{s}" textLength="{w}" lengthAdjust="spacingAndGlyphs" fill="{c}">{t}</text>'
SC=lambda x,y,s,t,c,k,r=-5:f'<text x="{x}" y="{y}" data-tx="{k}" font-family="Caveat,cursive" font-weight="700" font-size="{s}" fill="{c}" transform="rotate({r} {x} {y})">{t}</text>'
G1,G2,G3='#7FB9A8','#4F9C93','#35908A'
def wide(s1,s2):
    W,H=1440,800
    coast='M96 830C104 760 118 700 166 640C214 584 268 540 340 520C400 505 470 506 540 520C580 528 604 536 628 552C640 566 652 566 664 556C720 566 790 578 860 584C950 590 1010 588 1090 604C1190 622 1290 640 1460 690'
    land=coast+'V380H-20V830Z'
    o=f'<rect width="{W}" height="{H}" fill="{C["peach"]}"/>'+rays(1070,250,1300,C['cream'],26,.55)
    o+=cloud(560,60,.5,C['cream'],.95)+cloud(850,86,.4,C['cream'],.85)+birds(700,104,.6,C['td'])
    o+=ball(1086,238,150,C['coral'],C['cream'],11,'sun')+stip('<circle cx="1086" cy="238" r="150" fill="FILL"/>','brick','dn',.8)
    o+='<g class="tt">'+SC(104,146,116,s1,C['brick'],'h1s')+TW(92,362,284,1256,s2,C['td'],'h1b')+'</g>'
    o+='<g transform="translate(1290 84) rotate(7) scale(1.1)"><path d="M-66 -46H66V46H-66Z" fill="#0b3a42" opacity=".22" transform="translate(5 7)"/><path d="M-66 -46H66V46H-66Z" fill="#FFFDF6" stroke="#FFFDF6" stroke-width="7" stroke-dasharray="0.1 11" stroke-linecap="round"/><path d="M-57 -37H57V37H-57Z" fill="'+C['td']+'"/><text x="0" y="15.5" text-anchor="middle" font-family="Jost,sans-serif" font-weight="800" font-size="43" letter-spacing="0" fill="'+C['apr']+'">2027</text></g>'
    r0=[(560,420),(640,372),(720,396),(800,348),(880,388),(960,356),(1050,392),(1130,350),(1220,384),(1310,344),(1390,380),(1470,360)]
    o+=ridge(r0,450,G1,G2,31)
    r1=[(-40,370),(40,318),(92,342),(168,262),(232,318),(286,290),(352,346),(420,322),(500,378),(590,362),(700,420)]
    o+=ridge(r1,470,G1,G2,4,snow=C['cream'],snowy=306)
    o+=ridge([(-60,430),(20,384),(90,424),(170,372),(260,432),(340,404),(430,452)],500,G3,'#1D7472',22)
    o+=f'<path d="M-20 470H1460V830H-20Z" fill="{C["sea"]}"/>'+waves(80,1440,560,800,C['tl'],31,46,.75)+waves(80,1440,560,800,C['td'],32,26,.4)
    o+=foam(coast,C['tl'],22,30,.45)+foam(coast,C['cream'],9,12,1)
    top='M-20 452Q160 420 330 440Q500 408 640 424Q820 404 980 418Q1180 402 1460 412V690C1290 640 1190 622 1090 604C1010 588 950 590 860 584C790 578 720 566 664 556C652 566 640 566 628 552C604 536 580 528 540 520C470 506 400 505 340 520C268 540 214 584 166 640C118 700 104 760 96 830H-20Z'
    o+=f'<path d="{top}" fill="{C["sand"]}"/>'+stip(f'<path d="{top}" fill="FILL"/>','brick','dn',.3)
    # поля
    for d,c in(('M700 432L820 420L862 452L742 466Z','#E9BD7C'),('M1010 430L1130 420L1180 452L1050 466Z','#EBB06F'),('M1200 470L1330 458L1400 500L1260 520Z','#E9BD7C'),('M940 480L1040 474L1078 506L970 514Z','#DDB06C')): o+=f'<path d="{d}" fill="{c}"/>'
    # западный склон
    sl='M-20 440Q60 396 150 432Q240 410 330 462Q352 486 330 506C268 524 212 566 156 628C108 690 92 760 84 830H-20Z'
    o+=f'<path d="{sl}" fill="{G3}"/>'+stip(f'<path d="{sl}" fill="FILL"/>','ink','dn',.6)
    o+=f'<path d="M-20 520Q60 470 130 520Q160 560 130 620Q90 680 80 760L-20 800Z" fill="#1D7472"/>'
    # дорога
    o+=f'<path class="road" d="M40 800C60 700 110 610 190 556C270 500 380 480 470 486C600 494 700 530 840 548C1000 562 1120 566 1460 652" fill="none" stroke="{C["cream"]}" stroke-width="5" stroke-dasharray="3 13" stroke-linecap="round"/>'
    # Калеичи, водопад Дюден, поле для гольфа, храм
    for a in((588,524,26,24,C['cream'],C['brick']),(612,530,22,34,C['cop'],C['wine']),(566,516,22,18,C['apr'],C['brick']),(640,540,22,22,C['cream'],C['brick'])): o+=house(*a)
    o+=f'<path d="M868 566h26v34q-13 8 -26 0Z" fill="{C["cream"]}"/><path d="M875 568v30M882 568v34M888 568v30" stroke="{C["tl"]}" stroke-width="2.6"/>'
    o+=f'<ellipse cx="1120" cy="586" rx="54" ry="13" fill="{G2}"/><path d="M1120 586V536" stroke="{C["ink"]}" stroke-width="3"/><path d="M1120 536L1146 545L1120 555Z" fill="{C["coral"]}"/>'
    o+=temple(1314,632,.86)
    for x,y,s,a,b in((400,522,.34,C['coral'],C['cream']),(452,520,.3,C['teal'],C['cream']),(500,526,.34,C['cream'],C['cop'])): o+=parasol(x,y,s,a,b)
    pl=lambda x,y,h,l,s,sd:palm(x,y,h,l,s,C['teal'],C['td'],C['brick'],sd)
    o+=pl(354,500,64,8,.36,3)+pl(1018,580,70,-8,.4,4)+pl(1046,584,52,8,.32,5)+pl(1226,620,66,6,.38,6)+pl(1392,656,84,-10,.46,7)
    o+=court_ic(420,462,.62,'rrro')+court_ic(778,522,.56,'oop')
    o+=boat(236,712,.55,sail2=C['apr'],cls='bob')+boat(872,752,.62)+boat(1010,690,.36,sail2=C['cream'],sail=C['apr'])+plane(1190,452,.62)+compass(1384,470,.62)
    return f'<svg class="mw" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{o}</svg>'
def tall(s1,s2):
    W,H=780,940
    coast='M44 980C50 900 62 830 98 770C134 712 176 660 250 646C310 638 352 652 392 668C402 682 414 682 424 672C480 690 540 700 590 716C660 740 720 800 800 860'
    land='C'
    o=f'<rect width="{W}" height="{H}" fill="{C["peach"]}"/>'+rays(566,190,1100,C['cream'],24,.55)
    o+=cloud(560,52,.5,C['cream'],.95)+cloud(716,120,.36,C['cream'],.9)+birds(400,50,.6,C['td'])
    o+=ball(566,204,104,C['coral'],C['cream'],8,'sun')+stip('<circle cx="566" cy="204" r="104" fill="FILL"/>','brick','dn',.8)
    o+='<g class="tt">'+SC(48,124,100,s1,C['brick'],'h1s')+TW(38,300,206,704,s2,C['td'],'h1b')+'</g>'
    o+='<g transform="translate(650 132) rotate(7) scale(1.12)"><path d="M-66 -46H66V46H-66Z" fill="#0b3a42" opacity=".22" transform="translate(5 7)"/><path d="M-66 -46H66V46H-66Z" fill="#FFFDF6" stroke="#FFFDF6" stroke-width="7" stroke-dasharray="0.1 11" stroke-linecap="round"/><path d="M-57 -37H57V37H-57Z" fill="'+C['td']+'"/><text x="0" y="15.5" text-anchor="middle" font-family="Jost,sans-serif" font-weight="800" font-size="43" letter-spacing="0" fill="'+C['apr']+'">2027</text></g>'
    o+=ridge([(330,360),(400,322),(470,344),(540,300),(610,338),(690,304),(800,340)],420,G1,G2,31)
    o+=ridge([(-40,330),(30,276),(78,300),(150,230),(216,290),(268,262),(340,330),(420,310),(500,370)],430,G1,G2,4,snow=C['cream'],snowy=268)
    o+=ridge([(-40,390),(40,340),(110,392),(190,350),(290,410)],470,G3,'#1D7472',22)
    o+=f'<path d="M-20 520H800V960H-20Z" fill="{C["sea"]}"/>'+waves(40,780,700,940,C['tl'],31,30,.75)+waves(40,780,700,940,C['td'],32,16,.4)
    o+=foam(coast,C['tl'],22,30,.45)+foam(coast,C['cream'],9,12,1)
    top='M-20 408Q160 376 330 396Q500 372 800 384V860C720 800 660 740 590 716C540 700 480 690 424 672C414 682 402 682 392 668C352 652 310 638 250 646C176 660 134 712 98 770C62 830 50 900 44 980H-20Z'
    o+=f'<path d="{top}" fill="{C["sand"]}"/>'+stip(f'<path d="{top}" fill="FILL"/>','brick','dn',.3)
    for d,c in(('M560 392L680 386L716 424L590 436Z','#E9BD7C'),('M640 560L780 550V610L690 620Z','#EBB06F')): o+=f'<path d="{d}" fill="{c}"/>'
    sl='M-20 420Q40 380 110 420Q180 470 226 560Q240 620 210 646C160 664 124 706 88 762C52 826 40 900 32 980H-20Z'
    o+=f'<path d="{sl}" fill="{G3}"/>'+stip(f'<path d="{sl}" fill="FILL"/>','ink','dn',.6)
    o+=f'<path d="M-20 560Q40 530 84 590Q100 650 66 730Q30 800 24 940H-20Z" fill="#1D7472"/>'
    o+=f'<path class="road" d="M10 940C20 830 60 730 130 660C190 600 270 606 340 622C440 646 560 660 640 700C700 740 740 780 800 820" fill="none" stroke="{C["cream"]}" stroke-width="5" stroke-dasharray="3 13" stroke-linecap="round"/>'
    for a in((356,652,26,24,C['cream'],C['brick']),(380,658,22,34,C['cop'],C['wine']),(406,664,22,22,C['cream'],C['brick'])): o+=house(*a)
    o+=f'<path d="M520 690h26v34q-13 8 -26 0Z" fill="{C["cream"]}"/><path d="M527 692v30M534 692v34M540 692v30" stroke="{C["tl"]}" stroke-width="2.6"/>'
    o+=temple(742,806,.8)
    pl=lambda x,y,h,l,s,sd:palm(x,y,h,l,s,C['teal'],C['td'],C['brick'],sd)
    o+=pl(236,640,60,6,.36,5)
    o+=parasol(300,650,.36,C['coral'],C['cream'])+court_ic(150,622,.62,'rrro')+court_ic(452,650,.56,'oop')
    o+=boat(170,860,.62,sail2=C['apr'])
    return f'<svg class="mt" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice" aria-hidden="true">{o}</svg>'
if __name__=='__main__':
    open('tmp/m.html','w').write('<base href="../"><style>body{margin:0}.mw{width:1440px;display:block}.mt{width:585px}</style><link href="https://fonts.googleapis.com/css2?family=Caveat:wght@700&family=Jost:wght@500;600;800&display=swap" rel="stylesheet">'+DEFS+wide('Падел в','АНТАЛЬЕ')+tall('Падел в','АНТАЛЬЕ'))
