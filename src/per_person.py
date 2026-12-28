"""Цена корта «с человека» первой, цена корта ниже (слово владельца 25.12 20:57, через Hub).

«Я бы ставил всё-таки 500 с человека, а ниже 2000, мы так начнём это продавать».
Суммы не меняются, меняется порядок. Рядом всегда «вчетвером», чтобы не обмануть двоих.
Сумма с человека — из цены корта реестра: сборка отказывает, если в данных
per_person * 4 не равно per_court (руками сумму с человека не пишем).
С двумя и тремя ценами (утро до 10:00, будни до 17:00, остальное время) правило то же.
"""
import court_prices

_SEP = {**court_prices._SEP, "es": ".", "fr": "\u202f"}
_MINUTES = (60, 90, 120)


def check(pricing):
    """Отказ сборки, если сумма с человека в данных не равна цене корта на четверых."""
    for m in _MINUTES:
        for s in ("", "_day", "_early"):
            court, pp = pricing.get(f"court_{m}{s}"), pricing.get(f"court_{m}{s}_pp")
            if court is None and pp is None:
                continue
            if court is None or pp is None or int(pp) * 4 != int(court):
                raise SystemExit(f"court_{m}{s}: с человека {pp} × 4 ≠ корт {court} — цену с человека не печатаю")


def _n(v, lang):
    return f"{int(v):,}".replace(",", _SEP.get(lang, ","))


# Одна цена: p — с человека (вчетвером), c — корт целиком
LINE = {
    "en": "{p60} TL per person for 60 minutes when four play (the whole court {c60} TL); 90 minutes {p90} TL per person "
          "(court {c90} TL), 2 hours {p120} TL per person (court {c120} TL)",
    "tr": "dört kişilik oyunda 60 dakika kişi başı {p60} TL (kortun tamamı {c60} TL); 90 dakika kişi başı {p90} TL "
          "(kort {c90} TL), 2 saat kişi başı {p120} TL (kort {c120} TL)",
    "ru": "вчетвером {p60} TL с человека за 60 минут (весь корт {c60} TL); 90 минут — {p90} TL с человека "
          "(корт {c90} TL), 2 часа — {p120} TL с человека (корт {c120} TL)",
    "uk": "вчотирьох {p60} TL з людини за 60 хвилин (весь корт {c60} TL); 90 хвилин — {p90} TL з людини "
          "(корт {c90} TL), 2 години — {p120} TL з людини (корт {c120} TL)",
    "de": "zu viert {p60} TL pro Person für 60 Minuten (der ganze Platz {c60} TL); 90 Minuten {p90} TL pro Person "
          "(Platz {c90} TL), 2 Stunden {p120} TL pro Person (Platz {c120} TL)",
    "pl": "w czwórkę {p60} TL od osoby za 60 minut (cały kort {c60} TL); 90 minut — {p90} TL od osoby "
          "(kort {c90} TL), 2 godziny — {p120} TL od osoby (kort {c120} TL)",
    "es": "{p60} TL por persona por 60 minutos jugando cuatro (la pista entera, {c60} TL); 90 minutos, {p90} TL por persona "
          "(pista {c90} TL); 2 horas, {p120} TL por persona (pista {c120} TL)",
    "fr": "{p60} TL par personne pour 60 minutes à quatre (le terrain entier {c60} TL)\u00a0; 90 minutes\u00a0: {p90} TL par personne "
          "(terrain {c90} TL), 2 heures\u00a0: {p120} TL par personne (terrain {c120} TL)",
}

# Две цены: d — будни до 17:00, e — с 17:00, выходные и праздники; p — с человека, c — корт
LINE_TWO = {
    "en": "{dp} TL per person for 60 minutes when four play on weekdays before 17:00 (court {dc} TL), {ep} TL from 17:00, "
          "at weekends and on public holidays (court {ec} TL), VAT included",
    "tr": "dört kişilik oyunda 60 dakika kişi başı hafta içi 17:00'ye kadar {dp} TL (kort {dc} TL), hafta içi 17:00'den itibaren, "
          "hafta sonları ve resmî tatillerde {ep} TL (kort {ec} TL), KDV dahil",
    "ru": "вчетвером {dp} TL с человека за 60 минут в будни до 17:00 (корт {dc} TL), {ep} TL с 17:00, в выходные и праздники "
          "(корт {ec} TL), с KDV",
    "uk": "вчотирьох {dp} TL з людини за 60 хвилин у будні до 17:00 (корт {dc} TL), {ep} TL з 17:00, у вихідні та свята "
          "(корт {ec} TL), з KDV",
    "de": "zu viert {dp} TL pro Person für 60 Minuten montags bis freitags vor 17:00 Uhr (Platz {dc} TL), {ep} TL ab 17:00 Uhr, "
          "am Wochenende und an Feiertagen (Platz {ec} TL), inkl. MwSt.",
    "pl": "w czwórkę {dp} TL od osoby za 60 minut w dni robocze do 17:00 (kort {dc} TL), {ep} TL od 17:00, w weekendy i święta "
          "(kort {ec} TL), z VAT",
    "es": "{dp} TL por persona por 60 minutos jugando cuatro, de lunes a viernes antes de las 17:00 (pista {dc} TL); {ep} TL a partir "
          "de las 17:00, fines de semana y festivos (pista {ec} TL), IVA incluido",
    "fr": "{dp} TL par personne pour 60 minutes à quatre, en semaine avant 17\u00a0h (terrain {dc} TL)\u00a0; {ep} TL à partir de "
          "17\u00a0h, le week-end et les jours fériés (terrain {ec} TL), TVA comprise",
}

# Три цены (с 01.01.2027, Демид 28.12): a — до 10:00 каждый день, d — будни 10:00–17:00, e — остальное время
LINE_THREE = {
    "en": "{ap} TL per person for 60 minutes when four play before 10:00 every day (court {ac} TL), {dp} TL on weekdays "
          "10:00–17:00 (court {dc} TL), {ep} TL at other times (court {ec} TL), VAT included",
    "tr": "dört kişilik oyunda 60 dakika kişi başı her gün 10:00'a kadar {ap} TL (kort {ac} TL), hafta içi 10:00–17:00 arası "
          "{dp} TL (kort {dc} TL), diğer saatlerde {ep} TL (kort {ec} TL), KDV dahil",
    "ru": "вчетвером {ap} TL с человека за 60 минут до 10:00 каждый день (корт {ac} TL), {dp} TL в будни 10:00–17:00 "
          "(корт {dc} TL), {ep} TL в остальное время (корт {ec} TL), с KDV",
    "uk": "вчотирьох {ap} TL з людини за 60 хвилин до 10:00 щодня (корт {ac} TL), {dp} TL у будні 10:00–17:00 "
          "(корт {dc} TL), {ep} TL в інший час (корт {ec} TL), з KDV",
    "de": "zu viert {ap} TL pro Person für 60 Minuten täglich vor 10:00 Uhr (Platz {ac} TL), {dp} TL montags bis freitags "
          "10:00–17:00 Uhr (Platz {dc} TL), {ep} TL zu allen anderen Zeiten (Platz {ec} TL), inkl. MwSt.",
    "pl": "w czwórkę {ap} TL od osoby za 60 minut codziennie do 10:00 (kort {ac} TL), {dp} TL w dni robocze 10:00–17:00 "
          "(kort {dc} TL), {ep} TL w pozostałych godzinach (kort {ec} TL), z VAT",
    "es": "{ap} TL por persona por 60 minutos jugando cuatro, todos los días antes de las 10:00 (pista {ac} TL); {dp} TL de "
          "lunes a viernes de 10:00 a 17:00 (pista {dc} TL); {ep} TL el resto del tiempo (pista {ec} TL), IVA incluido",
    "fr": "{ap} TL par personne pour 60 minutes à quatre, tous les jours avant 10\u00a0h (terrain {ac} TL)\u00a0; {dp} TL en "
          "semaine de 10\u00a0h à 17\u00a0h (terrain {dc} TL)\u00a0; {ep} TL le reste du temps (terrain {ec} TL), TVA comprise",
}

# Описание страницы цен для Google (meta description), только языки тем
DESC = {
    "en": "Padel in Antalya: at V7 Padel {p60} TL per person for 60 minutes when four play ({c60} TL per court). "
          "Prices for 90 minutes and 2 hours, splitting costs and booking.",
    "tr": "Antalya'da padel: V7 Padel'de dört kişilik oyunda 60 dakika kişi başı {p60} TL (kort {c60} TL). "
          "90 dakika ve 2 saat fiyatları, ücret paylaşımı ve rezervasyon.",
    "ru": "Падел в Анталье: в V7 Padel вчетвером {p60} TL с человека за 60 минут (корт {c60} TL). "
          "Цены за 90 минут и 2 часа, как делить оплату и бронировать.",
    "uk": "Падел в Анталії: у V7 Padel вчотирьох {p60} TL з людини за 60 хвилин (корт {c60} TL). "
          "Ціни за 90 хвилин і 2 години, як ділити оплату та бронювати.",
    "de": "Padel in Antalya: bei V7 Padel zu viert {p60} TL pro Person für 60 Minuten (Platz {c60} TL). "
          "Preise für 90 Minuten und 2 Stunden, Kostenteilung und Buchung.",
    "pl": "Padel w Antalyi: w V7 Padel w czwórkę {p60} TL od osoby za 60 minut (kort {c60} TL). "
          "Ceny za 90 minut i 2 godziny, dzielenie kosztów i rezerwacja.",
}
DESC_TWO = {
    "en": "Padel in Antalya: at V7 Padel from {dp} TL per person for 60 minutes when four play (weekdays before 17:00; "
          "from 17:00, at weekends and on public holidays {ep} TL). Court prices with VAT and booking.",
    "tr": "Antalya'da padel: V7 Padel'de dört kişilik oyunda 60 dakika kişi başı hafta içi 17:00'ye kadar {dp} TL, "
          "17:00'den itibaren, hafta sonları ve resmî tatillerde {ep} TL. KDV dahil kort fiyatları ve rezervasyon.",
    "ru": "Падел в Анталье: в V7 Padel вчетвером от {dp} TL с человека за 60 минут (будни до 17:00; с 17:00, "
          "в выходные и праздники {ep} TL). Цены корта с KDV и бронь.",
    "uk": "Падел в Анталії: у V7 Padel вчотирьох від {dp} TL з людини за 60 хвилин (будні до 17:00; з 17:00, "
          "у вихідні та свята {ep} TL). Ціни корту з KDV і бронювання.",
    "de": "Padel in Antalya: bei V7 Padel zu viert ab {dp} TL pro Person für 60 Minuten (Mo–Fr vor 17:00 Uhr; "
          "ab 17:00 Uhr, am Wochenende und an Feiertagen {ep} TL). Platzpreise inkl. MwSt. und Buchung.",
    "pl": "Padel w Antalyi: w V7 Padel w czwórkę od {dp} TL od osoby za 60 minut (dni robocze do 17:00; od 17:00, "
          "w weekendy i święta {ep} TL). Ceny kortu z VAT i rezerwacja.",
}

DESC_THREE = {  # владелец 28.12 (1016): у каждой цены с человека — цена корта рядом (Delivery 10:38)
    "en": "Padel in Antalya, V7 Padel, 60 min for four: {ap} TL per person (court {ac}) before 10:00 daily, "
          "{dp} TL (court {dc}) weekdays 10–17, {ep} TL (court {ec}) other times. VAT incl.",
    "tr": "Antalya'da padel, V7 Padel, 60 dk dört kişi: kişi başı her gün 10:00'a kadar {ap} TL (kort {ac}), "
          "hafta içi 10–17 {dp} TL (kort {dc}), diğer saatlerde {ep} TL (kort {ec}). KDV dahil.",
    "ru": "Падел в Анталье, V7 Padel, 60 мин вчетвером: {ap} TL с человека (корт {ac}) до 10:00 каждый день, "
          "{dp} TL (корт {dc}) в будни 10–17, {ep} TL (корт {ec}) в остальное время. С KDV.",
    "uk": "Падел в Анталії, V7 Padel, 60 хв учотирьох: {ap} TL з людини (корт {ac}) до 10:00 щодня, "
          "{dp} TL (корт {dc}) у будні 10–17, {ep} TL (корт {ec}) в інший час. З KDV.",
    "de": "Padel in Antalya, V7 Padel, 60 Min. zu viert: {ap} TL p. P. (Platz {ac}) täglich vor 10 Uhr, "
          "{dp} TL (Platz {dc}) Mo–Fr 10–17 Uhr, {ep} TL (Platz {ec}) sonst. Inkl. MwSt.",
    "pl": "Padel w Antalyi, V7 Padel, 60 min w czwórkę: {ap} TL od osoby (kort {ac}) codziennie do 10:00, "
          "{dp} TL (kort {dc}) w dni robocze 10–17, {ep} TL (kort {ec}) w pozostałe godziny. Z VAT.",
}


def _fields(pricing, lang):
    check(pricing)
    f = {}
    for m in _MINUTES:
        f[f"p{m}"] = _n(pricing[f"court_{m}_pp"], lang)
        f[f"c{m}"] = _n(pricing[f"court_{m}"], lang)
    if court_prices.two_prices(pricing):
        f.update(dp=_n(pricing["court_60_day_pp"], lang), dc=_n(pricing["court_60_day"], lang),
                 ep=_n(pricing["court_60_pp"], lang), ec=_n(pricing["court_60"], lang))
    if court_prices.three_prices(pricing):
        f.update(ap=_n(pricing["court_60_early_pp"], lang), ac=_n(pricing["court_60_early"], lang))
    return f


def line(lang, pricing):
    """Строка цены для главной, карточки клуба и llms.txt. Нет данных — пустая строка."""
    if not pricing:
        return ""
    tpl = (LINE_THREE if court_prices.three_prices(pricing) else
           LINE_TWO if court_prices.two_prices(pricing) else LINE)
    return tpl.get(lang, tpl["en"]).format(**_fields(pricing, lang))


def desc(lang, pricing):
    """Описание страницы цен для Google; None — оставить описание темы."""
    if not pricing or lang not in DESC:
        return None
    tpl = (DESC_THREE if court_prices.three_prices(pricing) else
           DESC_TWO if court_prices.two_prices(pricing) else DESC)
    return tpl[lang].format(**_fields(pricing, lang))
