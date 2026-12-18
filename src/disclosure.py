"""Строка раскрытия владельца гида: вверху каждой страницы, до заголовка (sezon-3m-06, этап 5).

Основа — заключение Legal 261204-0930-de000c §2.2 (ru, en, tr); uk/de/pl/fr/es — перевод CMO с en,
слово «реклама» не смягчено (CMO docs/sezon3m/guide-disclosure-line-8lang_2026-12-15.md, 7717307).
Владелец 18.12.2026 согласовал вариант (a) вопроса 261215-2102-9298de: текст Legal сейчас на всех языках,
кроме tr; на tr — английская строка до вычитки местным юристом (PENDING_LAWYER).
Язык без своей строки получает en: строка не пропадает ни на одной странице.
"""
from html import escape

DISCLOSURE = {
    "en": "This guide is run by the V7 Padel Antalya team. V7 Padel Antalya is one of the clubs listed; "
          "we mark it as “our club”. This is promotional content by the club.",
    "ru": "Гид ведёт команда V7 Padel Antalya. V7 Padel Antalya — один из клубов, описанных в гиде; "
          "свой клуб мы помечаем как «наш клуб». Это рекламный материал клуба.",
    "tr": "Bu rehber V7 Padel Antalya ekibi tarafından hazırlanmaktadır. V7 Padel Antalya, rehberde yer alan "
          "kulüplerden biridir ve “kendi kulübümüz” olarak işaretlenmiştir. Bu içerik reklam niteliğindedir.",
    "uk": "Гід веде команда V7 Padel Antalya. V7 Padel Antalya — один із клубів, описаних у гіді; "
          "свій клуб ми позначаємо як «наш клуб». Це рекламний матеріал клубу.",
    "de": "Dieser Guide wird vom Team von V7 Padel Antalya betrieben. V7 Padel Antalya ist einer der "
          "vorgestellten Clubs; wir kennzeichnen ihn als „unser Club“. Dies ist Werbung des Clubs.",
    "pl": "Ten przewodnik prowadzi zespół V7 Padel Antalya. V7 Padel Antalya jest jednym z opisanych klubów; "
          "oznaczamy go jako „nasz klub”. To materiał reklamowy klubu.",
    "fr": "Ce guide est géré par l’équipe de V7 Padel Antalya. V7 Padel Antalya fait partie des clubs "
          "présentés ; nous le signalons comme « notre club ». Il s’agit d’un contenu publicitaire du club.",
    "es": "Esta guía la gestiona el equipo de V7 Padel Antalya. V7 Padel Antalya es uno de los clubes "
          "incluidos; lo marcamos como «nuestro club». Este es un contenido publicitario del club.",
}

# Текст есть, но юристом не вычитан: страница показывает en. После вычитки — убрать язык отсюда и пересобрать.
PENDING_LAWYER = {"tr"}

STYLE = ("font-size:13px;line-height:1.45;margin:0 0 10px;padding:6px 10px;border-radius:6px;"
         "background:rgba(255,255,255,.14);border:1px solid rgba(127,127,127,.35)")


def _shown_lang(lang):
    """Язык, на котором показываем строку и метку: невычитанный и неизвестный — en."""
    return lang if lang in DISCLOSURE and lang not in PENDING_LAWYER else "en"


def disclosure_html(lang):
    """<p class="v7-disclosure"> на языке страницы; невычитанный или неизвестный язык — en (с lang="en")."""
    shown = _shown_lang(lang)
    attr = "" if shown == lang else f' lang="{shown}"'
    return f'<p class="v7-disclosure" role="note"{attr} style="{STYLE}">{escape(DISCLOSURE[shown], quote=False)}</p>'


# Метка «наш клуб» на карточке V7 — строка выше обещает её (CMO 15.12 21:05, PR #3).
OUR_CLUB = {"en": "Our club", "tr": "Kendi kulübümüz", "ru": "Наш клуб", "uk": "Наш клуб",
            "de": "Unser Club", "pl": "Nasz klub", "fr": "Notre club", "es": "Nuestro club"}


def our_club_tag(lang):
    """Бейдж для карточки своего клуба: на том же языке, что и строка раскрытия, которая его обещает."""
    text = OUR_CLUB[_shown_lang(lang)]
    return (f'<span class="tag v7-our-club" style="background:#0a7e7b;color:#fff">'
            f'{escape(text, quote=False)}</span>')
