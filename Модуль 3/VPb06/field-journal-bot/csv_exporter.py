"""Формирование CSV-файла с записями полевого журнала.

CSV создаётся во временном файле, отправляется пользователю,
а удаление файла выполняет вызывающий код после отправки.
"""

from __future__ import annotations

import csv
import tempfile
from pathlib import Path

# Заголовки CSV строго соответствуют требованиям задания.
CSV_COLUMNS = [
    "ID",
    "Дата",
    "Организация",
    "Адрес",
    "Результат",
    "Контакт",
    "Следующее действие",
    "Комментарий",
    "Статус",
    "Автор",
]


def create_csv_file(records: list[dict]) -> Path:
    """Создаёт временный CSV-файл и возвращает путь к нему.

    Используется кодировка UTF-8 с BOM (utf-8-sig), чтобы Excel
    корректно отображал русские буквы.
    """
    # delete=False нужен, чтобы файл можно было отправить в Telegram,
    # а удалить его уже после завершения отправки.
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8-sig",
        newline="",
        suffix=".csv",
        prefix="field_journal_",
        delete=False,
    ) as temp_file:
        writer = csv.DictWriter(temp_file, fieldnames=CSV_COLUMNS)
        writer.writeheader()

        for record in records:
            writer.writerow(
                {
                    "ID": record["id"],
                    "Дата": record["created_at"],
                    "Организация": record["organization"],
                    "Адрес": record["location"],
                    "Результат": record["visit_result"],
                    "Контакт": record.get("contact") or "",
                    "Следующее действие": record["next_action"],
                    "Комментарий": record.get("comment") or "",
                    "Статус": record["status"],
                    "Автор": record["user"],
                }
            )

        return Path(temp_file.name)
