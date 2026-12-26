"""Правки «Открытки» после проверки глазами новичка (Hub 26.12, файл pravki-novichka.md; тексты Hub 08:24 и 08:33).
Порядок столбцов как в tr.py: en tr ru de es fr uk pl. Столбец tr на этой странице не показывается (турецкая — макет 57),
но заполнен, чтобы r() не падал и смысл был тот же."""
from tr import r

N=dict(
# 1. Первый экран
lead=r('Padel: two against two on a small glass-walled court. Where to play, with whom and what it costs, even if you came alone.',
 'Padel: küçük, cam duvarlı bir kortta ikiye iki. Nerede, kiminle oynanır ve kaça, tek gelsen bile.',
 'Падел: ракетка, двое на двое, небольшой корт со стеклянными стенами. Где играть, с кем и сколько стоит, даже если вы приехали один.',
 'Padel: zwei gegen zwei auf einem kleinen Platz mit Glaswänden. Wo, mit wem und zu welchem Preis, auch wenn Sie allein angereist sind.',
 'Pádel: dos contra dos en una pista pequeña con paredes de cristal. Dónde jugar, con quién y cuánto cuesta, aunque hayas venido solo.',
 'Le padel : deux contre deux sur un petit terrain aux parois vitrées. Où jouer, avec qui et à quel prix, même si vous êtes venu seul.',
 'Падел: ракетка, двоє на двоє, невеликий корт зі скляними стінами. Де грати, з ким і скільки коштує, навіть якщо ви приїхали самі.',
 'Padel: dwóch na dwóch na małym korcie ze szklanymi ścianami. Gdzie grać, z kim i ile to kosztuje, nawet jeśli przyjechałeś sam.'),
nxt=r('Next game for all levels','Her seviyeye açık sıradaki oyun','Ближайшая игра для любого уровня','Nächstes Spiel für alle Niveaus',
 'Próximo partido para todos los niveles','Prochaine partie tous niveaux','Найближча гра для будь-якого рівня','Najbliższa gra dla każdego poziomu'),
j_p=r('Book a court','Kort ayırt','Снять корт','Platz buchen','Reservar pista','Réserver','Бронь корту','Rezerwacja'),
j_u=r('First lesson','İlk ders','Первый урок','Erste Stunde','Primera clase','Premier cours','Перший урок','Pierwsza lekcja'),
j_o=r('I’m on my own','Tek başımayım','Я один','Ich bin allein','Vengo solo','Je suis seul','Я сам','Jestem sam'),
# 2. Турниры
tp=r('All games are at V7 Padel Antalya, Konyaaltı. Entry is priced separately from court hire: see the sign-up page on racket.id. Sign up on racket.id, questions on WhatsApp.',
 'Tüm oyunlar Konyaaltı’nda, V7 Padel Antalya’da. Katılım ücreti kort fiyatından ayrıdır, racket.id kayıt sayfasında yazar. Kayıt racket.id’de, sorular WhatsApp’ta.',
 'Все игры проходят в V7 Padel Antalya, Коньяалты. Участие стоит отдельно от корта: цена на странице записи racket.id. Запись в racket.id, вопросы в WhatsApp.',
 'Alle Spiele finden bei V7 Padel Antalya in Konyaaltı statt. Die Teilnahme kostet extra, nicht im Platzpreis: Der Preis steht auf der Anmeldeseite von racket.id. Anmeldung über racket.id, Fragen per WhatsApp.',
 'Todos los partidos son en V7 Padel Antalya, Konyaaltı. La inscripción se paga aparte de la pista: el precio está en la página de inscripción de racket.id. Inscripción en racket.id, dudas por WhatsApp.',
 'Toutes les parties ont lieu chez V7 Padel Antalya, à Konyaaltı. La participation se paie à part du terrain : le prix figure sur la page d’inscription racket.id. Inscription sur racket.id, questions sur WhatsApp.',
 'Усі ігри проходять у V7 Padel Antalya, Коньяалти. Участь оплачується окремо від корту: ціна на сторінці запису racket.id. Запис у racket.id, питання у WhatsApp.',
 'Wszystkie gry odbywają się w V7 Padel Antalya w Konyaaltı. Udział płaci się osobno, poza ceną kortu: cena jest na stronie zapisów racket.id. Zapisy w racket.id, pytania na WhatsAppie.'),
more=r('Full schedule','Tüm program','Всё расписание','Ganzer Plan','Todo el calendario','Tout le programme','Увесь розклад','Cały plan'),
# 3. Строка правила под названием турнира
r_mex=r('all levels, partners rotate, fine to come alone','her seviye, eşler değişir, tek gelebilirsin','любой уровень, партнёры меняются, можно одному',
 'alle Niveaus, Partner wechseln, auch allein','todos los niveles, cambias de pareja, puedes venir solo','tous niveaux, partenaires qui tournent, on peut venir seul',
 'будь-який рівень, партнери змінюються, можна самому','każdy poziom, partnerzy się zmieniają, można przyjść samemu'),
r_all=r('all levels','her seviyeye açık','любой уровень','alle Niveaus','todos los niveles','tous niveaux','будь-який рівень','każdy poziom'),
r_rk1=r('racket.id rating up to 1100','racket.id puanı 1100’e kadar','рейтинг racket.id до 1100','racket.id-Rating bis 1100','ranking racket.id hasta 1100','classement racket.id jusqu’à 1100','рейтинг racket.id до 1100','ranking racket.id do 1100'),
r_rk2=r('racket.id rating 1100 and up','racket.id puanı 1100 ve üstü','рейтинг racket.id от 1100','racket.id-Rating ab 1100','ranking racket.id desde 1100','classement racket.id dès 1100','рейтинг racket.id від 1100','ranking racket.id od 1100'),
r_pair=r('fixed pairs; no partner? Message us first','sabit çiftler; eşin yoksa önce bize yaz','постоянными парами; нет пары, сначала напишите нам',
 'feste Paare; ohne Partner? Schreiben Sie uns vorher','parejas fijas; ¿sin pareja? Escríbenos antes','paires fixes ; pas de partenaire ? Écrivez-nous d’abord',
 'постійними парами; немає пари, спершу напишіть нам','stałe pary; nie masz partnera? Najpierw napisz do nas'),
r_lady=r('women’s game','kadınlar için','женская игра','Spiel für Frauen','partido femenino','partie féminine','жіноча гра','gra kobieca'),
# 4. Адрес
map_l=r('Open in Google Maps','Yol tarifi al','Открыть на карте','In Google Maps öffnen','Abrir en Google Maps','Ouvrir dans Google Maps','Відкрити на карті','Otwórz w Mapach Google'),
kon=r('Konyaaltı','Konyaaltı','Коньяалты','Konyaaltı','Konyaaltı','Konyaaltı','Коньяалти','Konyaaltı'),
# 5. Кто ведёт гид
sub=r('padel guide by V7 Padel','V7 Padel’in şehir rehberi','гид клуба V7 Padel','Padel-Guide von V7 Padel','guía de pádel de V7 Padel','guide padel de V7 Padel','гід клубу V7 Padel','przewodnik klubu V7 Padel'),
disc=r('This guide is run by V7 Padel Antalya, one of the clubs on the map. This is the club’s promotional material.',
 'Bu rehberi, burada anlatılan kulüplerden biri olan V7 Padel Antalya hazırlıyor. Bu, kulübün tanıtım içeriğidir.',
 'Гид ведёт V7 Padel Antalya, один из клубов на карте. Это рекламный материал клуба.',
 'Diesen Guide betreibt V7 Padel Antalya, einer der Clubs auf der Karte. Dies ist Werbematerial des Clubs.',
 'Esta guía la hace V7 Padel Antalya, uno de los clubes del mapa. Es material publicitario del club.',
 'Ce guide est tenu par V7 Padel Antalya, l’un des clubs de la carte. C’est un support publicitaire du club.',
 'Гід веде V7 Padel Antalya, один із клубів на карті. Це рекламний матеріал клубу.',
 'Przewodnik prowadzi V7 Padel Antalya, jeden z klubów na mapie. To materiał reklamowy klubu.'),
# 6. Цена корта
pst1=r('court at V7, 60 minutes','V7’de kort, 60 dakika','корт в V7 на 60 минут','Platz bei V7, 60 Minuten','pista en V7, 60 minutos','terrain chez V7, 60 minutes','корт у V7 на 60 хвилин','kort w V7, 60 minut'),
pn=r('This is the court price at V7 Padel Antalya, split between four. Rackets and balls can be rented at the club. Please cancel at least 24 hours ahead.',
 'Bu, V7 Padel Antalya’nın kort fiyatı; dörde bölünür. Raket ve top kulüpte kiralanır. İptal için en az 24 saat önce haber ver.',
 'Это цена корта в V7 Padel Antalya, она делится на четверых. Ракетки и мячи можно взять напрокат в клубе. Бронь отменяйте не позже чем за 24 часа.',
 'Das ist der Platzpreis bei V7 Padel Antalya, geteilt durch vier. Schläger und Bälle kann man im Club leihen. Bitte mindestens 24 Stunden vorher stornieren.',
 'Es el precio de la pista en V7 Padel Antalya, a dividir entre cuatro. Palas y pelotas se alquilan en el club. Cancela con al menos 24 horas de antelación.',
 'C’est le prix du terrain chez V7 Padel Antalya, à diviser par quatre. Raquettes et balles se louent au club. Annulez au moins 24 heures à l’avance.',
 'Це ціна корту у V7 Padel Antalya, вона ділиться на чотирьох. Ракетки й м’ячі можна взяти напрокат у клубі. Скасовуйте бронь не пізніше ніж за 24 години.',
 'To cena kortu w V7 Padel Antalya, dzielona na cztery osoby. Rakiety i piłki można wypożyczyć w klubie. Rezerwację odwołaj najpóźniej 24 godziny wcześniej.'),
w4=r('Hello! I’d like to book a court at V7 Padel Antalya. Length: {t}. Day and time: ',
 'Merhaba! V7 Padel Antalya’da kort ayırtmak istiyorum. Süre: {t}. Gün ve saat: ',
 'Здравствуйте! Хочу забронировать корт в V7 Padel Antalya. Время игры: {t}. День и час: ',
 'Hallo! Ich möchte einen Platz bei V7 Padel Antalya buchen. Dauer: {t}. Tag und Uhrzeit: ',
 '¡Hola! Quiero reservar una pista en V7 Padel Antalya. Duración: {t}. Día y hora: ',
 'Bonjour ! Je voudrais réserver un terrain chez V7 Padel Antalya. Durée : {t}. Jour et heure : ',
 'Вітаю! Хочу забронювати корт у V7 Padel Antalya. Тривалість: {t}. День і година: ',
 'Dzień dobry! Chcę zarezerwować kort w V7 Padel Antalya. Czas gry: {t}. Dzień i godzina: '),
# Подписи к новым кадрам без крупных лиц (Hub 26.12 08:22)
a_s1=r('Two women play on an open-air court','Açık kortta oynayan iki kadın','Две девушки играют на открытом корте','Zwei Frauen spielen auf einem Freiluftplatz','Dos chicas juegan en una pista al aire libre','Deux femmes jouent sur un terrain en plein air','Дві дівчини грають на відкритому корті','Dwie dziewczyny grają na otwartym korcie'),
a_s2=r('A player reaches for the ball by the glass wall','Cam duvarın önünde topa uzanan bir oyuncu','Игрок у стеклянной стенки тянется к мячу','Eine Spielerin streckt sich an der Glaswand nach dem Ball','Una jugadora llega a la bola junto a la pared de cristal','Une joueuse va chercher la balle près de la vitre','Гравчиня біля скляної стінки тягнеться до м’яча','Zawodniczka sięga po piłkę przy szklanej ścianie'),
a_s3=r('A woman in white hits the ball on an open-air court','Açık kortta topa vuran beyazlı bir kadın','Девушка в белом бьёт по мячу на открытом корте','Eine Frau in Weiß schlägt den Ball auf dem Freiluftplatz','Una chica de blanco golpea la bola en la pista exterior','Une femme en blanc frappe la balle sur le terrain extérieur','Дівчина в білому б’є по м’ячу на відкритому корті','Dziewczyna w bieli odbija piłkę na otwartym korcie'),
a_t2=r('A man hits the ball on a court under an awning','Tente altındaki kortta topa vuran bir adam','Мужчина бьёт по мячу на корте под навесом','Ein Mann schlägt den Ball auf einem überdachten Platz','Un hombre golpea la bola en una pista bajo toldo','Un homme frappe la balle sur un terrain abrité','Чоловік б’є по м’ячу на корті під навісом','Mężczyzna odbija piłkę na zadaszonym korcie'),
a_t3=r('A player hits an overhead under the roof','Çatı altında smaç vuran bir oyuncu','Игрок бьёт над головой под крышей','Ein Spieler schlägt einen Überkopfball unter dem Dach','Un jugador remata bajo el techo','Un joueur smashe sous le toit','Гравець б’є над головою під дахом','Zawodnik uderza smecza pod dachem'),
a_sky=r('Two women on the open-air court under the sky','Gökyüzü altında açık kortta iki kadın','Две девушки на открытом корте под небом','Zwei Frauen auf dem Freiluftplatz unter freiem Himmel','Dos chicas en la pista exterior bajo el cielo','Deux femmes sur le terrain en plein air','Дві дівчини на відкритому корті під небом','Dwie dziewczyny na otwartym korcie pod niebem'),
a_l1=r('A hand takes a ball from the basket','Sepetten top alan bir el','Рука берёт мяч из корзины','Eine Hand nimmt einen Ball aus dem Korb','Una mano coge una bola de la cesta','Une main prend une balle dans le panier','Рука бере м’яч із кошика','Ręka bierze piłkę z kosza'),
a_l2=r('A player hits the ball in evening light','Akşam ışığında topa vuran bir oyuncu','Игрок бьёт по мячу при вечернем свете','Ein Spieler schlägt den Ball im Abendlicht','Un jugador golpea la bola con luz de tarde','Un joueur frappe la balle à la lumière du soir','Гравець б’є по м’ячу у вечірньому світлі','Zawodnik odbija piłkę w wieczornym świetle'),
c_co=r('balls ready','toplar hazır','мячи готовы','Bälle bereit','bolas listas','balles prêtes','м’ячі готові','piłki gotowe'),
)
# 9. Имена языков для чтения с экрана
LN=dict(en='English',tr='Türkçe',ru='Русский',de='Deutsch',es='Español',fr='Français',uk='Українська',pl='Polski')

def apply(T):
    T['nxt_any']=dict(T['nxt'])                     # запасной билет: ближайшая игра с местами
    for k,v in N.items(): T[k]=v
    T['v7']={l:s.split('. ')[0]+'.' for l,s in T['v7'].items()}   # 4: фраза о ракетках — только в разделе цены
    T['g5']=dict(T['g5'],tr='Üstü kapalı kortlar')  # Hub 08:22
    return T
