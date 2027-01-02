"""Шесть переделок по оценке новичков (Hub 26.12 09:40, файл ocenka-1-10.md).
Порядок столбцов как в tr.py: en tr ru de es fr uk pl.
Коды в сообщениях WhatsApp — те же, что на нынешнем гиде (wazzup_intake ловит [КОД], канон CMO/config/intake-phrases.json):
HUB-GUIDE общий, HUB-KORT корт, HUB-DERS урок, HUB-TURNUVA турниры, HUB-GUIDE-SARISU — кнопка об открытии Сарысу
(CMO 30.12: приёмник знает код, источник hub_guide_sarisu, клуб v7-antalya-2; Hub 08:08, 7b4ac5). Новых служб нет."""
from tr import r

MP='https://v7padel-tur.matchpoint.com.es/Booking/Grid.aspx'
GRV='https://www.google.com/maps/place/?q=place_id:ChIJU1L3fHCTwxQR-gNscCuNfOg'  # карточка V7 в Google (тот же place_id, что у сторожа отзывов)
CODES=dict(w0='HUB-GUIDE',w1='HUB-GUIDE',w2='HUB-DERS',w3='HUB-KORT',w4='HUB-KORT',w5='HUB-DERS',w6='HUB-GUIDE-SARISU')

N=dict(
# 1. первый экран: одна фраза о паделе, цена ровной строкой
l1=r('Padel: two against two on a small glass-walled court.',
 'Padel: camla çevrili küçük bir kortta ikiye iki oynanan raket sporu.',
 'Падел: двое на двое на небольшом корте со стеклянными стенами.',
 'Padel: zwei gegen zwei auf einem kleinen Platz mit Glaswänden.',
 'Pádel: dos contra dos en una pista pequeña con paredes de cristal.',
 'Le padel\xa0: deux contre deux sur un petit terrain aux murs de verre.',
 'Падел: двоє на двоє на невеликому корті зі скляними стінами.',
 'Padel: dwóch na dwóch na małym korcie ze szklanymi ścianami.'),
pq=r('per person, 60 minutes, four players','kişi başı · V7’de kort, 60 dakika, dört kişi','с человека, 60 минут, вчетвером','pro Person, 60 Minuten, zu viert','por persona, 60 minutos, cuatro jugadores','par personne, 60 minutes, à quatre','з людини, 60 хвилин, учотирьох','od osoby, 60 minut, we czwórkę'),
j_4=r('Four of us','Dört kişiyiz','Нас четверо','Wir sind zu viert','Somos cuatro','Nous sommes quatre','Нас четверо','Jest nas czworo'),
# 2. падел за минуту
mh=r('Never played?','Hiç oynamadın mı?','Ни разу не играли?','Noch nie gespielt?','¿Nunca has jugado?','Jamais joué\xa0?','Жодного разу не грали?','Pierwszy raz?'),
ms=r('Padel in a minute','Padel, bir dakikada','Падел за минуту','Padel in einer Minute','El pádel en un minuto','Le padel en une minute','Падел за хвилину','Padel w minutę'),
m1=r('Two against two','İkiye iki','Двое на двое','Zwei gegen zwei','Dos contra dos','Deux contre deux','Двоє на двоє','Dwóch na dwóch'),
m1p=r('Four players, one net. The court is smaller than a tennis court, with glass and mesh around it.',
 'Dört kişi, bir file. Kort tenis kortundan küçük, etrafı cam ve tel.',
 'Четыре игрока, одна сетка. Корт меньше теннисного, вокруг стекло и сетка.',
 'Vier Spieler, ein Netz. Der Platz ist kleiner als ein Tennisplatz, rundum Glas und Gitter.',
 'Cuatro jugadores, una red. La pista es más pequeña que la de tenis, rodeada de cristal y malla.',
 'Quatre joueurs, un filet. Le terrain est plus petit qu’un court de tennis, entouré de verre et de grillage.',
 'Четверо гравців, одна сітка. Корт менший за тенісний, довкола скло й сітка.',
 'Czterech graczy, jedna siatka. Kort jest mniejszy niż tenisowy, dookoła szkło i metalowe ogrodzenie.'),
m2=r('The glass is in play','Cam da oyunda','Стекло в игре','Das Glas spielt mit','El cristal también juega','La vitre est en jeu','Скло в грі','Szyba też gra'),
m2p=r('The ball may hit the ground and then the glass. Hit it before it bounces twice.',
 'Top önce yere, sonra cama çarpabilir. İkinci kez yere düşmeden vur.',
 'Мяч может удариться о пол, потом о стекло. Отбейте, пока он не упал второй раз.',
 'Der Ball darf erst den Boden, dann das Glas treffen. Schlagen Sie, bevor er zweimal aufspringt.',
 'La bola puede botar en el suelo y luego tocar el cristal. Golpéala antes del segundo bote.',
 'La balle peut toucher le sol puis la vitre. Frappez avant le deuxième rebond.',
 'М’яч може вдаритися об підлогу, потім об скло. Відбийте, поки він не впав удруге.',
 'Piłka może odbić się od ziemi, a potem od szyby. Uderz, zanim odbije się drugi raz.'),
m3=r('Serve underarm','Servis alttan','Подача снизу','Aufschlag von unten','Saque por abajo','Service à la cuillère','Подача знизу','Serwis od dołu'),
m3p=r('Bounce the ball and hit it at waist height or lower. Scoring is as in tennis.',
 'Topu yere sektir, bel hizasında ya da daha aşağıda vur. Sayılar tenisteki gibi.',
 'Ударьте мячом о пол и подайте на уровне пояса или ниже. Счёт как в теннисе.',
 'Ball aufprallen lassen, auf Hüfthöhe oder tiefer schlagen. Gezählt wird wie im Tennis.',
 'Bota la bola y golpéala a la altura de la cintura o más abajo. Se puntúa como en el tenis.',
 'Faites rebondir la balle et frappez à hauteur de taille ou plus bas. On compte comme au tennis.',
 'Ударте м’ячем об підлогу й подайте на рівні пояса або нижче. Рахунок як у тенісі.',
 'Odbij piłkę od ziemi i uderz na wysokości pasa lub niżej. Punktacja jak w tenisie.'),
m4=r('Come empty-handed','Eli boş gel','Приходите налегке','Ohne Ausrüstung kommen','Ven con las manos vacías','Venez les mains vides','Приходьте без спорядження','Przyjdź z pustymi rękami'),
m4p=r('Rackets and balls are included in a lesson and can be rented for a game. Just wear sports shoes.',
 'Derste raket ve top ücrete dahil, oyun için kiralanır. Spor ayakkabını giy, gel.',
 'На уроке ракетки и мячи входят в цену, для игры их можно взять напрокат. Нужна только спортивная обувь.',
 'Beim Training sind Schläger und Bälle inklusive, zum Spielen kann man sie leihen. Nur Sportschuhe mitbringen.',
 'En la clase, palas y pelotas van incluidas; para jugar, se alquilan. Solo trae calzado deportivo.',
 'Raquettes et balles sont comprises dans le cours\xa0; pour jouer, elles se louent. Prévoyez juste des chaussures de sport.',
 'На уроці ракетки й м’ячі входять у ціну, для гри їх можна взяти напрокат. Потрібне лише спортивне взуття.',
 'Na lekcji rakiety i piłki są w cenie, do gry możesz je wypożyczyć. Wystarczą buty sportowe.'),
mb=r('Plan my first lesson','İlk dersini planla','Записаться на первый урок','Erste Stunde planen','Reservar mi primera clase','Planifier mon premier cours','Записатися на перший урок','Zaplanuj pierwszą lekcję'),
# predvypusk 26.12 п.131: в реестре только tr и en (trial_lesson.coach_languages); остальные — после ответа клуба
mc=r('Coaches speak English and Turkish. Need another language? Ask us on WhatsApp.',
 'Antrenörler Türkçe ve İngilizce konuşur. Başka bir dil mi lazım? WhatsApp’tan sor.',
 'Тренеры говорят по-английски и по-турецки. Нужен другой язык? Спросите в WhatsApp.',
 'Die Trainer sprechen Englisch und Türkisch. Eine andere Sprache? Fragen Sie uns per WhatsApp.',
 'Los entrenadores hablan inglés y turco. ¿Otro idioma? Pregúntanos por WhatsApp.',
 'Les coachs parlent anglais et turc. Une autre langue\xa0? Demandez-nous sur WhatsApp.',
 'Тренери говорять англійською й турецькою. Потрібна інша мова? Запитайте у WhatsApp.',
 'Trenerzy mówią po angielsku i turecku. Potrzebny inny język? Zapytaj na WhatsAppie.'),
y0=r('Coach who speaks English','İngilizce konuşan antrenör','Тренер на английском','Englischsprachiger Trainer','Entrenador que habla inglés','Coach anglophone','Тренер англійською','Trener mówiący po angielsku'),
y1=r('How to book a court','Kort nasıl ayırtılır','Как забронировать корт','So buchen Sie einen Platz','Cómo reservar pista','Comment réserver un terrain','Як забронювати корт','Jak zarezerwować kort'),
y2=r('Padel for visitors','Turistler için padel','Падел для приезжих','Padel für Urlauber','Pádel para visitantes','Le padel pour les visiteurs','Падел для туристів','Padel dla przyjezdnych'),
y3=r('Sarısu','Sarısu','Сарысу','Sarısu','Sarısu','Sarısu','Сарису','Sarısu'),
# 3. игры
more=r('All games this week','Bu haftanın tüm oyunları','Все игры недели','Alle Spiele der Woche','Todos los partidos de la semana','Toutes les parties de la semaine','Усі ігри тижня','Wszystkie gry tygodnia'),
tf=r('Never played? Start with a trial lesson or a beginners’ tournament.',
 'Hiç oynamadın mı? Deneme dersiyle ya da yeni başlayanlar turnuvasıyla başla.',
 'Ни разу не играли? Начните с пробного занятия или турнира для новичков.',
 'Noch nie gespielt? Beginnen Sie mit einer Probestunde oder einem Anfängerturnier.',
 '¿Nunca has jugado? Empieza con una clase de prueba o un torneo para principiantes.',
 'Jamais joué\xa0? Commencez par un cours d’essai ou un tournoi débutants.',
 'Жодного разу не грали? Почніть із пробного заняття або турніру для новачків.',
 'Pierwszy raz? Zacznij od lekcji próbnej albo turnieju dla początkujących.'),
gm=r('All levels, partners rotate, fine to come alone','Her seviyeye açık, partnerler değişir, tek gelebilirsin','Все уровни, партнёры меняются, можно одному','Alle Niveaus, wechselnde Partner, gern auch allein','Todos los niveles, se cambia de pareja, puedes venir solo','Tous niveaux, partenaires tournants, on peut venir seul','Усі рівні, партнери змінюються, можна самому','Wszystkie poziomy, partnerzy się zmieniają, można przyjść samemu'),
ga=r('All levels','Her seviyeye açık','Все уровни','Alle Niveaus','Todos los niveles','Tous niveaux','Усі рівні','Wszystkie poziomy'),
lq=r('With a coach it’s a lesson: court, rackets and balls are included. We’ll tell you the price on WhatsApp.','Antrenörle gelirseniz bu bir derstir: kort, raket ve toplar dahildir. Fiyatı WhatsApp’tan söyleriz.','С тренером это уже урок: корт, ракетки и мячи входят в его цену. Цену скажем в WhatsApp.','Mit Trainer ist es eine Trainingsstunde: Platz, Schläger und Bälle sind enthalten. Den Preis nennen wir per WhatsApp.','Con entrenador es una clase: pista, palas y pelotas incluidas. Te decimos el precio por WhatsApp.','Avec un coach, c’est un cours : terrain, raquettes et balles compris. On vous donne le prix sur WhatsApp.','З тренером це вже урок: корт, ракетки й м’ячі входять у його ціну. Ціну скажемо у WhatsApp.','Z trenerem to już lekcja: kort, rakiety i piłki są w cenie. Cenę podamy na WhatsAppie.'),  # predvypusk п.130
lqx=r('Coach for 60 minutes: {x} ₺.','Antrenör, 60 dakika: {x} ₺.','Тренер на 60 минут: {x} ₺.','Trainer für 60 Minuten: {x} ₺.','Entrenador 60 minutos: {x} ₺.','Coach pour 60 minutes : {x} ₺.','Тренер на 60 хвилин: {x} ₺.','Trener na 60 minut: {x} ₺.'),
tf0=r('Never played? Start with a trial lesson.','Hiç oynamadın mı? Deneme dersiyle başla.','Ни разу не играли? Начните с пробного занятия.','Noch nie gespielt? Beginnen Sie mit einer Probestunde.','¿Nunca has jugado? Empieza con una clase de prueba.','Jamais joué\xa0? Commencez par un cours d’essai.','Жодного разу не грали? Почніть із пробного заняття.','Pierwszy raz? Zacznij od lekcji próbnej.'),
rv=r('Google reviews','Google yorumları','Отзывы в Google','Google-Bewertungen','Reseñas en Google','Avis Google','Відгуки в Google','Opinie w Google'),
ppl=r('3 outdoor courts.','3 açık kort.','3 открытых корта.','3 Plätze im Freien.','3 pistas al aire libre.','3 terrains en plein air.','3 відкриті корти.','3 korty odkryte.'),
ppe=r('4 courts.','4 kort.','4 корта.','4 Plätze.','4 pistas.','4 terrains.','4 корти.','4 korty.'),
kep=r('Kepez','Kepez','Кепез','Kepez','Kepez','Kepez','Кепез','Kepez'),
# Hub 26.12 10:48: вечерние кадры той группы сняты — подписи под дневные кадры
c_ev=r('ready for the next ball','sıradaki top','жду следующий мяч','bereit für den nächsten Ball','lista para la siguiente','prête pour la suivante','чекаю наступний м’яч','czekam na następną piłkę'),
a_f2=r('A woman on a blue court gets ready to hit, seen from behind','Mavi kortta vuruşa hazırlanan bir kadın, arkadan','Девушка на синем корте готовится к удару, со спины','Eine Frau auf blauem Platz holt zum Schlag aus, von hinten','Una mujer se prepara para golpear en pista azul, de espaldas','Une femme s’apprête à frapper sur un terrain bleu, de dos','Дівчина на синьому корті готується до удару, зі спини','Kobieta na niebieskim korcie szykuje się do uderzenia, od tyłu'),
a_l2=r('A woman in white serves on an outdoor court','Açık kortta servis atan beyazlı bir kadın','Девушка в белом подаёт на открытом корте','Eine Frau in Weiß schlägt auf einem Außenplatz auf','Una mujer de blanco saca en una pista exterior','Une femme en blanc sert sur un terrain extérieur','Дівчина в білому подає на відкритому корті','Kobieta w bieli serwuje na odkrytym korcie'),
# 6. нас четверо
qh=r('There are four of us and none of us has played before','Dört kişiyiz, hiçbirimiz daha önce oynamadı','Нас четверо, никто не играл','Wir sind zu viert und haben noch nie gespielt','Somos cuatro y ninguno ha jugado nunca','Nous sommes quatre, aucun n’a jamais joué','Нас четверо, ніхто не грав','Jest nas czworo, nikt nie grał'),
qp=r('Book a court for the four of you and, if you like, a coach for the first time. Say whether you need rackets.',
 'Dört kişilik kort ayırt, istersen ilk sefer için antrenör de. Raket lazımsa yaz.',
 'Забронируйте корт на четверых и, если хотите, возьмите тренера на первый раз. Напишите, нужны ли ракетки.',
 'Buchen Sie einen Platz für vier und auf Wunsch einen Trainer fürs erste Mal. Schreiben Sie, ob Sie Schläger brauchen.',
 'Reserva una pista para los cuatro y, si queréis, un entrenador para la primera vez. Dinos si necesitáis palas.',
 'Réservez un terrain pour quatre et, si vous voulez, un coach pour la première fois. Dites si vous avez besoin de raquettes.',
 'Візьміть корт на чотирьох і, якщо хочете, тренера на перший раз. Напишіть, чи потрібні ракетки.',
 'Zarezerwuj kort dla czworga i, jeśli chcesz, trenera na pierwszy raz. Napisz, czy potrzebujecie rakiet.'),
w4=r('Hello! We’d like to book a court at V7 Padel Antalya. [HUB-KORT] Length: {t}. Day and time: . How many of us: . Rackets needed: yes/no. Coach for the first time: yes/no.',
 'Merhaba! V7 Padel Antalya’da kort ayırtmak istiyoruz. [HUB-KORT] Süre: {t}. Gün ve saat: . Kaç kişiyiz: . Raket lazım mı: evet/hayır. İlk sefer için antrenör: evet/hayır.',
 'Здравствуйте! Хотим забронировать корт в V7 Padel Antalya. [HUB-KORT] Время игры: {t}. День и час: . Сколько нас: . Нужны ракетки: да/нет. Тренер на первый раз: да/нет.',
 'Hallo! Wir möchten einen Platz bei V7 Padel Antalya buchen. [HUB-KORT] Dauer: {t}. Tag und Uhrzeit: . Wie viele wir sind: . Schläger nötig: ja/nein. Trainer fürs erste Mal: ja/nein.',
 '¡Hola! Queremos reservar una pista en V7 Padel Antalya. [HUB-KORT] Duración: {t}. Día y hora: . Cuántos somos: . Necesitamos palas: sí/no. Entrenador la primera vez: sí/no.',
 'Bonjour\xa0! Nous voudrions réserver un terrain chez V7 Padel Antalya. [HUB-KORT] Durée\xa0: {t}. Jour et heure\xa0: . Nombre de joueurs\xa0: . Raquettes\xa0: oui/non. Coach pour la première fois\xa0: oui/non.',
 'Вітаю! Хочемо забронювати корт у V7 Padel Antalya. [HUB-KORT] Час гри: {t}. День і година: . Скільки нас: . Потрібні ракетки: так/ні. Тренер на перший раз: так/ні.',
 'Dzień dobry! Chcemy zarezerwować kort w V7 Padel Antalya. [HUB-KORT] Czas gry: {t}. Dzień i godzina: . Ile nas jest: . Potrzebne rakiety: tak/nie. Trener na pierwszy raz: tak/nie.'),
w5=r('Hello! I’ve never played padel and would like a first lesson. [HUB-DERS] Day and time: . My language: ',
 'Merhaba! Hiç padel oynamadım, ilk dersimi ayarlamak istiyorum. [HUB-DERS] Gün ve saat: ',
 'Здравствуйте! Я ни разу не играл(а) в падел, хочу первый урок. [HUB-DERS] День и время: . Удобный язык: ',
 'Hallo! Ich habe noch nie Padel gespielt und möchte eine erste Stunde. [HUB-DERS] Tag und Uhrzeit: . Meine Sprache: ',
 '¡Hola! Nunca he jugado al pádel y quiero una primera clase. [HUB-DERS] Día y hora: . Mi idioma: ',
 'Bonjour\xa0! Je n’ai jamais joué au padel et je voudrais un premier cours. [HUB-DERS] Jour et heure\xa0: . Ma langue\xa0: ',
 'Вітаю! Я жодного разу не грав(ла) у падел, хочу перший урок. [HUB-DERS] День і час: . Зручна мова: ',
 'Dzień dobry! Nie mam doświadczenia w padlu, chcę umówić pierwszą lekcję. [HUB-DERS] Dzień i godzina: . Mój język: '),
mp=r('You can see available times on {mp} without signing in; to book there, you’ll need an account.',
 'Boş saatleri {mp} sayfasında giriş yapmadan görebilirsiniz; oradan ayırtmak için hesap açın.',
 'Свободные часы видны в приложении {mp} без входа; чтобы забронировать там, создайте аккаунт.',
 'Freie Zeiten sehen Sie bei {mp} auch ohne Anmeldung; zum Buchen brauchen Sie dort ein Konto.',
 'Las horas libres se ven en la app {mp} sin iniciar sesión; para reservar allí, crea una cuenta.',
 'Les créneaux libres sont visibles dans l’appli {mp} sans connexion\xa0; pour y réserver, créez un compte.',
 'Вільні години видно в застосунку {mp} без входу; щоб забронювати там, створіть акаунт.',
 'Wolne godziny widać w aplikacji {mp} bez logowania; żeby tam zarezerwować, załóż konto.'),
# кнопка «Свободные часы» контуром рядом с WhatsApp (Hub 11:38, слова CMO 02.01 11:43; ссылка проверена без входа на iPhone 13 в 14:4x)
svb=r('See free times','Boş saatleri gör','Свободные часы','Freie Zeiten','Ver horas libres','Voir les créneaux libres','Вільні години','Wolne godziny'),
svc=r('No login needed to look. To book there, you need to register',
 'Bakmak için üyelik gerekmez, oradan rezervasyon için kayıt gerekir. Site İngilizce',
 'Смотреть можно без входа, для брони там нужна регистрация. Сайт на английском',
 'Ansehen ohne Anmeldung, zum Buchen dort ist eine Registrierung nötig. Seite auf Englisch',
 'Puedes mirar sin iniciar sesión; para reservar allí hay que registrarse. Web en inglés',
 'Consultation sans connexion\xa0; pour réserver sur ce site, il faut s’inscrire. Site en anglais',
 'Дивитися можна без входу, для бронювання там потрібна реєстрація. Сайт англійською',
 'Sprawdzisz bez logowania, do rezerwacji na tej stronie potrzebna jest rejestracja. Strona po angielsku'),
# цена урока: место есть, сумма — из clubs_data.pricing.lesson_60, как цена корта; суммы нет — честное «скажем в WhatsApp»
# predvypusk 26.12 п.128: по реестру (_training_includes) корт, ракетки и мячи входят в цену урока
lpx=r('A 60-minute lesson is {x} ₺, court, rackets and balls included.','60 dakikalık ders {x} ₺; kort, raket ve toplar dahil.','Урок 60 минут стоит {x} ₺, корт, ракетки и мячи входят.','Eine 60-Minuten-Stunde kostet {x} ₺, Platz, Schläger und Bälle inklusive.','Una clase de 60 minutos cuesta {x} ₺, con pista, palas y pelotas incluidas.','Un cours de 60 minutes coûte {x} ₺, terrain, raquettes et balles compris.','Урок 60 хвилин коштує {x} ₺, корт, ракетки й м’ячі входять.','Lekcja 60 minut kosztuje {x} ₺, kort, rakiety i piłki w cenie.'),
# 4: оговорка одной строкой (на первом экране остаётся)
disc=r('Guide by V7 Padel Antalya, one of the clubs on the map. Club advertising.',
 'Rehberi V7 Padel Antalya hazırlıyor. Bu içerik reklam niteliğindedir.',
 'Гид ведёт V7 Padel Antalya, один из клубов на карте. Реклама клуба.',
 'Guide von V7 Padel Antalya, einem der Clubs auf der Karte. Clubwerbung.',
 'Guía de V7 Padel Antalya, uno de los clubes del mapa. Publicidad del club.',
 'Guide de V7 Padel Antalya, l’un des clubs de la carte. Publicité du club.',
 'Гід веде V7 Padel Antalya, один із клубів на карті. Реклама клубу.',
 'Przewodnik V7 Padel Antalya, jednego z klubów na mapie. Reklama klubu.'),
# Arena (Düzağaç): Research 26.12 09:42 — Google «закрыто навсегда»; у Padel Park оставляем Lara и Efeler
ppd=r('Lara, Efeler','Lara, Efeler','Лара, Эфелер','Lara, Efeler','Lara, Efeler','Lara, Efeler','Лара, Ефелер','Lara, Efeler'),
ppp=r('Covered and outdoor courts in two places.','İki noktada üstü kapalı ve açık kortlar.','Корты под крышей и открытые, в двух местах.','Überdachte und offene Plätze an zwei Orten.','Pistas techadas y al aire libre en dos sitios.','Terrains couverts et extérieurs à deux adresses.','Корти під дахом і відкриті, у двох місцях.','Korty zadaszone i odkryte w dwóch miejscach.'),
# V7 Padel Sarısu (Hub 26.12 11:20, 11:26; слово владельца 11:19). Без даты, цены, числа кортов, брони,
# улицы и ссылки на карту: адрес в договоре и в Google расходится. Тексты TR/EN/RU/UK — CMO 11:24, остальные — мои.
# В JSON-LD и llms.txt действующим клубом не называть.
sar_t=r('Opening soon, on the grounds of 4x4 Privé','Yakında açılış, 4x4 Privé alanında','Скоро открытие, на территории 4x4 Privé','Bald Eröffnung, auf dem Gelände von 4x4 Privé','Abre pronto, en el recinto de 4x4 Privé','Ouverture prochaine, dans l’enceinte du 4x4 Privé','Скоро відкриття, на території 4x4 Privé','Wkrótce otwarcie, na terenie 4x4 Privé'),
sar_d=r('V7 Padel’s second club in Antalya is coming soon.','V7 Padel’in Antalya’daki ikinci kulübü çok yakında.','Второй клуб V7 Padel в Анталье скоро откроется.','Der zweite Club von V7 Padel in Antalya eröffnet bald.','El segundo club de V7 Padel en Antalya abrirá pronto.','Le deuxième club de V7 Padel à Antalya ouvre bientôt.','Другий клуб V7 Padel в Анталії скоро відкриється.','Drugi klub V7 Padel w Antalyi wkrótce zostanie otwarty.'),
sar_b=r('Ask about the opening','Açılışı öğren','Узнать об открытии','Nach der Eröffnung fragen','Preguntar por la apertura','Se renseigner sur l’ouverture','Дізнатися про відкриття','Zapytaj o otwarcie'),
sar_m=r('soon','yakında','скоро','bald','pronto','bientôt','скоро','wkrótce'),
w6=r('Hello! I’d like to hear when V7 Padel Sarısu opens.','Merhaba! V7 Padel Sarısu açılınca haber almak istiyorum.','Здравствуйте! Хочу узнать об открытии V7 Padel Sarısu.','Hallo! Ich möchte erfahren, wann V7 Padel Sarısu eröffnet.','¡Hola! Quiero saber cuándo abre V7 Padel Sarısu.','Bonjour ! J’aimerais savoir quand ouvre V7 Padel Sarısu.','Вітаю! Хочу дізнатися про відкриття V7 Padel Sarısu.','Dzień dobry! Chcę wiedzieć, kiedy otwiera się V7 Padel Sarısu.'),

)
YS=['english-speaking-padel-coach-antalya','padel-court-booking-antalya','padel-antalya-tourists','padel-sarisu-antalya']

def code1(s,c):
    import re
    if '['+c+']' in s: return s
    m=re.search(r'[.]\s',s)
    return (s[:m.end()]+'['+c+'] '+s[m.end():]) if m else s.rstrip()+' ['+c+']'

def code(T):
    """[КОД] в каждое сообщение WhatsApp, если его там ещё нет: после первой фразы, до вопросов, которые человек дописывает."""
    import re
    for k,c in CODES.items():
        if k not in T: continue
        for l,s in T[k].items():
            if '['+c+']' in s: continue
            m=re.search(r'[.]\s',s)
            T[k][l]=(s[:m.end()]+'['+c+'] '+s[m.end():]) if m else s.rstrip()+' ['+c+']'

def apply(T,lesson=None):
    for k,v in N.items(): T[k]=v
    T['y0']=dict(T['y0'],ru='Тренеры и языки',uk='Тренери і мови')  # Hub 09:59 п.5
    T.pop('duz',None)  # точка Düzağaç (Arena) снята с карты
    if lesson:
        T['lp']={l:s[:s.rfind('. ')+2]+T['lpx'][l].replace('{x}',str(lesson)) for l,s in T['lp'].items()}  # последняя фраза «цену назовём в WhatsApp» → цена
        T['lq']={l:s.replace('{x}',str(lesson)) for l,s in T['lqx'].items()}
    code(T)
    return T
