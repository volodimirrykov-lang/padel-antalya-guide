"""Список падел-кортов Антальи для гида (02.01.2027).

Факты — src/kluby_antalyi.json. Правила показа:
- V7 первым, со звёздочкой и сноской внизу; строка о порядке «сначала наш клуб, остальные — по районам»;
- о других — только нейтральные факты: название, район, адрес, корты, крыша, часы, карта, сайт; без оценок, цен и фото;
- число кортов и часы — только если поле заполнено (иначе «не указано»), не угадывать;
- статус «не ставить» не показываем; отели с кортами — отдельным блоком.
Пока три языка: en, ru, tr (остальные следом) — для прочих языков блок пуст.
"""
import json, re
from html import escape
from pathlib import Path

DATA = json.loads((Path(__file__).resolve().parents[1] / "kluby_antalyi.json").read_text(encoding="utf-8"))
LANGS = ("en", "ru", "tr", "de", "es", "fr", "uk", "pl")
# места, которые не выводим на страницах
SKIP = {"Ali Bey Resort Sorgun",
        "Gloria Golf Resort",
        "Lara Padel Club", "Antalya Padel Club"}   # не выводим на страницах

ZONA = {"Анталья": {"en": "Antalya", "ru": "Анталья", "tr": "Antalya", "de": "Antalya", "es": "Antalya", "fr": "Antalya", "uk": "Анталія", "pl": "Antalya"},
        "Белек": {"en": "Belek", "ru": "Белек", "tr": "Belek", "de": "Belek", "es": "Belek", "fr": "Belek", "uk": "Белек", "pl": "Belek"},
        "Кемер": {"en": "Kemer", "ru": "Кемер", "tr": "Kemer", "de": "Kemer", "es": "Kemer", "fr": "Kemer", "uk": "Кемер", "pl": "Kemer"},
        "Сиде": {"en": "Side", "ru": "Сиде", "tr": "Side", "de": "Side", "es": "Side", "fr": "Side", "uk": "Сіде", "pl": "Side"},
        "Аланья": {"en": "Alanya", "ru": "Аланья", "tr": "Alanya", "de": "Alanya", "es": "Alanya", "fr": "Alanya", "uk": "Аланья", "pl": "Alanya"}}
KRYSHA = {"открытые": {"en": "outdoor", "ru": "открытые", "tr": "açık hava", "de": "im Freien", "es": "al aire libre", "fr": "en plein air", "uk": "відкриті", "pl": "odkryte"},
          "открытый": {"en": "outdoor", "ru": "открытый", "tr": "açık hava", "de": "im Freien", "es": "al aire libre", "fr": "en plein air", "uk": "відкритий", "pl": "odkryty"},
          "под крышей": {"en": "covered", "ru": "под крышей", "tr": "üstü kapalı", "de": "überdacht", "es": "cubiertas", "fr": "couverts", "uk": "під дахом", "pl": "zadaszone"},
          "открытые, на крыше ТЦ TerraCity": {"en": "outdoor, on the roof of TerraCity mall", "ru": "открытые, на крыше ТЦ TerraCity", "tr": "açık hava, TerraCity AVM'nin çatısında", "de": "im Freien, auf dem Dach des Einkaufszentrums TerraCity", "es": "al aire libre, en la azotea del centro comercial TerraCity", "fr": "en plein air, sur le toit du centre commercial TerraCity", "uk": "відкриті, на даху ТЦ TerraCity", "pl": "odkryte, na dachu centrum handlowego TerraCity"},
          "3 под крышей, открыты с боков; 1 открытый": {"en": "3 covered with open sides, 1 outdoor", "ru": "3 под крышей, открыты с боков; 1 открытый", "tr": "3'ü üstü kapalı (yanları açık), 1'i açık havada", "de": "3 überdacht mit offenen Seiten, 1 im Freien", "es": "3 cubiertas con laterales abiertos, 1 al aire libre", "fr": "3 couverts aux côtés ouverts, 1 en plein air", "uk": "3 під дахом з відкритими боками, 1 відкритий", "pl": "3 zadaszone z otwartymi bokami, 1 odkryty"}}
NAME = {"en": r"\1 hotel", "ru": r"отель \1", "tr": r"\1 oteli", "de": r"Hotel \1", "es": r"hotel \1", "fr": r"hôtel \1", "uk": r"готель \1", "pl": r"hotel \1"}   # «отель Akra Antalya» → «Akra Antalya hotel/oteli»
UI = {
    "en": dict(h="Padel in Antalya: where to play", notall="This is not every club in the city.", order="Our club comes first, the others are listed by area.",
               hotels="Courts at hotels", korty="Courts", krysha="Type", chasy="Hours", unk="If we could not confirm something, we left it out. Please ask the club.",
               hotnote="Not every hotel lets in outside players. Check before you go.", city="open to non-guests too", karta="Map", sayt="Website",
               checked="Checked on {d}: club websites, court directories, Google Maps. Spotted a mistake? Message us.",
               star="* This guide is run by V7 Padel Antalya."),
    "ru": dict(h="Падел-клубы Антальи: где поиграть", notall="Это не все клубы города.", order="Сначала наш клуб, остальные — по районам.",
               hotels="Корты при отелях", korty="Корты", krysha="Тип", chasy="Часы", unk="Чего не смогли проверить, того не пишем: уточняйте у клуба.",
               hotnote="Не каждый отель пускает игроков со стороны. Уточните до поездки.", city="открыт и для города", karta="Карта", sayt="Сайт",
               checked="Проверено {d}: сайты клубов, каталоги кортов, Google Карты. Нашли ошибку — напишите нам.",
               star="* Гид ведёт V7 Padel Antalya."),
    "tr": dict(h="Antalya’da padel: nerede oynanır", notall="Şehirdeki tüm kulüpler bu listede değildir.", order="Önce kendi kulübümüz, diğerleri bölgelere göre.",
               hotels="Otellerdeki kortlar", korty="Kort", krysha="Kort tipi", chasy="Saatler", unk="Doğrulayamadığımız bilgileri yazmadık, lütfen kulübe sorun.",
               hotnote="Her otel dışarıdan oyuncu kabul etmez. Gitmeden önce sorun.", city="otel dışından gelenlere de açık", karta="Harita", sayt="Web sitesi",
               checked="{d} tarihinde kontrol edildi: kulüp siteleri, kort rehberleri, Google Haritalar. Hata gördünüz mü? Bize yazın.",
               star="* Bu rehberi V7 Padel Antalya hazırlıyor."),
    "de": dict(h="Padel in Antalya: wo man spielen kann", notall="Das sind nicht alle Clubs der Stadt.", order="Zuerst unser Club, die anderen nach Stadtteil.",
               hotels="Plätze in Hotels", korty="Plätze", krysha="Art", chasy="Zeiten", unk="Was wir nicht prüfen konnten, lassen wir weg. Bitte beim Club nachfragen.",
               hotnote="Nicht jedes Hotel lässt Spieler von außen herein. Bitte vorher nachfragen.", city="auch für Nicht-Hotelgäste offen", karta="Karte", sayt="Website",
               checked="Geprüft am {d}: Club-Websites, Platzverzeichnisse, Google Maps. Fehler entdeckt? Schreiben Sie uns.",
               star="* Diesen Guide betreibt V7 Padel Antalya."),
    "es": dict(h="Pádel en Antalya: dónde jugar", notall="No son todos los clubes de la ciudad.", order="Primero nuestro club; los demás, por zonas.",
               hotels="Pistas en hoteles", korty="Pistas", krysha="Tipo", chasy="Horario", unk="Lo que no pudimos comprobar no lo ponemos: pregunta al club.",
               hotnote="No todos los hoteles aceptan jugadores de fuera. Pregunta antes de ir.", city="abierto también a no huéspedes", karta="Mapa", sayt="Web",
               checked="Comprobado el {d}: webs de los clubes, directorios de pistas, Google Maps. ¿Has visto un error? Escríbenos.",
               star="* Esta guía la hace V7 Padel Antalya."),
    "fr": dict(h="Padel à Antalya\u00a0: où jouer", notall="Ce ne sont pas tous les clubs de la ville.", order="D’abord notre club, les autres par quartier.",
               hotels="Terrains dans les hôtels", korty="Terrains", krysha="Type", chasy="Horaires", unk="Ce que nous n’avons pas pu vérifier, nous ne l’écrivons pas\u00a0: renseignez-vous auprès du club.",
               hotnote="Tous les hôtels n’acceptent pas les joueurs extérieurs. Renseignez-vous avant d’y aller.", city="ouvert aussi aux non-résidents", karta="Carte", sayt="Site",
               checked="Vérifié le {d}\u00a0: sites des clubs, annuaires de terrains, Google Maps. Une erreur\u00a0? Écrivez-nous.",
               star="* Ce guide est tenu par V7 Padel Antalya."),
    "uk": dict(h="Падел-клуби Анталії: де пограти", notall="Це не всі клуби міста.", order="Спершу наш клуб, решта — за районами.",
               hotels="Корти при готелях", korty="Корти", krysha="Тип", chasy="Години", unk="Чого не змогли перевірити, того не пишемо: уточнюйте в клубі.",
               hotnote="Не кожен готель пускає гравців ззовні. Уточніть перед поїздкою.", city="відкритий і для міста", karta="Карта", sayt="Сайт",
               checked="Перевірено {d}: сайти клубів, каталоги кортів, Google Карти. Знайшли помилку — напишіть нам.",
               star="* Гід веде V7 Padel Antalya."),
    "pl": dict(h="Padel w Antalyi: gdzie zagrać", notall="To nie są wszystkie kluby w mieście.", order="Najpierw nasz klub, pozostałe według dzielnic.",
               hotels="Korty w hotelach", korty="Korty", krysha="Typ", chasy="Godziny", unk="Czego nie udało się sprawdzić, tego nie piszemy: zapytaj w klubie.",
               hotnote="Nie każdy hotel wpuszcza graczy z zewnątrz. Zapytaj przed wyjazdem.", city="otwarty także dla osób spoza hotelu", karta="Mapa", sayt="Strona",
               checked="Sprawdzono {d}: strony klubów, katalogi kortów, Mapy Google. Widzisz błąd? Napisz do nas.",
               star="* Przewodnik prowadzi V7 Padel Antalya."),
}
V7_NAME = "V7 Padel Antalya"


def _date(lang):
    y, m, d = DATA["_meta"]["date"].split("-")
    return f"{d}.{m}.{y}"


def spisok():
    """Места для показа: V7 первым, затем по зонам (порядок таблицы CMO), отели отдельно."""
    ks = [r for r in DATA["kluby"] if r["status"] != "не ставить" and r["klub"] not in SKIP]
    v7 = [r for r in ks if r["klub"].startswith("V7")]
    assert len(v7) == 1, v7
    return v7[0], [r for r in ks if r not in v7 and not r["pri_otele"]], [r for r in ks if r not in v7 and r["pri_otele"]]


def _name(r, lang):
    n = V7_NAME + "*" if r["klub"].startswith("V7") else r["klub"]
    return re.sub(r"отель ([^,)]+)", NAME[lang], n)


def _korty(n, lang):
    if lang == "ru":
        f = "корт" if n % 10 == 1 and n % 100 != 11 else "корта" if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else "кортов"
        return f"{n} {f}"
    if lang == "uk":
        return f"{n} " + ("корт" if n % 10 == 1 and n % 100 != 11 else "корти" if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else "кортів")
    if lang == "pl":
        return f"{n} " + ("kort" if n == 1 else "korty" if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else "kortów")
    w = {"tr": ("kort", "kort"), "de": ("Platz", "Plätze"), "es": ("pista", "pistas"), "fr": ("terrain", "terrains"), "en": ("court", "courts")}[lang]
    return f"{n} {w[0] if n == 1 else w[1]}"


def kid(name):
    """якорь строки клуба: «Padel Park Lara» → kl-padel-park-lara (на него ведут метки карты первого экрана)"""
    return "kl-" + re.sub(r"[^a-z0-9]+", "-", name.lower().split(" (")[0]).strip("-")


def _li(r, lang):
    v7 = r["klub"].startswith("V7")
    u = UI[lang]; e = lambda s: escape(s, quote=False)
    # неизвестное не печатаем (CMO 11:53): поле без значения просто скрыто, под списком — одна строка об этом
    parts = []
    if r.get("korty"): parts.append(f'{u["korty"]}: {_korty(r["korty"], lang)}')
    if r.get("krysha"): parts.append(f'{u["krysha"]}: {KRYSHA[r["krysha"]][lang]}')
    if r.get("chasy") and v7: parts.append(f'{u["chasy"]}: {r["chasy"]}')
    if r["klub"] == "Let's Padel": parts.append(u["city"])   # сайт отеля: корт открыт и гостям, и городу
    meta = " · ".join(parts)
    links = []
    if not v7: return (f'<li id="{kid(r["klub"])}"><b>{e(_name(r, lang))}</b> <span class="kr">{e(r["rayon"])}</span>'
                       + (f'<br><span class="ka">{e(r["adres"])}</span>' if r.get("adres") else "") + (f'<br><span class="km">{e(meta)}</span>' if meta else "") + "</li>")   # у других мест — без ссылок
    if r.get("karta"): links.append(f'<a href="{escape(r["karta"])}" rel="nofollow noopener">{u["karta"]}</a>')
    if r.get("sayt"): links.append(f'<a href="{escape(r["sayt"])}" rel="nofollow noopener">{u["sayt"]}</a>')
    return (f'<li id="{kid(r["klub"])}"><b>{e(_name(r, lang))}</b> <span class="kr">{e(r["rayon"])}</span>'
            + (f'<br><span class="ka">{e(r["adres"])}</span>' if r.get("adres") else "")
            + (f'<br><span class="km">{e(meta)}</span>' if meta else "") + (f'<br>{" · ".join(links)}' if links else "") + "</li>")


SSYLKA = {"en": "More places to play padel", "ru": "Где ещё играют в падел", "tr": "Padel oynanan diğer yerler", "de": "Weitere Orte zum Padelspielen", "es": "Más sitios para jugar al pádel", "fr": "Autres lieux où jouer au padel", "uk": "Де ще грають у падел", "pl": "Gdzie jeszcze zagrać w padla"}   # без числа (CMO 12:09)


def ssylka(lang):
    """Ссылка на список с первого экрана главной; число — сколько мест в списке."""
    if lang not in LANGS: return ""
    v7, drugie, oteli = spisok()
    t = SSYLKA[lang]
    return f'<a href="#kluby">{escape(t)}</a>'


def _zona(h, telo, n, svernut):
    if not svernut:
        return f"<h4>{h}</h4>{telo}"
    return f'<details class="kz"><summary><h4>{h} <small>({n})</small></h4></summary>{telo}</details>'


def blok(lang, svernut=False):
    """HTML блока (без обёртки секции); для языков вне LANGS — пусто.
    svernut: на главной зоны и отели свёрнуты (длинное сворачиваем),
    открыта только зона, где есть метки карты (Анталья); на «лучших клубах» — всё открыто."""
    if lang not in LANGS:
        return ""
    u = UI[lang]; v7, drugie, oteli = spisok()
    out = f'<div class="kl" id="kluby"><h3>{escape(u["h"])}</h3><p class="ko">{escape(u["order"])}</p><ul class="kll">{_li(v7, lang)}</ul>'
    for z in ZONA:
        grp = [r for r in drugie if r["zona"] == z]
        if grp:
            out += _zona(ZONA[z][lang], f'<ul class="kll">' + "".join(_li(r, lang) for r in grp) + "</ul>", len(grp), svernut and z != "Анталья")
    if oteli:
        out += _zona(escape(u["hotels"]), f'<p class="ko">{escape(u["hotnote"])}</p><ul class="kll">' + "".join(_li(r, lang) for r in oteli) + "</ul>", len(oteli), svernut)
    out += f'<p class="kc">{escape(u["notall"])}</p><p class="kc">{escape(u["unk"])}</p><p class="kc">{escape(u["checked"].format(d=_date(lang)))}</p><p class="kc">{escape(u["star"])}</p></div>'
    return out


CSS = (".kl{margin:28px 0 0;text-align:left}.kl h3{margin:0 0 6px}.kl h4{margin:18px 0 6px}.kl .ko,.kl .kc{font-size:.9em;opacity:.85;margin:4px 0}"
       ".kll{list-style:none;margin:0;padding:0}.kll li{padding:10px 0;border-bottom:1px solid rgba(0,0,0,.12);overflow-wrap:anywhere;line-height:1.4}"
       ".kll .kr{opacity:.8}.kll .ka,.kll .km{font-size:.9em}.kll a{text-decoration:underline}.kz summary{cursor:pointer;list-style:revert}.kz summary h4{display:inline;margin:0}.kz{margin:16px 0 0}")


# ── Главная: «открытки районов» (макет Hub 02.01 12:13, показан владельцу; плакат, цены, кнопки, карточки не трогаем) ──
L8 = ("en", "ru", "tr", "de", "es", "fr", "uk", "pl")
def _t(*v): return dict(zip(L8, v))
OTK_H = _t("More courts by area", "Ещё корты по районам", "Bölgelere göre diğer kortlar", "Weitere Plätze nach Gegend",
           "Más pistas por zonas", "Autres terrains par secteur", "Ще корти за районами", "Więcej kortów według okolic")
GRUPPY = (  # заголовок, подпись, марка (слаг темы), отбор
    (_t("Antalya", "Анталья", "Antalya", "Antalya", "Antalya", "Antalya", "Анталія", "Antalya"),
     _t("City and Lara", "Город и Лара", "Şehir ve Lara", "Stadt und Lara", "Ciudad y Lara", "Ville et Lara", "Місто і Лара", "Miasto i Lara"),
     "padel-lara-antalya", lambda r: r["zona"] == "Анталья" and not r["pri_otele"]),
    (_t("Belek", "Белек", "Belek", "Belek", "Belek", "Belek", "Белек", "Belek"),
     _t("Kadriye and Serik", "Кадрие и Серик", "Kadriye ve Serik", "Kadriye und Serik", "Kadriye y Serik", "Kadriye et Serik", "Кадріє і Серік", "Kadriye i Serik"),
     "padel-belek", lambda r: r["zona"] == "Белек" and not r["pri_otele"]),
    (_t("Alanya", "Аланья", "Alanya", "Alanya", "Alanya", "Alanya", "Аланья", "Alanya"),
     _t("Centre, Oba, Kestel", "Центр, Оба, Кестель", "Merkez, Oba, Kestel", "Zentrum, Oba, Kestel", "Centro, Oba, Kestel", "Centre, Oba, Kestel", "Центр, Оба, Кестель", "Centrum, Oba, Kestel"),
     "padel-side", lambda r: r["zona"] == "Аланья" and not r["pri_otele"]),
    (_t("At hotels", "При отелях", "Otellerde", "In Hotels", "En hoteles", "Dans les hôtels", "При готелях", "W hotelach"),
     _t("Lara, Belek, Kemer, Manavgat", "Лара, Белек, Кемер, Манавгат", "Lara, Belek, Kemer, Manavgat", "Lara, Belek, Kemer, Manavgat",
        "Lara, Belek, Kemer, Manavgat", "Lara, Belek, Kemer, Manavgat", "Лара, Белек, Кемер, Манавгат", "Lara, Belek, Kemer, Manavgat"),
     "padel-kemer", lambda r: r["pri_otele"]),
)


def _mest(n, lang):
    slav = lambda a, b, c: a if n % 10 == 1 and n % 100 != 11 else b if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else c
    return f"{n} " + {"ru": slav("место", "места", "мест"), "uk": slav("місце", "місця", "місць"), "pl": "miejsce" if n == 1 else slav("miejsce", "miejsca", "miejsc"),
                      "en": "place" if n == 1 else "places", "tr": "yer", "de": "Ort" if n == 1 else "Orte", "es": "sitio" if n == 1 else "sitios",
                      "fr": "lieu" if n == 1 else "lieux"}[lang]


def chislo_mest():
    """сколько мест, кроме V7 (для заголовка страницы)"""
    v7, drugie, oteli = spisok()
    return len(drugie) + len(oteli)


def otkrytki(lang, page='', stamps=None, star=True, notall=False):
    """Блок «Ещё корты по районам» для главной: details-открытки с маркой темы (марку берём со страницы — как в «Гидах»)."""
    v7, drugie, oteli = spisok(); vse = drugie + oteli; e = lambda s: escape(s, quote=False)
    out = f'<div class="kl2" id="kluby"><h3>{e(OTK_H[lang])}</h3>'
    for h, sub, slug, f in GRUPPY:
        ks = [r for r in vse if f(r)]
        if not ks: continue
        m = re.search(r'(?:/|data-g=")' + re.escape(slug) + r'/?"><span class="stp">(.*?)</span>', page, re.S)
        st = (stamps or {}).get(slug) or (m.group(1) if m else "")
        li = ""
        for r in ks:
            fx = [x for x in (_korty(r["korty"], lang) if r.get("korty") else "", KRYSHA[r["krysha"]][lang] if r.get("krysha") else "") if x]
            li += f'<li id="{kid(r["klub"])}"><b>{e(_name(r, lang))}</b><i>{e(r["rayon"])}</i>' + (f'<span>{e(" · ".join(fx))}</span>' if fx else "") + "</li>"
        out += (f'<details class="otk"><summary>' + (f'<span class="stp">{st}</span>' if st else "")
                + f'<span class="ot"><b>{e(h[lang])}</b><small>{e(sub[lang])}</small></span><em>{_mest(len(ks), lang)}</em></summary>'
                + (f'<p class="hn">{e(UI[lang]["hotnote"])}</p>' if all(r.get("pri_otele") for r in ks) else "") + f'<ul>{li}</ul></details>')
    js = ("<script>document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^=\"#kl-\"]');"
          "if(!a)return;var t=document.getElementById(a.getAttribute('href').slice(1)),d=t&&t.closest('details');if(d)d.open=true},true)</script>")   # метка карты открывает свою открытку
    sn = UI[lang]["star"].rstrip(".")
    if not star: sn = sn.lstrip("* ")   # на странице без звёздочки у V7 — без знака
    if notall: out += f'<p class="na">{e(UI[lang]["notall"])}</p>'   # «Лучшие клубы» (CMO 12:36)
    return out + f'<p class="sn">{e(sn)}</p></div>' + js   # как в макете — без точки


CSS2 = (".kl2{margin-top:26px}.kl2 h3{font-size:24px;margin:0 0 12px}.otk{background:#FFF6E3;margin:0 0 12px;box-shadow:0 6px 14px rgba(11,58,66,.16)}"
        ".otk summary{display:flex;align-items:center;gap:14px;padding:12px 14px;cursor:pointer;list-style:none}.otk summary::-webkit-details-marker{display:none}"
        ".otk .stp{width:62px;flex:none}.otk .stp svg{width:100%;height:auto;display:block}.ot{flex:1;min-width:0}.ot b{display:block;font-size:20px;line-height:1.15}"
        ".ot small{display:block;font-size:14px;color:#A8431F;font-weight:600}.otk em{font-style:normal;font-weight:700;font-size:14px;white-space:nowrap;background:#105E5E;color:#FFF6E3;border-radius:6px;padding:7px 10px}"
        ".otk ul{list-style:none;margin:0;padding:2px 16px 12px;border-top:2px dashed #E2C896}.otk li{padding:11px 0;border-bottom:1px solid #EAD9B4}.otk li:last-child{border:0}"
        ".otk li b{display:block;font-size:16px}.otk li i{font-style:normal;font-size:14px;color:#A8431F;font-weight:600;display:block}.otk li span{font-size:14px}"
        ".otk .hn{font-size:13px;margin:0;padding:10px 16px 0;border-top:2px dashed #E2C896}.otk .hn+ul{border-top:0}.sn{font-size:13px;margin:12px 0 0}.kl2 .na{font-size:15px;margin:4px 0 0;grid-column:1/-1}@media(min-width:900px){.kl2{display:grid;grid-template-columns:1fr 1fr;gap:0 18px;align-items:start}.kl2 h3,.sn{grid-column:1/-1}}")


# ── Страницы районов: «Корты рядом» — места из таблицы (задача 270102-1318-e3badb) ──
RAYON_H = _t("Courts nearby", "Корты рядом", "Yakındaki kortlar", "Plätze in der Nähe", "Pistas cerca", "Terrains à proximité", "Корти поруч", "Korty w pobliżu")
RAYONY = {  # слаг темы: подпись, отбор
    "padel-lara-antalya": (_t("Lara, Kundu and the east of the city", "Лара, Кунду и восток города", "Lara, Kundu ve şehrin doğusu", "Lara, Kundu und der Osten der Stadt",
                              "Lara, Kundu y el este de la ciudad", "Lara, Kundu et l’est de la ville", "Лара, Кунду і схід міста", "Lara, Kundu i wschód miasta"),
                           lambda r: r["rayon"].startswith(("Muratpaşa", "Aksu"))),
    "padel-belek": (_t("Belek and Kadriye", "Белек и Кадрие", "Belek ve Kadriye", "Belek und Kadriye", "Belek y Kadriye", "Belek et Kadriye", "Белек і Кадріє", "Belek i Kadriye"),
                    lambda r: r["zona"] == "Белек"),
    "padel-kemer": (_t("Kemer", "Кемер", "Kemer", "Kemer", "Kemer", "Kemer", "Кемер", "Kemer"), lambda r: r["zona"] == "Кемер"),
    "padel-side": (_t("Manavgat and Alanya", "Манавгат и Аланья", "Manavgat ve Alanya", "Manavgat und Alanya", "Manavgat y Alanya",
                      "Manavgat et Alanya", "Манавгат і Аланья", "Manavgat i Alanya"), lambda r: r["zona"] in ("Сиде", "Аланья")),
}


RYADOM_NA = _t("There may be other courts nearby.", "Рядом могут быть и другие корты.", "Yakında başka kortlar da olabilir.", "In der Nähe kann es weitere Plätze geben.",
               "Puede haber otras pistas cerca.", "Il peut y avoir d’autres terrains à proximité.", "Поруч можуть бути й інші корти.", "W pobliżu mogą być też inne korty.")


def ryadom(slug, lang, stamp=""):
    """Открытка «Корты рядом» на странице района: открыта, без ссылок у других мест; при отелях — строка-предупреждение."""
    if slug not in RAYONY or lang not in LANGS: return ""
    sub, f = RAYONY[slug]; e = lambda s: escape(s, quote=False)
    v7, drugie, oteli = spisok(); ks = [r for r in drugie + oteli if f(r)]
    if not ks: return ""
    li = ""
    for r in ks:
        fx = [x for x in (_korty(r["korty"], lang) if r.get("korty") else "", KRYSHA[r["krysha"]][lang] if r.get("krysha") else "") if x]
        li += f'<li><b>{e(_name(r, lang))}</b><i>{e(r["rayon"])}</i>' + (f'<span>{e(" · ".join(fx))}</span>' if fx else "") + "</li>"
    hn = f'<p class="hn">{e(UI[lang]["hotnote"])}</p>' if any(r.get("pri_otele") for r in ks) else ""
    return (f'<div class="kl2 kr" id="kluby"><h3>{e(RAYON_H[lang])}</h3><details class="otk" open><summary>'
            + (f'<span class="stp">{stamp}</span>' if stamp else "")
            + f'<span class="ot"><b>{e(sub[lang])}</b></span><em>{_mest(len(ks), lang)}</em></summary>{hn}<ul>{li}</ul></details>'
            + f'<p class="na">{e(RYADOM_NA[lang])}</p></div>')   # не «не все клубы города»: страница не о городе (CMO)
