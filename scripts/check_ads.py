#!/usr/bin/env python3
"""Проверка длины строк. Формат файла: тип<TAB>текст, по строке на элемент."""
import sys

LIMITS = {
    "g-h": 30, "g-d": 90, "g-path": 15,          # Google: заголовок, описание, путь
    "g-link": 25, "g-note": 25,                   # Google: дополнительная ссылка, уточнение
    "y-h": 56, "y-h2": 30, "y-t": 81,                         # Директ: заголовок, текст
    "y-link": 30, "y-linkd": 60, "y-note": 25,   # Директ: ссылка, её описание, уточнение
}
WORD = {"y-h": 22, "y-h2": 22, "y-t": 23}
PUNCT = '.,«»":;!'  # список из новости Яндекса 2017 г.; до 15 таких знаков сверх лимита


def size(kind, text):
    if kind not in ("y-t", "y-h2"):
        return len(text)
    return len(text) - min(15, sum(c in PUNCT for c in text))


def main():
    if len(sys.argv) != 2:
        sys.exit("Запуск: check_ads.py файл.tsv. Типы: " + ", ".join(LIMITS))
    bad = seen = 0
    try:
        with open(sys.argv[1], encoding="utf-8-sig") as f:
            lines = f.readlines()
    except (OSError, UnicodeDecodeError):
        sys.exit("Файл не найден или не в UTF-8")
    for i, line in enumerate(lines, 1):
        line = line.rstrip("\r\n")
        if not line.strip():
            continue
        kind, sep, text = line.partition("\t")
        seen += 1
        if not sep or kind not in LIMITS or not text.strip():
            bad += 1
            print(f"{i}: неверный формат или тип: {line}")
        elif size(kind, text) > LIMITS[kind]:
            bad += 1
            print(f"{i}: {kind} {size(kind, text)}/{LIMITS[kind]}: {text}")
        elif kind in WORD and max(map(len, text.split())) > WORD[kind]:
            bad += 1
            print(f"{i}: {kind}, слово длиннее {WORD[kind]}: {text}")
    if not seen:
        sys.exit("Файл пустой")
    print(f"Проверено: {seen}, ошибок: {bad}")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
