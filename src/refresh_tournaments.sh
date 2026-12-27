#!/bin/bash
# Пересборка автостраницы турниров (src/tournaments_page.py) + push + IndexNow.
# Cron раз в час 07–22 (Hub 27.12 10:40; было 3 раза в день): страница и docs/tournaments.json для v7padel.com живые,
# протухшие данные хуже отсутствия страницы. Публикация только при изменении (git diff пуст — пуша нет).
# Если снапшот racket.id старше 6ч — генератор сам НЕ перезаписывает страницу,
# и push не происходит (git diff пуст). Задача 260817-1007-c585a6.
set -e
# у cron PATH=/usr/bin:/bin — без этого хук молча пропускает gitleaks и pd-gate
export PATH="$HOME/bin:/usr/local/bin:$PATH"
cd "$(dirname "$0")"
python3 tournaments_page.py
# 8 главных «Открытки»: игры недели вписаны в HTML, без пересборки к 31.12 останутся одни прошедшие
# (predvypusk п.154). Снимок старше 6 ч — build_home сам ничего не пишет.
PYTHONDONTWRITEBYTECODE=1 python3 otkrytka/build_home.py ../docs --release
cd ..
if ! git diff --quiet HEAD -- docs/ || [ -n "$(git ls-files --others --exclude-standard docs/otk docs/tournaments.json)" ]; then  # с HEAD: после отказа хука файлы уже в индексе (Dev 27.12)
    git add docs/tournaments-antalya-this-week docs/tr/tournaments-antalya-this-week \
            docs/ru/tournaments-antalya-this-week docs/uk/tournaments-antalya-this-week \
            docs/index.html docs/{tr,ru,de,es,fr,uk,pl}/index.html docs/otk
    [ -f docs/tournaments.json ] && git add docs/tournaments.json   # снимок старше 6 ч до первого файла — его нет (Dev P3)
    # Хуки коммита работают (27.12: --no-verify снят — хук SSoT больше не путает цену реестра с хардкодом;
    # проверено на пересборке турниров и недельной). Проверки гида гоняем и явно: понятная ошибка до коммита.
    python3 src/check_phones.py --staged
    python3 src/check_prices.py --staged
    git commit -q -m "tournaments page auto-refresh $(date +%Y-%m-%dT%H:%M)"
    git push -q origin main
    # В docs два файла ключа плюс llms.txt и robots.txt: берём один ключ, имя файла = ключ.
    KEY=$(ls docs | grep -E '^[0-9a-f]{32}\.txt$' | head -1 | cut -d. -f1)
    if [ -n "$KEY" ]; then
        curl -s -X POST "https://api.indexnow.org/indexnow" -H "Content-Type: application/json" --max-time 25 \
          -d "{\"host\":\"padelantalya.org\",\"key\":\"$KEY\",\"urlList\":[\"https://padelantalya.org/tournaments-antalya-this-week/\"]}" \
          -o /dev/null -w "IndexNow:%{http_code}\n"
    fi
    echo "tournaments refresh: pushed"
else
    echo "tournaments refresh: без изменений"
fi
