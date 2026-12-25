"""Поля карточки клуба на языке страницы (hub-agents 25.12 21:20, слово владельца 20:36:
«перевод нужен на всех языках и страницах»).

Исходник — английские строки clubs_data.json (courts, type, booking), их ведут руками и
sync_registry; перевод ищется по точной английской строке. Нет перевода — английский
(строка не пропадает), а tests/test_club_i18n.py падает, пока перевод не добавлен.
Часы («08:00–23:30 daily») синкаются из реестра: диапазон берём из строки, слово — отсюда.
"""
import re

LANGS = ("tr", "ru", "uk", "de", "pl", "es", "fr")

TEXT = {
    "4 panoramic (3 open-sided roofed — shade & rain cover with natural airflow, not a sealed air-conditioned hall; 1 open-air)": {
        "tr": "4 panoramik kort (3'ü üstü kapalı, yanları açık — gölge ve yağmurdan koruma, doğal hava akışı; klimalı kapalı salon değil; 1 açık hava)",
        "ru": "4 панорамных (3 под крышей с открытыми боками — тень и защита от дождя, естественное проветривание, это не закрытый зал с кондиционером; 1 под открытым небом)",
        "uk": "4 панорамні (3 під дахом з відкритими боками — тінь і захист від дощу, природне провітрювання, це не закритий зал із кондиціонером; 1 просто неба)",
        "de": "4 Panoramaplätze (3 überdacht mit offenen Seiten — Schatten und Regenschutz, natürliche Belüftung, keine geschlossene klimatisierte Halle; 1 im Freien)",
        "pl": "4 korty panoramiczne (3 zadaszone z otwartymi bokami — cień i ochrona przed deszczem, naturalny przewiew, to nie zamknięta klimatyzowana hala; 1 odkryty)",
        "es": "4 panorámicas (3 cubiertas con laterales abiertos — sombra y protección contra la lluvia, ventilación natural, no es un pabellón cerrado con aire acondicionado; 1 al aire libre)",
        "fr": "4 panoramiques (3 couverts, aux côtés ouverts — ombre et abri contre la pluie, aération naturelle, pas une salle fermée climatisée ; 1 en plein air)"},
    "2 outdoor padel + 1 pickleball": {
        "tr": "2 açık padel kortu + 1 pickleball kortu", "ru": "2 открытых падел-корта + 1 для пиклбола",
        "uk": "2 відкриті падел-корти + 1 для піклболу", "de": "2 Padelplätze im Freien + 1 Pickleballplatz",
        "pl": "2 odkryte korty do padla + 1 do pickleballa", "es": "2 pistas de pádel al aire libre + 1 de pickleball",
        "fr": "2 terrains de padel en plein air + 1 de pickleball"},
    "covered and outdoor courts across 3 locations": {
        "tr": "3 tesiste üstü kapalı ve açık kortlar", "ru": "крытые и открытые корты на 3 площадках",
        "uk": "криті та відкриті корти на 3 майданчиках", "de": "überdachte Plätze und Außenplätze an 3 Standorten",
        "pl": "korty zadaszone i odkryte w 3 lokalizacjach", "es": "pistas cubiertas y al aire libre en 3 sedes",
        "fr": "terrains couverts et en plein air sur 3 sites"},
    "Roofed + Outdoor": {
        "tr": "Üstü kapalı + açık", "ru": "Под крышей + открытый", "uk": "Під дахом + відкритий",
        "de": "Überdacht + im Freien", "pl": "Zadaszone + odkryty", "es": "Cubiertas + al aire libre",
        "fr": "Couverts + plein air"},
    "Outdoor": {
        "tr": "Açık", "ru": "Открытые", "uk": "Відкриті", "de": "Im Freien", "pl": "Odkryte",
        "es": "Al aire libre", "fr": "Plein air"},
    "Covered + Outdoor": {
        "tr": "Üstü kapalı + açık", "ru": "Крытые + открытые", "uk": "Криті + відкриті", "de": "Überdacht + im Freien",
        "pl": "Zadaszone + odkryte", "es": "Cubiertas + al aire libre", "fr": "Couverts + plein air"},
    "Matchpoint app / WhatsApp": {
        "tr": "Matchpoint uygulaması / WhatsApp", "ru": "приложение Matchpoint / WhatsApp",
        "uk": "застосунок Matchpoint / WhatsApp", "de": "Matchpoint-App / WhatsApp",
        "pl": "aplikacja Matchpoint / WhatsApp", "es": "app Matchpoint / WhatsApp",
        "fr": "application Matchpoint / WhatsApp"},
    "BallBall app": {
        "tr": "BallBall uygulaması", "ru": "приложение BallBall", "uk": "застосунок BallBall",
        "de": "BallBall-App", "pl": "aplikacja BallBall", "es": "app BallBall", "fr": "application BallBall"},
    "online — booking.padelpark.tr": {
        "tr": "online — booking.padelpark.tr", "ru": "онлайн — booking.padelpark.tr",
        "uk": "онлайн — booking.padelpark.tr", "de": "online — booking.padelpark.tr",
        "pl": "online — booking.padelpark.tr", "es": "en línea — booking.padelpark.tr",
        "fr": "en ligne — booking.padelpark.tr"},
}

DAILY = {"en": "daily", "tr": "her gün", "ru": "ежедневно", "uk": "щодня", "de": "täglich",
         "pl": "codziennie", "es": "todos los días", "fr": "tous les jours"}
FIELDS = ("courts", "type", "booking")


def field(club, key, lang):
    """Поле карточки на языке страницы; нет перевода — английский исходник."""
    v = club.get(key) or ""
    if key == "hours":
        m = re.fullmatch(r"(\d{2}:\d{2}[–-]\d{2}:\d{2}) daily", v)
        return f"{m.group(1)} {DAILY.get(lang, DAILY['en'])}" if m else v
    return TEXT.get(v, {}).get(lang, v)
