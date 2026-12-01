"""Работа с базой данных SQLite для полевого журнала менеджера.

В этом модуле только SQL и функции работы с данными.
Здесь нет обработчиков Telegram, чтобы код был проще понимать и проверять.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

# Московский часовой пояс для даты создания записи.
MOSCOW_TZ = ZoneInfo("Europe/Moscow")

# База данных создаётся рядом с проектом при первом запуске.
DB_PATH = Path(__file__).resolve().parent / "field_journal.db"


def get_connection(db_path: Path | str = DB_PATH) -> sqlite3.Connection:
    """Открывает соединение с SQLite и возвращает строки как словари."""
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(db_path: Path | str = DB_PATH) -> None:
    """Создаёт таблицу tasks, если она ещё не существует."""
    connection = get_connection(db_path)
    try:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                user TEXT NOT NULL,
                created_at TEXT NOT NULL,
                organization TEXT NOT NULL,
                location TEXT NOT NULL,
                visit_result TEXT NOT NULL,
                contact TEXT,
                next_action TEXT NOT NULL,
                comment TEXT,
                status TEXT NOT NULL DEFAULT 'Новая'
            )
            """
        )
        connection.commit()
    finally:
        connection.close()


def add_record(
    *,
    user: str,
    organization: str,
    location: str,
    visit_result: str,
    contact: str | None,
    next_action: str,
    comment: str | None,
    db_path: Path | str = DB_PATH,
) -> int:
    """Сохраняет запись о посещении и возвращает её ID.

    Поле text заполняется кратким содержанием следующего действия,
    как требует обязательная структура задания.
    """
    created_at = datetime.now(MOSCOW_TZ).strftime("%Y-%m-%d %H:%M:%S")
    text = next_action.strip()

    connection = get_connection(db_path)
    try:
        cursor = connection.execute(
            """
            INSERT INTO tasks (
                text,
                user,
                created_at,
                organization,
                location,
                visit_result,
                contact,
                next_action,
                comment,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Новая')
            """,
            (
                text,
                user,
                created_at,
                organization.strip(),
                location.strip(),
                visit_result.strip(),
                contact,
                next_action.strip(),
                comment,
            ),
        )
        connection.commit()
        # lastrowid всегда содержит ID вставленной строки для AUTOINCREMENT.
        return int(cursor.lastrowid)
    finally:
        connection.close()


def get_all_records(db_path: Path | str = DB_PATH) -> list[dict]:
    """Возвращает все записи из таблицы tasks по возрастанию ID."""
    connection = get_connection(db_path)
    try:
        rows = connection.execute(
            """
            SELECT
                id,
                text,
                user,
                created_at,
                organization,
                location,
                visit_result,
                contact,
                next_action,
                comment,
                status
            FROM tasks
            ORDER BY id ASC
            """
        ).fetchall()
    finally:
        connection.close()

    # Преобразуем sqlite3.Row в обычные словари для удобства использования.
    return [dict(row) for row in rows]
