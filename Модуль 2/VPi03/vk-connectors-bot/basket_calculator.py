"""Предварительный расчёт комплекта коннекторов для конструкции."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
CATALOG_FILE = BASE_DIR / "catalog.json"
CONFIGURATIONS_FILE = BASE_DIR / "configurations.json"

MODULE_ARGUMENTS = {
    "t_junctions": "T_JUNCTION",
    "g_transitions": "G_TIMBER_PIPE",
    "crossbars_100": "CROSSBAR_100",
    "crossbars_50": "CROSSBAR_50",
    "rafters": "RAFTER",
}


def load_json(path: Path):
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def load_data():
    catalog_items = load_json(CATALOG_FILE)
    configuration_data = load_json(CONFIGURATIONS_FILE)

    catalog = {item["sku"]: item for item in catalog_items}
    configurations = {
        item["code"]: item for item in configuration_data["base_configurations"]
    }
    modules = {
        item["code"]: item for item in configuration_data["optional_modules"]
    }
    return catalog, configurations, modules


def validate_count(name: str, value: int) -> None:
    if not 0 <= value <= 100:
        raise ValueError(f"{name}: количество должно быть от 0 до 100")


def build_basket(configuration_code: str, module_counts: dict[str, int]):
    catalog, configurations, modules = load_data()

    if configuration_code not in configurations:
        available = ", ".join(configurations)
        raise ValueError(
            f"Неизвестная схема {configuration_code}. Доступные схемы: {available}"
        )

    quantities = Counter(configurations[configuration_code]["items"])

    for argument_name, count in module_counts.items():
        validate_count(argument_name, count)
        if count:
            module = modules[MODULE_ARGUMENTS[argument_name]]
            quantities[module["sku"]] += count

    rows = []
    total = 0
    for sku, quantity in quantities.items():
        if sku not in catalog:
            raise ValueError(f"Артикул {sku} отсутствует в catalog.json")
        product = catalog[sku]
        line_total = product["retail_price_rub"] * quantity
        total += line_total
        rows.append(
            {
                "sku": sku,
                "name": product["name"],
                "quantity": quantity,
                "unit_price_rub": product["retail_price_rub"],
                "line_total_rub": line_total,
            }
        )

    return {
        "configuration_code": configuration_code,
        "items": rows,
        "total_rub": total,
        "notice": (
            "Подбор является предварительным. Перед заказом отправьте менеджеру "
            "схему, чертёж или фотографию конструкции с размерами."
        ),
    }


def format_basket(basket: dict) -> str:
    def rub(value: int) -> str:
        return f"{value:,}".replace(",", " ")

    lines = [f"Предварительная корзина: {basket['configuration_code']}", ""]
    for item in basket["items"]:
        lines.append(
            f"{item['sku']} — {item['name']}\n"
            f"  {item['quantity']} шт. × {rub(item['unit_price_rub'])} ₽ "
            f"= {rub(item['line_total_rub'])} ₽"
        )
    lines.extend(
        [
            "",
            f"Итого: {rub(basket['total_rub'])} ₽",
            "",
            basket["notice"],
        ]
    )
    return "\n".join(lines)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Рассчитать предварительную корзину коннекторов"
    )
    parser.add_argument("configuration", help="Код базовой схемы, например K1-S")
    parser.add_argument("--t", dest="t_junctions", type=int, default=0)
    parser.add_argument("--g", dest="g_transitions", type=int, default=0)
    parser.add_argument("--crossbar-100", dest="crossbars_100", type=int, default=0)
    parser.add_argument("--crossbar-50", dest="crossbars_50", type=int, default=0)
    parser.add_argument("--rafters", type=int, default=0)
    parser.add_argument(
        "--json", action="store_true", help="Вывести результат в формате JSON"
    )
    return parser.parse_args()


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = parse_args()
    module_counts = {
        name: getattr(args, name) for name in MODULE_ARGUMENTS
    }
    try:
        basket = build_basket(args.configuration.upper(), module_counts)
    except (OSError, json.JSONDecodeError, ValueError) as error:
        raise SystemExit(f"Ошибка: {error}") from error

    if args.json:
        print(json.dumps(basket, ensure_ascii=False, indent=2))
    else:
        print(format_basket(basket))


if __name__ == "__main__":
    main()
