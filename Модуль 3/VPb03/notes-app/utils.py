"""Логика работы с заметками.

Файл импортирует хранилище и содержит операции добавления, показа и удаления.
Меню и цикл программы здесь отсутствуют.
"""

import database


def add_note(text):
    """Добавляет заметку, проверяя, что текст не пустой."""
    text = text.strip()
    if not text:
        print("Заметка не может быть пустой.")
        return
    database.get_notes().append(text)
    print("Заметка добавлена.")


def show_notes():
    """Выводит все заметки с нумерацией от 1."""
    notes = database.get_notes()
    if not notes:
        print("Список заметок пуст.")
        return
    print("Заметки:")
    for number, note in enumerate(notes, start=1):
        print(f"{number}. {note}")


def delete_note(number):
    """Удаляет заметку по номеру, проверяя его правильность."""
    notes = database.get_notes()
    if number < 1 or number > len(notes):
        print("Неверный номер заметки.")
        return
    removed = notes.pop(number - 1)
    print(f"Заметка удалена: {removed}")
