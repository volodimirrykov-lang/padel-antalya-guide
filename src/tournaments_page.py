#!/usr/bin/env python3
"""Автостраница «Турниры этой недели» — генерится из живого фида racket.id.

Задача 260817-1007-c585a6 (Володимир 17.08: «мне нужен трафик; только то, что
автоматом, иначе 100% протухнет»).

Почему это работает на трафик: единственный в Анталье источник живого турнирного
расписания. Google поднимает частоту обхода страниц, которые реально меняются;
LLM цитируют конкретику («ranked по воскресеньям в 18:00»). Ручного текста нет —
всё из data/tournaments/snapshot.json (racket.id, крон */5 мин, канон SOT-22).

Против протухания:
  * страница пересобирается кроном 3 раза в день и при каждом weekly refresh;
  * на странице явный штамп «по состоянию на»;
  * у каждого события кнопка «Записаться» на страницу события в racket.id
    (там живой счёт мест) и число свободных мест рядом со штампом «данные на»;
    мест нет — та же страница как «Лист ожидания» (Hub 25.12 20:55);
  * если снапшот старше 6 часов — страница НЕ перезаписывается (лучше вчерашняя
    честная, чем свежая из битого фида).

Запуск: python3 tournaments_page.py            # собрать в docs/
        python3 tournaments_page.py --check    # только напечатать, не писать
"""
from __future__ import annotations
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

BASE = "https://padelantalya.org"
DOCS = Path(__file__).parent.parent / "docs"
SNAP = Path.home() / "projects" / "v7padel-site" / "data" / "tournaments" / "snapshot.json"
CLUBS = json.load(open(Path(__file__).parent / "clubs_data.json"))
CLUBS = CLUBS.get("clubs") or CLUBS
V7 = next(c for c in (CLUBS if isinstance(CLUBS, list) else CLUBS.values()) if c.get("primary"))
ANTALYA = dt.timezone(dt.timedelta(hours=3))
MAX_SNAPSHOT_AGE_H = 6
SLUG = "tournaments-antalya-this-week"
# Страница события в группе клуба V7 на racket.id. product_id — из снапшота (у повторяющихся с датой).
RACKET_EVENT = "https://racket.id/groups/pQ5uN5ZErqRufJ/{}"
PRODUCT_ID = re.compile(r"[A-Za-z0-9]{8,20}(_\d{4}-\d{2}-\d{2})?")

L10N = {
    "en": {"path": "", "title": "Padel tournaments in Antalya this week — live schedule",
           "desc": "Live schedule of padel tournaments, americanos and ranked games in Antalya this week at V7 Padel (Konyaaltı): days, times and registration status.",
           "h1": "Padel tournaments in Antalya — this week",
           "intro": "Live list of padel tournaments, americanos and ranked games in Antalya for the next 7 days, held at V7 Padel in Konyaaltı. Updated several times a day straight from the registration system.",
           "open": "registration open", "full": "full", "closed": "registration closed",
           "signup": "Sign up", "waitlist": "Join the waitlist", "left": "Free spots: {n} of {s}", "wa_short": "WhatsApp",
           "cta": "Ask about a tournament on WhatsApp",
           "wa_text": "Hi! I'm interested in a padel tournament in Antalya this week",
           "asof": "As of", "none": "No events scheduled for the next 7 days — new tournaments are announced weekly.",
           "how": "How to join", "how_text": "Spots are limited and the number differs by event. Tap «Sign up» to register in the racket.id app, where free spots are live, or message the club on WhatsApp — staff speak Turkish, English, Russian and Ukrainian.",
           "days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]},
    "tr": {"path": "tr/", "title": "Antalya padel turnuvaları bu hafta — canlı program",
           "desc": "Antalya'da bu haftaki padel turnuvaları, americano ve ranked oyunların canlı programı — V7 Padel Konyaaltı: günler, saatler ve kayıt durumu.",
           "h1": "Antalya padel turnuvaları — bu hafta",
           "intro": "Önümüzdeki 7 günde Antalya'daki padel turnuvaları, americano ve ranked oyunların canlı listesi (V7 Padel, Konyaaltı). Kayıt sisteminden günde birkaç kez güncellenir.",
           "open": "kayıt açık", "full": "dolu", "closed": "kayıt kapandı",
           "signup": "Kayıt ol", "waitlist": "Bekleme listesi", "left": "Boş yer: {n}/{s}", "wa_short": "WhatsApp",
           "cta": "WhatsApp'tan turnuva sorun",
           "wa_text": "Merhaba! Bu hafta Antalya'daki padel turnuvasıyla ilgileniyorum",
           "asof": "Güncelleme", "none": "Önümüzdeki 7 gün için planlanmış etkinlik yok — yeni turnuvalar her hafta duyurulur.",
           "how": "Nasıl katılırım", "how_text": "Kontenjan sınırlı ve etkinliğe göre değişiyor. «Kayıt ol» ile racket.id uygulamasından kaydolun — boş yerler orada canlı — veya kulübe WhatsApp'tan yazın: ekip Türkçe, İngilizce, Rusça ve Ukraynaca konuşuyor.",
           "days": ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]},
    "ru": {"path": "ru/", "title": "Турниры по паделу в Анталье на этой неделе — живое расписание",
           "desc": "Живое расписание падел-турниров, американо и ranked-игр в Анталье на эту неделю — V7 Padel (Коньяалты): дни, время и статус записи.",
           "h1": "Турниры по паделу в Анталье — эта неделя",
           "intro": "Живой список турниров, американо и ranked-игр по паделу в Анталье на ближайшие 7 дней (V7 Padel, Коньяалты). Обновляется несколько раз в день прямо из системы регистрации.",
           "open": "запись открыта", "full": "мест нет", "closed": "запись закрыта",
           "signup": "Записаться", "waitlist": "Лист ожидания", "left": "Свободно мест: {n} из {s}", "wa_short": "WhatsApp",
           "cta": "Спросить про турнир в WhatsApp",
           "wa_text": "Здравствуйте! Интересует падел-турнир в Анталье на этой неделе",
           "asof": "Данные на", "none": "На ближайшие 7 дней событий не запланировано — новые турниры анонсируются еженедельно.",
           "how": "Как участвовать", "how_text": "Мест немного, и у каждого события их число своё. Кнопка «Записаться» ведёт в приложение racket.id — там свободные места видны вживую. Или напишите клубу в WhatsApp — персонал говорит по-турецки, по-английски, по-русски и по-украински.",
           "days": ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"]},
    "uk": {"path": "uk/", "title": "Турніри з паделу в Анталії цього тижня — живий розклад",
           "desc": "Живий розклад падел-турнірів, американо та ranked-ігор в Анталії цього тижня — V7 Padel (Коньяалти): дні, час і статус запису.",
           "h1": "Турніри з паделу в Анталії — цей тиждень",
           "intro": "Живий список турнірів, американо та ranked-ігор з паделу в Анталії на найближчі 7 днів (V7 Padel, Коньяалти). Оновлюється кілька разів на день прямо з системи реєстрації.",
           "open": "запис відкрито", "full": "місць немає", "closed": "запис закрито",
           "signup": "Записатися", "waitlist": "Лист очікування", "left": "Вільних місць: {n} з {s}", "wa_short": "WhatsApp",
           "cta": "Запитати про турнір у WhatsApp",
           "wa_text": "Вітаю! Цікавить падел-турнір в Анталії цього тижня",
           "asof": "Дані станом на", "none": "На найближчі 7 днів подій не заплановано — нові турніри анонсуються щотижня.",
           "how": "Як взяти участь", "how_text": "Місць небагато, і в кожної події їхня кількість своя. Кнопка «Записатися» веде в застосунок racket.id — там вільні місця видно наживо. Або напишіть клубу у WhatsApp — персонал говорить турецькою, англійською, російською та українською.",
           "days": ["Понеділок", "Вівторок", "Середа", "Четвер", "П'ятниця", "Субота", "Неділя"]},
}


EXTRA = Path(__file__).resolve().parent / "extra_events.json"


def load_events():
    d = json.loads(SNAP.read_text())
    gen = dt.datetime.fromisoformat(d["generated_at"].replace("Z", "+00:00"))
    age_h = (dt.datetime.now(dt.timezone.utc) - gen).total_seconds() / 3600
    today = dt.datetime.now(ANTALYA).date()
    events = []
    for t in d["tournaments"]:
        try:
            start = dt.datetime.strptime(t["date"], "%Y-%m-%d %H:%M:%S")
        except (KeyError, ValueError):
            continue
        if not (today <= start.date() <= today + dt.timedelta(days=7)):
            continue
        slots = int(t.get("slots") or 0)
        taken = int(t.get("participants_count") or len(t.get("participants") or []))
        pid = str(t.get("product_id") or "")
        events.append({"title": t["title"].strip(), "start": start,
                       "end": (t.get("end_time") or "")[:5],
                       "slots": slots, "free": max(slots - taken, 0),
                       "full": slots > 0 and taken >= slots,
                       # нет id или он странный — кнопки нет, остаётся WhatsApp (битая ссылка хуже)
                       "link": RACKET_EVENT.format(pid) if PRODUCT_ID.fullmatch(pid) else None,
                       "prices": registry_ok(prices(t.get("price_line")))})
    # турниры клуба вне racket.id (MatchPoint): ссылка своя, мест не считаем — статус «открыта запись»
    for t in json.loads(EXTRA.read_text(encoding="utf-8"))["events"]:
        start = dt.datetime.strptime(t["date"], "%Y-%m-%d %H:%M:%S")
        if today <= start.date() <= today + dt.timedelta(days=7):
            events.append({"title": t["title"], "start": start, "end": t.get("end_time", ""),
                           "slots": 0, "free": 0, "full": False, "signup": "matchpoint",
                           "closed": today > dt.date.fromisoformat(t["signup_until"]),
                           "link": None if today > dt.date.fromisoformat(t["signup_until"]) else t["link"]})
    events.sort(key=lambda e: e["start"])
    return events, gen, age_h


# Hub 30.12 10:57 (5f14ef): Google просит price/priceCurrency в offers. Цена — из строки цены турнира в racket.id
# (price_line снимка = «💰 …» на странице записи), например «Regular – 1500 TL / VIP & Club – 300 TL».
# Разбор строгий: любая часть не по образцу — цены нет вовсе (лучше без цены, чем с придуманной).
PRICE_PART = re.compile(r"\s*([A-Za-z][A-Za-z &]*?)\s*[–—-]\s*(\d{2,6})\s*(?:TL|₺|TRY)\s*")


def prices(line):
    """[(«Regular», 1500), («VIP & Club», 300)] или None."""
    if not isinstance(line, str) or not line.strip():
        return None
    out = []
    for part in line.split("/"):
        m = PRICE_PART.fullmatch(part)
        if not m:
            return None
        out.append((re.sub(r"\s+", " ", m.group(1)).strip(), int(m.group(2))))
    return out


def registry_ok(pr):
    """Сторож цен гида (check_prices, Security 25.12) пускает на страницы и в JSON-LD только суммы из
    price_points реестра. Сумма турнира вне их — цену события не показываем вовсе: иначе отказ хука
    остановит автопересборку страницы турниров (refresh_tournaments.sh, set -e)."""
    allowed = set(V7.get("price_points") or [])
    return pr if pr and all(n in allowed for _, n in pr) else None


def price_text(e):
    """Видимая строка цены в карточке — те же тарифы и суммы, что в offers (CTO 30.12: в разметке только видимое).
    Нет ссылки записи или цены — пусто: тогда цены нет ни на странице, ни в разметке."""
    if not (e.get("link") and e.get("prices")):
        return ""
    return " · ".join(f"{name} {price} ₺" for name, price in e["prices"])


# Hub 27.12 11:15: Google прислал замечания по разметке турниров — нет image, description, endDate, offers, organizer.
# Фото — клуб без людей (снимков турниров без узнаваемых гостей нет); цена в offers не ставится, пока её нет
# на самой странице (с 30.12 — из строки цены racket.id, см. prices); performer не ставим (имена игроков не публикуем — честного значения нет).
EVENT_IMAGE = "https://padelantalya.org/otk/t/img/club.webp"
EVENT_DESC = {
    "en": "{fmt}: padel tournament at V7 Padel Antalya, Konyaaltı. {d}, {t1}–{t2}.{lvl}{su}",
    "tr": "{fmt}: V7 Padel Antalya, Konyaaltı'da padel turnuvası. {d}, {t1}–{t2}.{lvl}{su}",
    "ru": "{fmt}: турнир по паделу в V7 Padel Antalya, Коньяалты. {d}, {t1}–{t2}.{lvl}{su}",
    "uk": "{fmt}: турнір з паделу у V7 Padel Antalya, Коньяалти. {d}, {t1}–{t2}.{lvl}{su}",
}
# где запись: V7 Open — в MatchPoint, остальное — в racket.id; после signup_until приглашать некуда
EVENT_SIGNUP = {
    "racket": {"en": " Sign-up in Racket ID.", "tr": " Kayıt Racket ID'de.", "ru": " Запись в Racket ID.", "uk": " Запис у Racket ID."},
    "matchpoint": {"en": " Sign-up in MatchPoint.", "tr": " Kayıt MatchPoint'te.", "ru": " Запись в MatchPoint.", "uk": " Запис у MatchPoint."},
    "closed": {"en": " Registration closed.", "tr": " Kayıt kapandı.", "ru": " Запись закрыта.", "uk": " Запис закрито."},
}
EVENT_LVL = {  # уровень — только если он прямо в названии формата
    "all": {"en": " All levels.", "tr": " Tüm seviyeler.", "ru": " Любой уровень.", "uk": " Будь-який рівень."},
    "to": {"en": " Rating up to {n}.", "tr": " {n} puana kadar.", "ru": " Рейтинг до {n}.", "uk": " Рейтинг до {n}."},
    "from": {"en": " Rating {n}+.", "tr": " {n}+ puan.", "ru": " Рейтинг {n}+.", "uk": " Рейтинг {n}+."},
}


def _level(title, lang):
    t = title.upper()
    if "ALL LEVELS" in t:
        return EVENT_LVL["all"][lang]
    m = re.search(r"\bTO\s+(\d{3,4})\b", t)
    if m:
        return EVENT_LVL["to"][lang].format(n=m.group(1))
    m = re.search(r"\b(\d{3,4})\s*\+", t)
    return EVENT_LVL["from"][lang].format(n=m.group(1)) if m else ""


def _end(e):
    """endDate — только из времени окончания racket.id (end_time снимка); нет — None, не выдумываем."""
    if not re.fullmatch(r"\d{2}:\d{2}", e.get("end") or ""):
        return None
    h, m = map(int, e["end"].split(":"))
    end = e["start"].replace(hour=h, minute=m)
    if end <= e["start"]:
        end += dt.timedelta(days=1)
    return end


def event_schema(events, lang="en"):
    lang = lang if lang in EVENT_DESC else "en"
    nodes = []
    for e in events:
        end = _end(e)
        node = {
            "@type": "SportsEvent", "name": e["title"],
            "startDate": e["start"].strftime("%Y-%m-%dT%H:%M:00+03:00"),
            "sport": "Padel",
            "eventStatus": "https://schema.org/EventScheduled",
            "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
            "image": [EVENT_IMAGE],
            "description": EVENT_DESC[lang].format(fmt=e["title"], d=e["start"].strftime("%d.%m.%Y"),
                                                    t1=e["start"].strftime("%H:%M"),
                                                    t2=end.strftime("%H:%M") if end else "",
                                                    lvl=_level(e["title"], lang),
                                                    su=EVENT_SIGNUP["closed" if e.get("closed") else e.get("signup", "racket")][lang]).replace("–.", "."),
            "location": {"@type": "SportsActivityLocation", "name": V7["name"],
                         "address": V7.get("address", "Konyaaltı, Antalya, Turkey")},
            "organizer": {"@type": "Organization", "name": V7["name"],
                          "url": V7.get("website") or "https://www.v7padel.com"}}
        if end:
            node["endDate"] = end.strftime("%Y-%m-%dT%H:%M:00+03:00")
        if e.get("link"):
            base = {"@type": "Offer", "url": e["link"],
                    "availability": "https://schema.org/SoldOut" if e.get("full")
                    else "https://schema.org/InStock"}
            # Цена — только разобранная строка цены самого турнира в racket.id; нет её — offers без цены.
            # validFrom не ставим: даты начала записи в источнике нет.
            node["offers"] = ([{**base, "name": name, "price": str(price), "priceCurrency": "TRY"}
                               for name, price in e["prices"]] if price_text(e) else base)
        nodes.append(node)
    return {"@context": "https://schema.org", "@graph": nodes}


def render(lang, events, gen):
    """(адрес, html). Вид — «Открытка» (src/otkrytka/inner/turniry.py), тексты и события — отсюда."""
    sys.path[:0] = [p for p in [str(Path(__file__).parent / "otkrytka" / "inner")] if p not in sys.path]
    import turniry  # здесь, а не сверху: turniry сам берёт тексты отсюда
    return turniry.render(lang, events, gen)


# Пока в списке есть V7 Open с открытой записью, подсказка называет и MatchPoint (Hub 28.12 09:55); потом прежняя
HOW_OPEN = {
    "en": ("where free spots are live,", "where free spots are live (V7 Antalya Open: in MatchPoint),"),
    "tr": ("boş yerler orada canlı —", "boş yerler orada canlı, V7 Antalya Open için MatchPoint'ten —"),
    "ru": ("racket.id — там свободные места видны вживую.", "racket.id, где свободные места видны вживую, а на V7 Antalya Open — в MatchPoint."),
    "uk": ("racket.id — там вільні місця видно наживо.", "racket.id, де вільні місця видно наживо, а на V7 Antalya Open — у MatchPoint."),
}


def open_signup(events):
    return any(e.get("signup") == "matchpoint" and not e.get("closed") for e in events)


def how_text(lang, events):
    text = L10N[lang]["how_text"]
    return text.replace(*HOW_OPEN[lang]) if open_signup(events) else text


def status_text(e, t):
    """Число мест — только когда занята хотя бы половина; иначе «запись открыта» (Hub 25.12 21:32,
    предложение CMO): «8 из 8 свободно» выглядит пустым турниром и не помогает записаться."""
    if e.get("closed"):
        return t["closed"]
    if e["full"]:
        return t["full"]
    if e["slots"] and e["free"] * 2 <= e["slots"]:
        return t["left"].format(n=e["free"], s=e["slots"])
    return t["open"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    events, gen, age_h = load_events()
    if age_h > MAX_SNAPSHOT_AGE_H:
        print(f"[tournaments] снапшот старше {MAX_SNAPSHOT_AGE_H}ч ({age_h:.1f}ч) — "
              "страницу НЕ перезаписываю, остаётся прошлая версия")
        return 0
    print(f"[tournaments] событий в ближайшие 7 дней: {len(events)} "
          f"(снапшот {age_h*60:.0f} мин назад)")
    for lang in L10N:
        url, html = render(lang, events, gen)
        if a.check:
            print("  [check]", url)
            continue
        out = DOCS / L10N[lang]["path"] / SLUG / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html)
        print("  built", url)
    return 0


if __name__ == "__main__":
    sys.exit(main())
