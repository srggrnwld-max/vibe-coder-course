"""Обработчики команд Telegram и пошаговый сценарий добавления записи.

Здесь находится логика бота: команды, FSM и формирование ответов.
SQL-запросы вынесены в database.py, экспорт CSV — в csv_exporter.py.
"""

from __future__ import annotations

import html
from pathlib import Path

from aiogram import Bot, Router
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BotCommand, FSInputFile, Message

from csv_exporter import create_csv_file
from database import add_record, get_all_records

# Router собирает обработчики, чтобы main.py мог просто подключить его к диспетчеру.
router = Router()

# Ограничение Telegram на длину текста сообщения.
TELEGRAM_MESSAGE_LIMIT = 4096


class AddRecordStates(StatesGroup):
    """Состояния FSM для пошагового ввода записи /add."""

    organization = State()
    location = State()
    visit_result = State()
    contact = State()
    next_action = State()
    comment = State()


def get_user_display_name(message: Message) -> str:
    """Возвращает понятное имя пользователя для поля Автор."""
    user = message.from_user
    if user is None:
        return "Неизвестный пользователь"
    if user.username:
        return f"@{user.username}"
    full_name = " ".join(part for part in [user.first_name, user.last_name] if part)
    return full_name or str(user.id)


def normalize_optional_text(value: str | None) -> str | None:
    """Преобразует ответ "нет" в пустое значение, иначе возвращает текст."""
    if value is None:
        return None
    cleaned = value.strip()
    if cleaned.lower() == "нет":
        return None
    return cleaned


async def set_bot_commands(bot: Bot) -> None:
    """Регистрирует команды бота в меню Telegram."""
    commands = [
        BotCommand(command="start", description="Приветствие и список команд"),
        BotCommand(command="add", description="Добавить запись о посещении"),
        BotCommand(command="list", description="Показать все записи"),
        BotCommand(command="list_csv", description="Выгрузить записи в CSV"),
        BotCommand(command="cancel", description="Отменить текущий ввод"),
    ]
    await bot.set_my_commands(commands)


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    """Приветствует пользователя и показывает доступные команды."""
    text = (
        "Привет! Это учебный бот «Полевой журнал менеджера».\n\n"
        "Он помогает фиксировать результаты посещения торговых точек.\n\n"
        "Доступные команды:\n"
        "/add — добавить запись о посещении\n"
        "/list — показать все записи\n"
        "/list_csv — выгрузить записи в CSV\n"
        "/cancel — отменить текущий ввод"
    )
    await message.answer(text)


@router.message(Command("cancel"), StateFilter("*"))
async def cmd_cancel(message: Message, state: FSMContext) -> None:
    """Отменяет текущий пошаговый ввод и очищает состояние FSM."""
    current_state = await state.get_state()
    await state.clear()
    if current_state is None:
        await message.answer("Сейчас нет активного ввода, отменять нечего.")
    else:
        await message.answer("Ввод записи отменён. Чтобы начать заново, используйте /add.")


@router.message(Command("add"))
async def cmd_add(message: Message, state: FSMContext) -> None:
    """Запускает сценарий пошагового добавления записи."""
    await state.clear()
    await state.set_state(AddRecordStates.organization)
    await message.answer(
        "Добавляем новую запись.\n"
        "Шаг 1/6: введите название организации.\n"
        "Для отмены в любой момент используйте /cancel."
    )


@router.message(AddRecordStates.organization)
async def process_organization(message: Message, state: FSMContext) -> None:
    """Сохраняет название организации и запрашивает адрес."""
    organization = (message.text or "").strip()
    if not organization:
        await message.answer("Название организации не может быть пустым. Введите текст.")
        return

    await state.update_data(organization=organization)
    await state.set_state(AddRecordStates.location)
    await message.answer("Шаг 2/6: введите населённый пункт или адрес.")


@router.message(AddRecordStates.location)
async def process_location(message: Message, state: FSMContext) -> None:
    """Сохраняет адрес и запрашивает результат посещения."""
    location = (message.text or "").strip()
    if not location:
        await message.answer("Адрес не может быть пустым. Введите текст.")
        return

    await state.update_data(location=location)
    await state.set_state(AddRecordStates.visit_result)
    await message.answer("Шаг 3/6: опишите результат посещения.")


@router.message(AddRecordStates.visit_result)
async def process_visit_result(message: Message, state: FSMContext) -> None:
    """Сохраняет результат посещения и запрашивает контакт."""
    visit_result = (message.text or "").strip()
    if not visit_result:
        await message.answer("Результат посещения не может быть пустым. Введите текст.")
        return

    await state.update_data(visit_result=visit_result)
    await state.set_state(AddRecordStates.contact)
    await message.answer(
        "Шаг 4/6: введите контактное лицо и телефон.\n"
        "Если контакта нет, напишите: нет"
    )


@router.message(AddRecordStates.contact)
async def process_contact(message: Message, state: FSMContext) -> None:
    """Сохраняет контакт или пустое значение и запрашивает следующее действие."""
    contact = normalize_optional_text(message.text)
    await state.update_data(contact=contact)
    await state.set_state(AddRecordStates.next_action)
    await message.answer("Шаг 5/6: укажите следующее действие.")


@router.message(AddRecordStates.next_action)
async def process_next_action(message: Message, state: FSMContext) -> None:
    """Сохраняет следующее действие и запрашивает комментарий."""
    next_action = (message.text or "").strip()
    if not next_action:
        await message.answer("Следующее действие не может быть пустым. Введите текст.")
        return

    await state.update_data(next_action=next_action)
    await state.set_state(AddRecordStates.comment)
    await message.answer(
        "Шаг 6/6: добавьте комментарий.\n"
        "Если комментария нет, напишите: нет"
    )


def format_record_preview(data: dict) -> str:
    """Формирует безопасный текст предпросмотра записи перед сохранением."""
    contact = data.get("contact") or "нет"
    comment = data.get("comment") or "нет"
    return (
        "Проверьте запись:\n"
        f"Организация: {html.escape(str(data['organization']))}\n"
        f"Адрес: {html.escape(str(data['location']))}\n"
        f"Результат: {html.escape(str(data['visit_result']))}\n"
        f"Контакт: {html.escape(str(contact))}\n"
        f"Следующее действие: {html.escape(str(data['next_action']))}\n"
        f"Комментарий: {html.escape(str(comment))}\n"
        "Статус: Новая"
    )


@router.message(AddRecordStates.comment)
async def process_comment(message: Message, state: FSMContext) -> None:
    """Показывает запись, сохраняет её в SQLite и подтверждает сохранение."""
    comment = normalize_optional_text(message.text)
    await state.update_data(comment=comment)

    data = await state.get_data()
    preview_text = format_record_preview(data)
    await message.answer(preview_text)

    user_name = get_user_display_name(message)
    record_id = add_record(
        user=user_name,
        organization=data["organization"],
        location=data["location"],
        visit_result=data["visit_result"],
        contact=data.get("contact"),
        next_action=data["next_action"],
        comment=data.get("comment"),
    )

    await state.clear()
    await message.answer(
        f"Запись сохранена в базу данных. ID записи: {record_id}."
    )


def format_record_for_list(record: dict) -> str:
    """Формирует текст одной записи для команды /list."""
    contact = record.get("contact") or "нет"
    comment = record.get("comment") or "нет"
    return (
        f"ID: {record['id']}\n"
        f"Дата: {html.escape(str(record['created_at']))}\n"
        f"Организация: {html.escape(str(record['organization']))}\n"
        f"Адрес: {html.escape(str(record['location']))}\n"
        f"Результат: {html.escape(str(record['visit_result']))}\n"
        f"Контакт: {html.escape(str(contact))}\n"
        f"Следующее действие: {html.escape(str(record['next_action']))}\n"
        f"Комментарий: {html.escape(str(comment))}\n"
        f"Статус: {html.escape(str(record['status']))}\n"
        f"Автор: {html.escape(str(record['user']))}"
    )


def split_long_message(text: str, limit: int = TELEGRAM_MESSAGE_LIMIT) -> list[str]:
    """Делит длинный текст на части, учитывая ограничение Telegram."""
    if len(text) <= limit:
        return [text]

    parts: list[str] = []
    current = ""
    for block in text.split("\n\n"):
        candidate = block if not current else f"{current}\n\n{block}"
        if len(candidate) <= limit:
            current = candidate
            continue

        if current:
            parts.append(current)
            current = ""

        # Если один блок слишком большой, режем его построчно/посимвольно.
        if len(block) <= limit:
            current = block
        else:
            start = 0
            while start < len(block):
                parts.append(block[start : start + limit])
                start += limit

    if current:
        parts.append(current)
    return parts


@router.message(Command("list"))
async def cmd_list(message: Message) -> None:
    """Показывает все записи из базы данных."""
    records = get_all_records()
    if not records:
        await message.answer("Записей пока нет. Добавьте первую запись командой /add.")
        return

    text = "\n\n".join(format_record_for_list(record) for record in records)
    for part in split_long_message(text):
        await message.answer(part)


@router.message(Command("list_csv"))
async def cmd_list_csv(message: Message) -> None:
    """Формирует CSV-файл со всеми записями и отправляет его пользователю."""
    records = get_all_records()
    if not records:
        await message.answer("Записей пока нет, CSV не создан. Добавьте запись через /add.")
        return

    csv_path: Path | None = None
    try:
        csv_path = create_csv_file(records)
        document = FSInputFile(csv_path, filename="field_journal.csv")
        await message.answer_document(
            document=document,
            caption="Выгрузка полевого журнала в CSV.",
        )
    finally:
        # Временный файл нужно удалить даже если отправка завершилась ошибкой.
        if csv_path and csv_path.exists():
            csv_path.unlink()
