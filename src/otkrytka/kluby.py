"""Полный список падел-клубов Антальи для гида (владелец «да» 02.01.2027 11:4x, решение Hub 11:40).

Факты — таблица CMO src/kluby_antalyi.json (источник и дата у каждого места). Правила показа (CMO, Hub, Legal 02.01):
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
LANGS = ("en", "ru", "tr")
# Ali Bey Resort Sorgun: Google Places 02.01 — «временно закрыто»; гостя туда не ведём, пока CMO не подтвердит
SKIP = {"Ali Bey Resort Sorgun",   # Google Places 02.01: «временно закрыто» (CMO: не возвращать)
        "Gloria Golf Resort"}     # ни адреса, ни карты, ни сайта — гостю нечего взять (CMO 11:53)

ZONA = {"Анталья": {"en": "Antalya", "ru": "Анталья", "tr": "Antalya"},
        "Белек": {"en": "Belek", "ru": "Белек", "tr": "Belek"},
        "Кемер": {"en": "Kemer", "ru": "Кемер", "tr": "Kemer"},
        "Сиде": {"en": "Side", "ru": "Сиде", "tr": "Side"},
        "Аланья": {"en": "Alanya", "ru": "Аланья", "tr": "Alanya"}}
KRYSHA = {"открытые": {"en": "outdoor", "ru": "открытые", "tr": "açık"},
          "открытый": {"en": "outdoor", "ru": "открытый", "tr": "açık"},
          "под крышей": {"en": "covered", "ru": "под крышей", "tr": "çatılı"},
          "открытые, на крыше ТЦ TerraCity": {"en": "outdoor, on the roof of TerraCity mall", "ru": "открытые, на крыше ТЦ TerraCity", "tr": "açık, TerraCity AVM'nin çatısında"},
          "3 под крышей, открыты с боков; 1 открытый": {"en": "3 covered with open sides, 1 outdoor", "ru": "3 под крышей, открыты с боков; 1 открытый", "tr": "3'ü çatılı (yanları açık), 1'i açık"}}
NAME = {"en": r"\1 hotel", "ru": r"отель \1", "tr": r"\1 oteli"}   # «отель Akra Antalya» → «Akra Antalya hotel/oteli»
UI = {
    "en": dict(h="Padel clubs in and around Antalya", order="Our club comes first, the others are listed by area.",
               hotels="Courts at hotels", korty="Courts", krysha="Type", chasy="Hours", unk="If we could not confirm something, we left it out. Please ask the club.",
               hotnote="Not every hotel lets in outside players. Check before you go.", city="open to non-guests too", karta="Map", sayt="Website",
               checked="Checked on {d}: club websites, court directories, Google Maps. Spotted a mistake? Message us.",
               star="* This guide is run by V7 Padel Antalya."),
    "ru": dict(h="Падел-клубы Антальи и окрестностей", order="Сначала наш клуб, остальные — по районам.",
               hotels="Корты при отелях", korty="Корты", krysha="Тип", chasy="Часы", unk="Чего не смогли проверить, того не пишем: уточняйте у клуба.",
               hotnote="Не каждый отель пускает игроков со стороны. Уточните до поездки.", city="открыт и для города", karta="Карта", sayt="Сайт",
               checked="Проверено {d}: сайты клубов, каталоги кортов, Google Карты. Нашли ошибку — напишите нам.",
               star="* Гид ведёт V7 Padel Antalya."),
    "tr": dict(h="Antalya ve çevresindeki padel kulüpleri", order="Önce kendi kulübümüz, diğerleri bölgelere göre.",
               hotels="Otellerdeki kortlar", korty="Kort", krysha="Kort tipi", chasy="Saatler", unk="Doğrulayamadığımız bilgileri yazmadık, lütfen kulübe sorun.",
               hotnote="Her otel dışarıdan oyuncu kabul etmez. Gitmeden önce sorun.", city="otel dışından gelenlere de açık", karta="Harita", sayt="Web sitesi",
               checked="{d} tarihinde kontrol edildi: kulüp siteleri, kort rehberleri, Google Haritalar. Hata gördünüz mü? Bize yazın.",
               star="* Bu rehberi V7 Padel Antalya hazırlıyor."),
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
    return f"{n} kort" if lang == "tr" else f"{n} court" + ("" if n == 1 else "s")


def kid(name):
    """якорь строки клуба: «Padel Park Lara» → kl-padel-park-lara (на него ведут метки карты первого экрана)"""
    return "kl-" + re.sub(r"[^a-z0-9]+", "-", name.lower().split(" (")[0]).strip("-")


def _li(r, lang):
    u = UI[lang]; e = lambda s: escape(s, quote=False)
    # неизвестное не печатаем (CMO 11:53): поле без значения просто скрыто, под списком — одна строка об этом
    parts = []
    if r.get("korty"): parts.append(f'{u["korty"]}: {_korty(r["korty"], lang)}')
    if r.get("krysha"): parts.append(f'{u["krysha"]}: {KRYSHA[r["krysha"]][lang]}')
    if r.get("chasy"): parts.append(f'{u["chasy"]}: {r["chasy"]}')
    if r["klub"] == "Let's Padel": parts.append(u["city"])   # сайт отеля: корт открыт и гостям, и городу
    meta = " · ".join(parts)
    links = []
    if r.get("karta"): links.append(f'<a href="{escape(r["karta"])}" rel="nofollow noopener">{u["karta"]}</a>')
    if r.get("sayt"): links.append(f'<a href="{escape(r["sayt"])}" rel="nofollow noopener">{u["sayt"]}</a>')
    return (f'<li id="{kid(r["klub"])}"><b>{e(_name(r, lang))}</b> <span class="kr">{e(r["rayon"])}</span>'
            + (f'<br><span class="ka">{e(r["adres"])}</span>' if r.get("adres") else "")
            + (f'<br><span class="km">{e(meta)}</span>' if meta else "") + (f'<br>{" · ".join(links)}' if links else "") + "</li>")


SSYLKA = {"en": "{n} padel clubs in Antalya", "ru": "{n} падел-клубов Антальи", "tr": "Antalya’da {n} padel kulübü"}


def ssylka(lang):
    """Ссылка на список с первого экрана главной; число — сколько мест в списке."""
    if lang not in LANGS: return ""
    v7, drugie, oteli = spisok()
    n = 1 + len(drugie) + len(oteli); t = SSYLKA[lang].format(n=n)
    if lang == "ru":   # 21 падел-клуб, 24 падел-клуба, 25 падел-клубов
        t = f"{n} " + ("падел-клуб" if n % 10 == 1 and n % 100 != 11 else "падел-клуба" if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else "падел-клубов") + " Антальи"
    return f'<a href="#kluby">{escape(t)}</a>'


def _zona(h, telo, n, svernut):
    if not svernut:
        return f"<h4>{h}</h4>{telo}"
    return f'<details class="kz"><summary><h4>{h} <small>({n})</small></h4></summary>{telo}</details>'


def blok(lang, svernut=False):
    """HTML блока (без обёртки секции); для языков вне LANGS — пусто.
    svernut: на главной зоны и отели свёрнуты (владелец f513d5: длинное сворачивать; Dev 02.01 — список ≈5 экранов),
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
    out += f'<p class="kc">{escape(u["unk"])}</p><p class="kc">{escape(u["checked"].format(d=_date(lang)))}</p><p class="kc">{escape(u["star"])}</p></div>'
    return out


CSS = (".kl{margin:28px 0 0;text-align:left}.kl h3{margin:0 0 6px}.kl h4{margin:18px 0 6px}.kl .ko,.kl .kc{font-size:.9em;opacity:.85;margin:4px 0}"
       ".kll{list-style:none;margin:0;padding:0}.kll li{padding:10px 0;border-bottom:1px solid rgba(0,0,0,.12);overflow-wrap:anywhere;line-height:1.4}"
       ".kll .kr{opacity:.8}.kll .ka,.kll .km{font-size:.9em}.kll a{text-decoration:underline}.kz summary{cursor:pointer;list-style:revert}.kz summary h4{display:inline;margin:0}.kz{margin:16px 0 0}")
