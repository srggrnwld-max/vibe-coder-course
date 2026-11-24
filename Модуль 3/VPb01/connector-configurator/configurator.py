"""Учебный конфигуратор конструкций из силовых коннекторов.

Программа рассчитывает предварительный комплект коннекторов и раскладку
бруса 100x100 мм для односкатного навеса или бытовки.

Используется только стандартная библиотека Python. Названия и цены
товаров загружаются из catalog.json, лежащего рядом со скриптом.
Фотография-референс не анализируется: пользователь сам подтверждает тип
конструкции ответом на вопрос программы.

Запуск: python configurator.py
"""

import json
import math
import sys
from pathlib import Path

CATALOG_PATH = Path(__file__).resolve().with_name("catalog.json")

# Артикулы зафиксированы правилами подбора. Названия и цены берём только
# из каталога, поэтому в коде нет ни одной цены.
LOWER_CUP = "02285"
TRIPLE = "02286"
QUAD = "02287"
QUINT = "02288"
DOUBLE = "02394"
TEE = "02301"
RAFTER_FIX = "02291"

REQUIRED_CODES = (
    LOWER_CUP, TRIPLE, QUAD, QUINT, DOUBLE, TEE,
    RAFTER_FIX, "02290", "02289",
)

KIND_SHED = "бытовка"
KIND_CANOPY = "навес"

FRAME_SECTION = "100×100 мм"
RAFTER_SECTION = "50×150 мм"  # учебное допущение: сечение стропил принято 50×150 мм


# ---------------------------------------------------------------------------
# Каталог
# ---------------------------------------------------------------------------

def load_catalog():
    """Читает catalog.json и возвращает (товары, обозначение валюты)."""
    try:
        with CATALOG_PATH.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except FileNotFoundError:
        sys.exit("Не найден каталог: {}".format(CATALOG_PATH))
    except OSError as exc:
        sys.exit("Не удалось прочитать catalog.json: {}".format(exc))
    except json.JSONDecodeError as exc:
        sys.exit("Некорректный JSON в catalog.json: {}".format(exc))

    items = data.get("items")
    if not isinstance(items, dict):
        sys.exit("В catalog.json отсутствует раздел 'items'.")

    for code in REQUIRED_CODES:
        item = items.get(code)
        if not isinstance(item, dict):
            sys.exit("В каталоге отсутствует позиция {}.".format(code))
        if not isinstance(item.get("name"), str) or not item["name"].strip():
            sys.exit("У позиции {} нет названия.".format(code))
        price = item.get("price")
        if isinstance(price, bool) or not isinstance(price, (int, float)) or price < 0:
            sys.exit("У позиции {} некорректная цена.".format(code))

    return items, data.get("currency", "руб.")


# ---------------------------------------------------------------------------
# Ввод и проверка данных
# ---------------------------------------------------------------------------

def ask_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("  Ошибка: значение не может быть пустым.")


def ask_kind():
    aliases = {
        "бытовка": KIND_SHED, "2": KIND_SHED, "shed": KIND_SHED,
        "навес": KIND_CANOPY, "1": KIND_CANOPY, "canopy": KIND_CANOPY,
    }
    while True:
        raw = ask_text("Тип конструкции (навес / бытовка): ").lower()
        if raw in aliases:
            return aliases[raw]
        print("  Ошибка: введите 'навес' или 'бытовка'.")


def ask_number(prompt, *, allow_zero=False, integer=False):
    while True:
        raw = input(prompt).strip()
        if not raw:
            print("  Ошибка: значение не может быть пустым.")
            continue
        try:
            value = float(raw.replace(",", "."))
        except ValueError:
            print("  Ошибка: введите число.")
            continue
        if not math.isfinite(value):
            print("  Ошибка: введите конечное число.")
            continue
        if value < 0:
            print("  Ошибка: значение не может быть отрицательным.")
            continue
        if value == 0 and not allow_zero:
            print("  Ошибка: значение не может быть нулевым.")
            continue
        if integer and not value.is_integer():
            print("  Ошибка: введите целое число.")
            continue
        return int(value) if integer else value


def ask_support_spacing():
    """Шаг несущих рядов, а не шаг стропил; плотные значения подтверждаем."""
    while True:
        value = ask_number(
            "Максимальное расстояние между несущими рядами стоек, "
            "мм (обычно 2000–3000): "
        )
        if value >= 1000:
            return value
        print("  ВНИМАНИЕ: меньше 1000 мм — очень плотный шаг несущих рядов.")
        print("  Это НЕ шаг стропил и НЕ шаг кровельных элементов.")
        while True:
            answer = ask_text("  Оставить это значение? (да/нет): ").lower()
            if answer in ("да", "д", "y", "yes"):
                return value
            if answer in ("нет", "н", "n", "no"):
                break
            print("  Ошибка: ответьте 'да' или 'нет'.")


def ask_roof_members(data):
    """Для плоского навеса считаем все поперечные элементы крыши."""
    flat_canopy = data["kind"] == KIND_CANOPY and data["rise"] == 0
    prompt = (
        "Общее количество поперечных элементов крыши, включая балки "
        "несущих рядов, шт.: " if flat_canopy else "Количество стропил, шт.: "
    )
    min_rows = math.ceil(data["length"] / data["max_spacing"]) + 1
    while True:
        value = ask_number(prompt, integer=True)
        if flat_canopy and value < min_rows:
            print("  Ошибка: значение не может быть меньше количества "
                  "несущих рядов ({}).".format(min_rows))
            continue
        return value


def gather_data():
    print("Введите данные для расчёта (числа в миллиметрах).")
    data = {
        "reference": ask_text("Название или путь к фотографии-референсу: "),
        "kind": ask_kind(),
        "length": ask_number("Длина конструкции, мм: "),
        "width": ask_number("Ширина конструкции, мм: "),
        "low_height": ask_number("Высота низкой стороны, мм: "),
        "rise": ask_number("Перепад высоты односкатной крыши, мм: ", allow_zero=True),
        "max_spacing": ask_support_spacing(),
    }
    data["rafters"] = ask_roof_members(data)
    data["overhang"] = ask_number("Вылет стропил с каждой стороны, мм: ", allow_zero=True)
    return data


# ---------------------------------------------------------------------------
# Расчёт
# ---------------------------------------------------------------------------

def add(quantities, code, amount):
    if amount:
        quantities[code] = quantities.get(code, 0) + amount


def merge(*parts):
    result = {}
    for part in parts:
        for code, amount in part.items():
            add(result, code, amount)
    return result


def upper_tier_connectors(extreme_rows, inner_rows):
    """Верхний ярус на высоте низкой стороны."""
    result = {}
    add(result, TRIPLE, extreme_rows)                 # крайние, низкая сторона
    add(result, QUAD, extreme_rows)                   # крайние, высокая сторона
    add(result, QUAD, inner_rows)                     # внутренние, низкая сторона
    add(result, QUINT, inner_rows)                    # внутренние, высокая сторона
    return result


def high_edge_connectors(extreme_rows, inner_rows):
    """Верх высокой стороны."""
    result = {}
    add(result, DOUBLE, extreme_rows)
    add(result, TEE, inner_rows)
    return result


def connector_quantities(kind, rows, rise):
    """Возвращает количество силовых коннекторов по артикулам."""
    extreme_rows = 2
    inner_rows = max(rows - extreme_rows, 0)

    if kind == KIND_SHED:
        # Нижние стаканы не используются: нижний ярус — обвязка.
        lower = {}
        add(lower, TRIPLE, extreme_rows * 2)
        add(lower, QUAD, inner_rows * 2)
        return merge(lower, upper_tier_connectors(extreme_rows, inner_rows),
                     high_edge_connectors(extreme_rows, inner_rows))

    if kind == KIND_CANOPY and rise == 0:
        # Плоский открытый навес: стаканы и коннекторы несущих рядов.
        # Обвязка, пятерные, двойные и Т-образные не используются.
        result = {}
        add(result, LOWER_CUP, rows * 2)
        add(result, TRIPLE, extreme_rows * 2)
        add(result, QUAD, inner_rows * 2)
        return result

    # Учебное допущение для навеса с перепадом: нижний ярус на стаканах.
    top = merge(
        upper_tier_connectors(extreme_rows, inner_rows),
        high_edge_connectors(extreme_rows, inner_rows),
    )
    lower = {}
    add(lower, LOWER_CUP, rows * 2)
    return merge(lower, top)


def is_flat_canopy(data):
    return data["kind"] == KIND_CANOPY and data["rise"] == 0


def roof_breakdown(data, rows):
    """Возвращает (элементы с 02291, полная длина одного элемента)."""
    length = math.hypot(data["width"], data["rise"]) + 2 * data["overhang"]
    if is_flat_canopy(data):
        # Балки несущих рядов уже есть в раскладке каркаса и не требуют 02291.
        return data["rafters"] - rows, length
    return data["rafters"], length


def timber_layout(data, spans, rows):
    """Раскладка бруса: (наименование, количество, длина элемента)."""
    span_length = data["length"] / spans

    if data["kind"] == KIND_CANOPY and data["rise"] == 0:
        # Плоский навес: только стойки и верхняя обрешётка каркаса.
        return [
            ("Основные стойки", 2 * rows, data["low_height"]),
            ("Верхние поперечные балки", rows, data["width"]),
            ("Верхние продольные балки", 2 * spans, span_length),
        ]

    return [
        ("Основные стойки", 2 * rows, data["low_height"]),
        ("Верхние вставки высокой стороны", rows, data["rise"]),
        ("Нижние поперечные балки", rows, data["width"]),
        ("Нижние продольные балки", 2 * spans, span_length),
        ("Верхние поперечные балки", rows, data["width"]),
        ("Верхние продольные балки (уровень низкой стороны)", 2 * spans, span_length),
        ("Продольные балки верхнего края", spans, span_length),
    ]


# ---------------------------------------------------------------------------
# Вывод
# ---------------------------------------------------------------------------

def fmt(value):
    if isinstance(value, int):
        return str(value)
    if abs(value - round(value)) < 1e-7:
        return str(int(round(value)))
    return "{:.1f}".format(value)


def money(value, currency):
    return "{:,}".format(int(round(value))).replace(",", " ") + " " + currency


def section(title):
    print()
    print("=" * 68)
    print(title)
    print("=" * 68)


def print_report(data, spans, rows, coordinates, quantities, catalog, currency):
    width = data["width"]
    rise = data["rise"]
    overhang = data["overhang"]
    span_length = data["length"] / spans
    support_length = math.hypot(width, rise)
    rafter_length = support_length + 2 * overhang
    flat_canopy = is_flat_canopy(data)
    roof_members, roof_length = roof_breakdown(data, rows)

    section("Исходные размеры")
    fields = (
        ("Фотография-референс", data["reference"]),
        ("Тип конструкции", data["kind"]),
        ("Длина", fmt(data["length"]) + " мм"),
        ("Ширина", fmt(width) + " мм"),
        ("Высота низкой стороны", fmt(data["low_height"]) + " мм"),
        ("Перепад высоты", fmt(rise) + " мм"),
        ("Макс. расстояние между рядами", fmt(data["max_spacing"]) + " мм"),
        ("Поперечные элементы крыши" if flat_canopy else "Количество стропил",
         "{} шт.".format(data["rafters"])),
        ("Вылет стропил с каждой стороны", fmt(overhang) + " мм"),
    )
    for label, value in fields:
        print("  {:<34} {}".format(label + ":", value))

    section("Каркас")
    print("  Пролётов по длине:                 {}".format(spans))
    print("  Поперечных рядов:                  {}".format(rows))
    print("  Шаг рядов:                         {} мм".format(fmt(span_length)))
    print("  Координаты рядов от начала, мм:    {}".format(
        "; ".join(fmt(value) for value in coordinates)))
    if data["kind"] == KIND_SHED:
        print("  Нижний ярус: обвязка (нижние стаканы не используются).")
    elif rise == 0:
        print("  Нижний ярус: нижние стаканы, 2 на ряд; обвязка не создаётся.")
    else:
        print("  Нижний ярус: нижние стаканы, 2 на ряд (допущение).")

    section("Высоты")
    print("  Низкая сторона:                    {} мм".format(fmt(data["low_height"])))
    print("  Высокая сторона:                   {} мм".format(
        fmt(data["low_height"] + rise)))

    section("Силовой комплект (обязательный)")
    print("  Количество по типам:")
    for code, amount in quantities.items():
        print("    {:<30} ({}) — {} шт.".format(
            catalog[code]["name"], code, amount))
    print()
    print("  {:<9} {:<30} {:>14}  {:>5}  {:>14}".format(
        "Артикул", "Наименование", "Цена", "Кол-во", "Сумма"))
    kit_total = 0
    kit_count = 0
    for code, amount in quantities.items():
        item = catalog[code]
        line_total = item["price"] * amount
        kit_total += line_total
        kit_count += amount
        print("  {:<9} {:<30} {:>14}  {:>5}  {:>14}".format(
            code, item["name"], money(item["price"], currency), amount,
            money(line_total, currency)))
    print()
    print("  Всего силовых коннекторов:         {} шт.".format(kit_count))
    print("  Стоимость силового комплекта:      {}".format(money(kit_total, currency)))

    section("Дополнительная комплектация крыши (в комплект не входит)")
    if flat_canopy:
        print("  Дополнительные элементы между несущими рядами: {} шт.".format(
            roof_members))
    bracket = catalog[RAFTER_FIX]
    bracket_count = roof_members * 2
    bracket_total = bracket["price"] * bracket_count
    print("  {}: {} шт. × {} = {}".format(
        bracket["name"], bracket_count, money(bracket["price"], currency),
        money(bracket_total, currency)))
    print("  (артикул {})".format(RAFTER_FIX))
    print("  Дополнительно:                     {}".format(money(bracket_total, currency)))

    section("Раскладка бруса {}".format(FRAME_SECTION))
    total_beams = 0
    for name, amount, beam_length in timber_layout(data, spans, rows):
        total_beams += amount
        print("  {:<52} {:>3} шт. × {} мм".format(name, amount, fmt(beam_length)))
    print()
    print("  Всего элементов:                   {} шт.".format(total_beams))

    if flat_canopy:
        section("Отдельная раскладка элементов крыши 50×150 мм")
        print("  Дополнительные элементы:           {} шт. × {} мм".format(
            roof_members, fmt(roof_length)))
        print("  Поперечные балки несущих рядов:    {} шт. × {} мм".format(
            rows, fmt(data["width"])))
        print("  (балки несущих рядов уже в раскладке каркаса 100×100 мм,")
        print("   крепления 02291 для них не нужны)")

    section("Дополнительные элементы крыши" if flat_canopy else "Стропила")
    print("  Количество:                        {} шт.".format(roof_members))
    if flat_canopy:
        print("  Балки несущих рядов 100×100 мм:    {} шт. (в раскладке каркаса)".format(
            rows))
    print("  Сечение:                           {}".format(RAFTER_SECTION))
    print("  Длина между опорами:               {} мм".format(fmt(support_length)))
    print("  Вылет с каждой стороны:            {} мм".format(fmt(overhang)))
    if flat_canopy:
        print("  Полная длина одного элемента:      {} мм (≈ {} мм)".format(
            fmt(roof_length), int(round(roof_length))))
    else:
        print("  Полная длина одной стропилины:     {} мм (≈ {} мм)".format(
            fmt(rafter_length), int(round(rafter_length))))

    section("Предупреждение")
    print("  РАСЧЁТ ПРЕДВАРИТЕЛЬНЫЙ. Требуется проверка инженером и уточнение")
    print("  нагрузок, шага стропил, узлов и фактических размеров материалов.")
    print("  Фотография использована только как референс: тип конструкции")
    print("  подтверждён пользователем вручную, распознавания изображения нет.")
    print("  Сечение стропил принято {} как учебное допущение.".format(RAFTER_SECTION))
    if flat_canopy:
        print("  Для плоского навеса балки несущих рядов учтены только в раскладке")
        print("  каркаса; 02291 требуется лишь для дополнительных элементов.")
    print()


# ---------------------------------------------------------------------------
# Точка входа
# ---------------------------------------------------------------------------

def main():
    catalog, currency = load_catalog()
    data = gather_data()

    spans = math.ceil(data["length"] / data["max_spacing"])
    rows = spans + 1
    coordinates = [round(index * data["length"] / spans, 1)
                   for index in range(spans + 1)]
    coordinates[-1] = data["length"]

    quantities = connector_quantities(data["kind"], rows, data["rise"])
    print_report(data, spans, rows, coordinates, quantities, catalog, currency)


if __name__ == "__main__":
    main()
