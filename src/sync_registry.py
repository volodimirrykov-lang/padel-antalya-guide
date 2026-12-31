#!/usr/bin/env python3
"""Sync фактов V7 из canonical registry → clubs_data.json сателлита.

Правило SSoT: цена/телефон/часы/адрес меняются в registry — сателлит не должен врать старое.
Синкаются только машинные поля; художественные описания (courts wording EN) остаются ручными,
но валидируются против registry (courts_count). Расхождение художественного текста ≠ падение:
пишем WARN в stdout (weekly_refresh перешлёт в лог).

Запуск: перед build.py в weekly_refresh.sh
"""
import json, os, sys
from pathlib import Path

REG = Path(os.environ.get("V7_REGISTRY") or "/home/user/projects/v7padel-site/data/clubs/registry.json")
CD = Path(__file__).parent / "clubs_data.json"

reg = json.load(open(REG))
club = next(c for c in reg["clubs"] if c["club_id"] == "v7-antalya-1")
data = json.load(open(CD))
v7 = next(c for c in data["clubs"] if "V7" in c["name"])

changed = []

def set_field(key, value):
    if v7.get(key) != value:
        changed.append(f"{key}: {v7.get(key)!r} -> {value!r}")
        v7[key] = value

# телефон / адрес / часы
set_field("phone", club["contacts"]["phone"])
set_field("address", club["identity"]["address"])
# 12.07: канон часов = facility.hours (Olya 07.07: 07:00-00:00), НЕ sales.hours —
# старый код с fallback "08:00" молча держал сателлит на протухших часах
# 05.09: часы берём НА ДАТУ из working_hours.periods, а не строкой facility.hours.
# Повод: владелец сменил режим на 08:00-00:00 с 07.09, строку в реестре обновили 05.09 —
# и сателлит на ближайшем прогоне опубликовал бы «с 08:00», пока клуб ещё открыт с 07:00.
# Строка facility.hours осталась запасным путём, если периодов нет.
import datetime as _dt
_fac = club.get("facility", {})
_today = _dt.date.today()
_cur = None
for _per in (_fac.get("working_hours") or {}).get("periods") or []:
    try:
        _frm = _dt.date.fromisoformat(_per["from"])
    except Exception:
        continue
    _to = _per.get("to")
    if _frm <= _today and (not _to or _today <= _dt.date.fromisoformat(_to)):
        _cur = _per
hours = (f"{_cur['open']}-{_cur['close']}" if _cur
         else (_fac.get("hours") or club.get("sales", {}).get("hours") or ""))
m = __import__("re").match(r"(\d{2}:\d{2})-(\d{2}:\d{2})", str(hours))
if m:
    set_field("hours", f"{m.group(1)}–{m.group(2)} daily")
else:
    print(f"WARN: facility.hours нераспознан ({hours!r}) — hours не синкнут", file=sys.stderr)

# цена из pricing_TRY
p = club["pricing_TRY"]
# сумма с человека — ровно цена корта на четверых, иначе на сайте разойдутся две цифры
# (обещание Acceptance 25.12; владелец 25.12 20:57: «500 с человека, ниже 2000»)
for _k in ("court_60min", "court_90min", "court_120min"):
    for _v in (p.get(_k) or {}, (p.get(_k) or {}).get("daytime") or {}):
        if _v.get("per_court") is not None and (_v.get("per_person") is None or int(_v["per_person"]) * 4 != int(_v["per_court"])):
            sys.exit(f"{_k}: per_person {_v.get('per_person')} × 4 ≠ per_court {_v['per_court']} в registry — цены гида не трогаю")
price = (f"{p['court_60min']['per_court']} TL / 60 min "
         f"(≈{p['court_60min']['per_person']} TL pp for four), "
         f"{p['court_90min']['per_court']} TL / 90 min, "
         f"{p['court_120min']['per_court']} TL / 2h")
# с 2027 года у корта две цены: дневная лежит в daytime (будни до _until_hour), основная — вечер и выходные
KEYS = {"60": "court_60min", "90": "court_90min", "120": "court_120min"}
day = {m: p[k].get("daytime") for m, k in KEYS.items()}
two = all(isinstance(v, dict) and v.get("per_court") and v.get("per_person") for v in day.values())
if any("daytime" in p[k] for k in KEYS.values()) and not two:
    sys.exit("daytime в registry заполнен не на все длительности — цены гида не трогаю")
if two and {v.get("_until_hour") for v in day.values()} != {17}:
    sys.exit("дневная цена в registry не до 17:00, а тексты гида написаны под 17:00 — цены не трогаю")
# день начала цены обязан стоять рядом с ней: следующий после последнего дня прежней
start = None
if two:
    last = {(p[k].get("_previous") or {}).get("last_day") for k in KEYS.values()}
    try:
        (last_day,) = last
        start = _dt.date.fromisoformat(last_day) + _dt.timedelta(days=1)
    except (TypeError, ValueError):
        sys.exit("в registry нет единого последнего дня прежней цены корта — дату начала взять неоткуда, цены не трогаю")
    if _today < start:
        sys.exit(f"новая цена корта действует с {start:%d.%m.%Y}, сегодня ещё прежняя — цены не трогаю")
# с 01.01.2027 у корта третья цена — утренняя (Демид 28.12 09:58, формат Dev 10:04): блок early у каждой
# длительности, до _until_hour каждый день (_days=daily). _last_day — только пометка: сама цена не отключается (Dev 10:06).
# Блок неполный, не до 10:00 или не ежедневный — тексты гида написаны не под него: утреннюю цену не называем.
early = {m: p[k].get("early") for m, k in KEYS.items()}
three = two and all(isinstance(v, dict) and v.get("per_court") and v.get("per_person") for v in early.values())
if any("early" in p[k] for k in KEYS.values()) and not three:
    sys.exit("early в registry заполнен не на все длительности (или нет дневной цены) — цены гида не трогаю")
if three:
    if {v.get("_until_hour") for v in early.values()} != {10} or {v.get("_days") for v in early.values()} != {"daily"}:
        sys.exit("утренняя цена в registry не «до 10:00 каждый день», а тексты гида написаны под неё — цены не трогаю")
    for _m, _v in early.items():
        # Codex P3 (#58): int() пропустил бы 400.5 — только положительные целые (bool не число)
        if not all(type(_v.get(f)) is int and _v[f] > 0 for f in ("per_person", "per_court")):
            sys.exit(f"early {_m}: per_person/per_court не положительные целые ({_v.get('per_person')!r}, {_v.get('per_court')!r}) — цены гида не трогаю")
        if _v["per_person"] * 4 != _v["per_court"]:
            sys.exit(f"early {_m}: per_person {_v['per_person']} × 4 ≠ per_court {_v['per_court']} — цены гида не трогаю")
if three:
    price = (f"{early['60']['per_court']} TL / 60 min before 10:00 every day, "
             f"{day['60']['per_court']} TL weekdays 10:00–17:00, "
             f"{p['court_60min']['per_court']} TL at other times "
             f"({early['60']['per_person']} / {day['60']['per_person']} / {p['court_60min']['per_person']} TL pp for four); "
             f"90 min {early['90']['per_court']} / {day['90']['per_court']} / {p['court_90min']['per_court']} TL, "
             f"2h {early['120']['per_court']} / {day['120']['per_court']} / {p['court_120min']['per_court']} TL, VAT included, from {start:%d.%m.%Y}")
elif two:
    price = (f"{day['60']['per_court']} TL / 60 min weekdays before 17:00, "
             f"{p['court_60min']['per_court']} TL evenings and weekends "
             f"({day['60']['per_person']} / {p['court_60min']['per_person']} TL pp for four); "
             f"90 min {day['90']['per_court']} / {p['court_90min']['per_court']} TL, "
             f"2h {day['120']['per_court']} / {p['court_120min']['per_court']} TL, VAT included, from {start:%d.%m.%Y}")
set_field("price", price)

# структурные цены для авто-таблицы на странице цен (build.py, price-топик).
# Отдельными полями, а не строкой: таблица рендерится из чисел, при смене прайса
# в registry обновится сама следующим build'ом.
pricing = {
    "court_60": p["court_60min"]["per_court"], "court_60_pp": p["court_60min"]["per_person"],
    "court_90": p["court_90min"]["per_court"], "court_90_pp": p["court_90min"]["per_person"],
    "court_120": p["court_120min"]["per_court"], "court_120_pp": p["court_120min"]["per_person"],
}
if two:
    for m in KEYS:
        pricing[f"court_{m}_day"] = day[m]["per_court"]
        pricing[f"court_{m}_day_pp"] = day[m]["per_person"]
    pricing["valid_from"] = f"{start:%d.%m.%Y}"
if three:
    for m in KEYS:
        pricing[f"court_{m}_early"] = early[m]["per_court"]
        pricing[f"court_{m}_early_pp"] = early[m]["per_person"]
set_field("pricing", pricing)

# все действующие цены V7 (₺) — для src/check_prices.py: сумма рядом с ₺/TL на собранной странице
# или в src/topics.json должна быть среди них, иначе коммит не проходит (Security 25.12).
# Снятые блоки (_superseded) и служебные ключи (_*) не берём; значения меньше 100 — количества и минуты.
def _price_points(o, out):
    if isinstance(o, dict):
        if o.get("_superseded"):
            return out
        for k, v in o.items():
            if not k.startswith("_"):
                _price_points(v, out)
    elif isinstance(o, list):
        for v in o:
            _price_points(v, out)
    elif isinstance(o, (int, float)) and not isinstance(o, bool) and o >= 100:
        out.add(int(o))
    return out

set_field("price_points", sorted(_price_points(p, set())))

# instagram
ig = club["contacts"].get("instagram_main", "").lstrip("@")
if ig:
    set_field("instagram", ig)

# валидация художественного описания кортов против registry
# 05.09: courts_count в реестре НЕТ — есть список courts_ids (тот же дефект, что ловил
# story_free_slots 30.08). Из-за KeyError синк падал ЦЕЛИКОМ, и сателлит переставал
# обновляться молча — данные в src/data стояли с последнего удачного прогона.
_f = club["facility"]
cc = _f.get("courts_count") or len(_f.get("courts_ids") or [])
if not cc:
    sys.exit("в реестре нет ни courts_count, ни courts_ids — не выдумываю число кортов")
if str(cc) not in v7.get("courts", ""):
    print(f"WARN: courts wording не содержит courts_count={cc} из registry — проверь руками: {v7.get('courts')}", file=sys.stderr)
# запрещённые формулировки не должны просочиться
for bad in ("climate-controlled", "air-conditioned courts", "indoor courts"):
    if bad in json.dumps(data):
        print(f"WARN: запрещённая формулировка '{bad}' в clubs_data!", file=sys.stderr)

if changed:
    json.dump(data, open(CD, "w"), ensure_ascii=False, indent=1)
    print("synced from registry:")
    for c in changed:
        print("  " + c)
else:
    print("registry sync: расхождений нет")
