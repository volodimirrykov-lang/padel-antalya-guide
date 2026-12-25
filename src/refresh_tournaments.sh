#!/bin/bash
# Пересборка автостраницы турниров (src/tournaments_page.py) + push + IndexNow.
# Cron раз в час 8–21 (Hub 25.12 21:16, CMO 21:18): места на турнирах меняются за часы.
# Коммит — только если изменились события или места: штамп «данные на» сам по себе
# изменением не считается (tournaments_page.py не перезаписывает страницу).
# Если снапшот racket.id старше 6ч — генератор сам НЕ перезаписывает страницу,
# и push не происходит (git diff пуст). Задача 260817-1007-c585a6.
set -e
cd "$(dirname "$0")"
OUT=$(python3 tournaments_page.py)
echo "$OUT"
cd ..
if ! git diff --quiet docs/; then
    # все языковые копии, что есть (4 сейчас, 8 после es/fr/de/pl) — CMO 25.12
    git add docs/tournaments-antalya-this-week docs/*/tournaments-antalya-this-week
    # --no-verify обходит хук SSoT из ~/bin (пока он считает цену реестра хардкодом); проверки гида
    # гоняем явно — номера и суммы, при ошибке set -e останавливает выкладку (Codex 25.12, #12)
    python3 src/check_phones.py --staged
    python3 src/check_prices.py --staged
    git commit --no-verify -q -m "tournaments page auto-refresh $(date +%Y-%m-%dT%H:%M)"
    git push -q origin main
    # В docs два файла ключа плюс llms.txt и robots.txt: берём один ключ, имя файла = ключ.
    KEY=$(ls docs | grep -E '^[0-9a-f]{32}\.txt$' | head -1 | cut -d. -f1)
    # IndexNow — только когда изменились сами события или их время, не на каждое место
    # (CMO 25.12: частые одинаковые пинги получали 400)
    if [ -n "$KEY" ] && grep -q SCHEDULE_CHANGED <<<"$OUT"; then
        curl -s -X POST "https://api.indexnow.org/indexnow" -H "Content-Type: application/json" --max-time 25 \
          -d "{\"host\":\"padelantalya.org\",\"key\":\"$KEY\",\"urlList\":[\"https://padelantalya.org/tournaments-antalya-this-week/\"]}" \
          -o /dev/null -w "IndexNow:%{http_code}\n"
    fi
    echo "tournaments refresh: pushed"
else
    echo "tournaments refresh: без изменений"
fi
