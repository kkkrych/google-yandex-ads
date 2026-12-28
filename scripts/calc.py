#!/usr/bin/env python3
"""Расчёты для рекламы: цена заявки, подписка, магазин и вероятность нуля заявок."""
import argparse
import math


def num(s):
    """Понимает «2%», «1 000», «2,5»."""
    try:
        v = float("".join(s.split()).rstrip("%").replace(",", "."))
    except ValueError:
        raise argparse.ArgumentTypeError(f"не число: {s}")
    if not (math.isfinite(v) and v > 0):
        raise argparse.ArgumentTypeError("нужно число больше 0")
    return v


def pct(s):
    v = num(s)
    if v > 100:
        raise argparse.ArgumentTypeError("нужно число не больше 100")
    return v / 100


pos = num


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    z = sub.add_parser("zayavka", help="допустимая и ожидаемая цена заявки")
    z.add_argument("--pribyl", type=pos, required=True, help="прибыль с продажи до рекламы")
    z.add_argument("--prodazhi", type=pct, required=True, help="%% заявок, ставших продажами")
    z.add_argument("--klik", type=pos, required=True, help="цена клика")
    z.add_argument("--dolya", type=pct, required=True, help="%% кликов, ставших заявками")
    z.add_argument("--byudzhet", type=pos, help="бюджет в месяц")
    d = sub.add_parser("podpiska", help="то же для подписки")
    d.add_argument("--platezh", type=pos, required=True, help="платёж в месяц")
    d.add_argument("--marzha", type=pct, required=True, help="%% маржи")
    d.add_argument("--srok", type=pos, required=True, help="средний срок жизни клиента, мес.")
    d.add_argument("--prodazhi", type=pct, required=True, help="%% заявок, ставших клиентами")
    d.add_argument("--klik", type=pos, required=True, help="цена клика")
    d.add_argument("--dolya", type=pct, required=True, help="%% кликов, ставших заявками")
    d.add_argument("--byudzhet", type=pos, help="бюджет в месяц")
    m = sub.add_parser("magazin", help="доля расходов и окупаемость магазина")
    m.add_argument("--vyruchka", type=pos, required=True)
    m.add_argument("--rashod", type=pos, required=True)
    m.add_argument("--marzha", type=pct, required=True, help="%% маржи")
    n = sub.add_parser("nol", help="вероятность получить ноль заявок случайно")
    n.add_argument("--kliki", type=int, required=True)
    n.add_argument("--dolya", type=pct, required=True, help="ожидаемый %% кликов, ставших заявками")
    a = p.parse_args()

    if a.cmd in ("zayavka", "podpiska"):
        profit = a.pribyl if a.cmd == "zayavka" else a.platezh * a.marzha * a.srok
        if a.cmd == "podpiska":
            print(f"Прибыль с клиента за весь срок: {profit:.2f}")
        limit, cost = profit * a.prodazhi, a.klik / a.dolya
        goal = limit / 2
        print(f"Предел цены заявки (безубыточность): {limit:.2f}")
        print(f"Рабочая цель (половина предела, ориентир): {goal:.2f}")
        print(f"Ожидаемая цена заявки: {cost:.2f}")
        print(f"Цена клика: по цели {goal * a.dolya:.2f}, предел {limit * a.dolya:.2f}")
        print("Сходится с запасом" if cost <= goal else
              "Ниже предела, но выше рабочей цели: запас меньше, проверить допущения" if cost < limit and not math.isclose(cost, limit) else
              "Ровно в ноль: заработка нет" if math.isclose(cost, limit) else
              "Не сходится: заявка дороже предела")
        if a.cmd == "podpiska":
            print(f"Клиент окупится через {cost / a.prodazhi / (a.platezh * a.marzha):.1f} мес.")
        if a.byudzhet:
            leads = a.byudzhet / cost
            print(f"За месяц: ~{a.byudzhet / a.klik:.0f} кликов, "
                  f"~{leads:.1f} заявок, ~{leads * a.prodazhi:.1f} продаж")
    elif a.cmd == "magazin":
        print(f"Доля расходов: {a.rashod / a.vyruchka * 100:.1f}%, окупаемость {a.vyruchka / a.rashod * 100:.0f}%")
        print(f"Ноль: доля {a.marzha * 100:.1f}%, окупаемость {100 / a.marzha:.0f}%")
        print(f"Рабочая цель (половина маржи, ориентир): доля {a.marzha * 50:.1f}%, окупаемость {200 / a.marzha:.0f}%")
        print(f"Прибыль после рекламы: {a.vyruchka * a.marzha - a.rashod:.2f}")
        print("Категории с разной маржой считать отдельно")
    else:
        if a.kliki < 0:
            p.error("--kliki не может быть меньше нуля")
        chance = (1 - a.dolya) ** a.kliki
        print(f"Ожидалось заявок: {a.kliki * a.dolya:.1f}")
        print(f"Вероятность нуля случайно: {chance * 100:.1f}%")
        print("Рано делать вывод" if chance > 0.05 else "Случайностью объяснить трудно: проверить запросы, страницу, учёт и само ожидание")


if __name__ == "__main__":
    main()
