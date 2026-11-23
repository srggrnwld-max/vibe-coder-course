"""VK-бот для понятного подбора комплекта коннекторов."""

from __future__ import annotations

import os
import sys

from dotenv import load_dotenv
from vkbottle import Keyboard, KeyboardButtonColor, Text
from vkbottle.bot import Bot, Message

from basket_calculator import build_basket, format_basket, load_data


ADDONS = [
    {
        "argument": "t_junctions",
        "question": (
            "Будут дополнительные ответвления каркаса в форме буквы Т, "
            "где в одном узле сходятся три бруса 100×100 мм?"
        ),
        "count_question": "Сколько таких Т-образных узлов требуется?",
    },
    {
        "argument": "g_transitions",
        "question": (
            "Нужны соединения деревянного бруса с металлической трубой "
            "под углом 90°?"
        ),
        "count_question": "Сколько таких переходов между брусом и трубой требуется?",
    },
    {
        "argument": "crossbars_100",
        "question": (
            "Будут дополнительные поперечные балки из бруса 100×100 мм "
            "между основными элементами каркаса?"
        ),
        "count_question": "Сколько точек крепления таких балок требуется?",
    },
    {
        "argument": "crossbars_50",
        "question": (
            "Будут перекладины, ограждения или перегородки "
            "из бруса или доски 50×100 мм?"
        ),
        "count_question": "Сколько точек крепления элементов 50×100 мм требуется?",
    },
    {
        "argument": "rafters",
        "question": "Нужны крепления стропил крыши?",
        "count_question": "Сколько точек крепления стропил требуется?",
    },
]

SESSIONS: dict[int, dict] = {}


def normalize(text: str) -> str:
    return " ".join(text.lower().replace("ё", "е").split())


def parse_count(text: str) -> int | None:
    try:
        value = int(text.strip())
    except ValueError:
        return None
    return value if 0 <= value <= 100 else None


def format_rub(value: int) -> str:
    return f"{value:,}".replace(",", " ")


def make_keyboard(rows, *, inline: bool = False) -> Keyboard:
    keyboard = Keyboard(one_time=False, inline=inline)
    for row_index, row in enumerate(rows):
        if row_index:
            keyboard.row()
        for label, color in row:
            keyboard.add(Text(label), color=color)
    return keyboard


def main_keyboard() -> Keyboard:
    return make_keyboard(
        [
            [
                ("Готовый проект", KeyboardButtonColor.POSITIVE),
                ("Индивидуальный подбор", KeyboardButtonColor.PRIMARY),
            ],
            [
                ("Каталог", KeyboardButtonColor.SECONDARY),
                ("Связаться с менеджером", KeyboardButtonColor.SECONDARY),
            ],
        ]
    )


def yes_no_keyboard() -> Keyboard:
    return make_keyboard(
        [[
            ("Да", KeyboardButtonColor.POSITIVE),
            ("Нет", KeyboardButtonColor.NEGATIVE),
            ("Не знаю", KeyboardButtonColor.SECONDARY),
        ]],
        inline=True,
    )


def individual_selection_keyboard() -> Keyboard:
    return make_keyboard(
        [[("Индивидуальный подбор", KeyboardButtonColor.PRIMARY)]],
        inline=True,
    )


def structures_keyboard() -> Keyboard:
    return make_keyboard(
        [
            [
                ("Беседка", KeyboardButtonColor.PRIMARY),
                ("Навес", KeyboardButtonColor.PRIMARY),
            ],
            [
                ("Пергола", KeyboardButtonColor.PRIMARY),
                ("Другая конструкция", KeyboardButtonColor.SECONDARY),
            ],
        ],
        inline=True,
    )


def catalog_text() -> str:
    catalog, _, _ = load_data()
    lines = ["Наш ассортимент:"]
    for item in catalog.values():
        lines.append(
            f"{item['sku']} — {item['name']} — "
            f"{format_rub(item['retail_price_rub'])} ₽"
        )
    lines.append("\nДля подробностей напишите: артикул 02285")
    return "\n".join(lines)


def product_text(sku: str) -> str | None:
    catalog, _, _ = load_data()
    item = catalog.get(sku)
    if not item:
        return None
    return (
        f"{item['sku']} — {item['name']}\n"
        f"Цена: {format_rub(item['retail_price_rub'])} ₽\n"
        f"{item['short_description']}"
    )


async def show_main_menu(message: Message, greeting: bool = False):
    text = (
        "Здравствуйте! Помогу подобрать комплект коннекторов."
        if greeting
        else "Выберите, что хотите сделать:"
    )
    await message.answer(
        text
        + "\n\n"
        + "«Готовый проект» — если понравилась конструкция из наших публикаций.\n"
        + "«Индивидуальный подбор» — если у вас свои размеры, схема или фотография.",
        keyboard=main_keyboard(),
    )


async def start_ready_project(message: Message):
    SESSIONS[message.peer_id] = {"step": "ready_code"}
    await message.answer(
        "Введите код понравившейся конструкции из публикации, например K1-S.\n\n"
        "Если кода нет, выберите «Индивидуальный подбор».",
        keyboard=individual_selection_keyboard(),
    )


async def start_individual_selection(message: Message):
    SESSIONS[message.peer_id] = {
        "step": "individual_structure",
        "details": {},
    }
    await message.answer(
        "Что вы хотите построить?",
        keyboard=structures_keyboard(),
    )


async def ask_addon(message: Message, session: dict):
    index = session["addon_index"]
    if index >= len(ADDONS):
        session["step"] = "foundation"
        await message.answer(
            "К какому основанию будут крепиться стойки?\n"
            "Например: бетон, винтовые сваи, терраса или другое основание."
        )
        return
    session["step"] = "addon_choice"
    await message.answer(
        ADDONS[index]["question"],
        keyboard=yes_no_keyboard(),
    )


async def handle_ready_project(message: Message, text: str, session: dict) -> bool:
    step = session["step"]
    answer = normalize(text)

    if step == "ready_code":
        code = text.strip().upper()
        _, configurations, _ = load_data()
        if code not in configurations:
            await message.answer(
                "Такого кода пока нет. Проверьте код в публикации сообщества.\n\n"
                "Если кода нет или вы не нашли его, выберите «Индивидуальный подбор».",
                keyboard=individual_selection_keyboard(),
            )
            return True
        session.update(
            {
                "configuration": code,
                "counts": {},
                "addon_index": 0,
                "unknown_items": [],
            }
        )
        await message.answer(
            f"Нашёл проект {code}. Теперь уточню только дополнительные элементы."
        )
        await ask_addon(message, session)
        return True

    if step == "addon_choice":
        addon = ADDONS[session["addon_index"]]
        if answer in {"нет", "не", "0"}:
            session["counts"][addon["argument"]] = 0
            session["addon_index"] += 1
            await ask_addon(message, session)
            return True
        if answer in {"да", "есть", "нужно"}:
            session["step"] = "addon_count"
            await message.answer(
                addon["count_question"]
                + "\nВведите количество или напишите «не знаю»."
            )
            return True
        if answer == "не знаю":
            session["counts"][addon["argument"]] = 0
            session["unknown_items"].append(addon["question"])
            session["addon_index"] += 1
            await ask_addon(message, session)
            return True
        await message.answer(
            "Нажмите «Да», «Нет» или «Не знаю».",
            keyboard=yes_no_keyboard(),
        )
        return True

    if step == "addon_count":
        addon = ADDONS[session["addon_index"]]
        if answer == "не знаю":
            session["counts"][addon["argument"]] = 0
            session["unknown_items"].append(addon["question"])
        else:
            count = parse_count(text)
            if count is None:
                await message.answer(
                    "Введите количество от 0 до 100 или напишите «не знаю»."
                )
                return True
            session["counts"][addon["argument"]] = count
        session["addon_index"] += 1
        await ask_addon(message, session)
        return True

    if step == "foundation":
        session["foundation"] = text.strip()
        session["step"] = "location"
        await message.answer("В каком городе или населённом пункте нужен заказ?")
        return True

    if step == "location":
        session["location"] = text.strip()
        basket = build_basket(session["configuration"], session["counts"])
        result = (
            format_basket(basket)
            + f"\n\nОснование: {session['foundation']}"
            + f"\nГород: {session['location']}"
        )
        if session["unknown_items"]:
            result += (
                "\n\nНужно дополнительно уточнить:\n— "
                + "\n— ".join(session["unknown_items"])
            )
        result += (
            "\n\nОсновной каркас — брус 100×100 мм; сечение 50×100 мм "
            "используется только для перекладин, ограждений, перегородок "
            "и других второстепенных элементов."
        )
        result += (
            "\n\nКомплектация предварительная. "
            "Менеджер проверит схему и подтвердит состав заказа."
        )
        SESSIONS.pop(message.peer_id, None)
        await message.answer(result, keyboard=main_keyboard())
        return True

    return False


async def handle_individual_selection(
    message: Message, text: str, session: dict
) -> bool:
    step = session["step"]
    details = session["details"]

    if step == "individual_structure":
        details["structure"] = text.strip()
        session["step"] = "individual_dimensions"
        await message.answer(
            "Укажите примерные размеры: длину, ширину и высоту.\n"
            "Например: 6 × 4 м, высота 2,5 м."
        )
        return True

    if step == "individual_dimensions":
        details["dimensions"] = text.strip()
        session["step"] = "individual_drawing"
        await message.answer(
            "Прикрепите схему, чертёж или фотографию похожей конструкции.\n"
            "Если изображения пока нет, напишите «нет»."
        )
        return True

    if step == "individual_drawing":
        has_attachment = bool(getattr(message, "attachments", None))
        details["drawing"] = (
            "изображение приложено"
            if has_attachment
            else ("нет изображения" if normalize(text) == "нет" else text.strip())
        )
        session["step"] = "individual_foundation"
        await message.answer(
            "К какому основанию будут крепиться стойки?\n"
            "Например: бетон, винтовые сваи, терраса или другое основание."
        )
        return True

    if step == "individual_foundation":
        details["foundation"] = text.strip()
        session["step"] = "individual_location"
        await message.answer("В каком городе или населённом пункте нужен заказ?")
        return True

    if step == "individual_location":
        details["location"] = text.strip()
        SESSIONS.pop(message.peer_id, None)
        await message.answer(
            "Заявка на подбор собрана:\n"
            f"Конструкция: {details['structure']}\n"
            f"Размеры: {details['dimensions']}\n"
            f"Схема или фотография: {details['drawing']}\n"
            f"Основание: {details['foundation']}\n"
            f"Город: {details['location']}\n\n"
            "Основной каркас — брус 100×100 мм; сечение 50×100 мм — только "
            "для перекладин, ограждений, перегородок и других второстепенных элементов.\n\n"
            "Без схемы или фотографии точный комплект не назначается: "
            "менеджер уточнит детали и подготовит предварительную корзину.",
            keyboard=main_keyboard(),
        )
        return True

    return False


async def handle_session(message: Message, text: str) -> bool:
    session = SESSIONS.get(message.peer_id)
    if not session:
        return False
    if session["step"].startswith("individual_"):
        return await handle_individual_selection(message, text, session)
    return await handle_ready_project(message, text, session)


def create_bot(token: str) -> Bot:
    bot = Bot(token=token)

    @bot.on.message()
    async def message_handler(message: Message):
        text = (message.text or "").strip()
        command = normalize(text)

        if command in {"сброс", "отмена", "главное меню", "меню"}:
            SESSIONS.pop(message.peer_id, None)
            await show_main_menu(message)
            return

        if command in {"начать", "старт", "start", "помощь"}:
            SESSIONS.pop(message.peer_id, None)
            await show_main_menu(message, greeting=True)
            return

        if command == "готовый проект":
            await start_ready_project(message)
            return

        if command in {
            "индивидуальный подбор",
            "подбор",
            "подобрать",
            "расчет",
            "расчёт",
        }:
            await start_individual_selection(message)
            return

        if command == "каталог":
            await message.answer(catalog_text(), keyboard=main_keyboard())
            return

        if command.startswith("артикул "):
            sku = text.split(maxsplit=1)[1].strip()
            product = product_text(sku)
            await message.answer(
                product or "Такого артикула в каталоге нет.",
                keyboard=main_keyboard(),
            )
            return

        if command in {"менеджер", "связаться с менеджером"}:
            SESSIONS.pop(message.peer_id, None)
            await message.answer(
                "Опишите задачу и приложите схему, чертёж или фотографию "
                "с размерами. Менеджер проверит соединения и состав комплекта.",
                keyboard=main_keyboard(),
            )
            return

        if command.startswith("комплект "):
            code = text.split(maxsplit=1)[1].strip().upper()
            SESSIONS[message.peer_id] = {"step": "ready_code"}
            await handle_ready_project(message, code, SESSIONS[message.peer_id])
            return

        if await handle_session(message, text):
            return

        await message.answer(
            "Выберите нужный раздел с помощью кнопок.",
            keyboard=main_keyboard(),
        )

    return bot


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    load_dotenv()
    token = os.getenv("VK_GROUP_TOKEN", "").strip()
    if not token:
        raise SystemExit(
            "Не найден VK_GROUP_TOKEN. Создайте файл .env по образцу .env.example."
        )
    create_bot(token).run()


if __name__ == "__main__":
    main()
