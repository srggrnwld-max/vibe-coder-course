"""Монолитный вариант приложения заметок.

Здесь собрано всё сразу: хранение, логика работы с заметками и меню.
Файл нужен, чтобы показать исходную точку до разделения на модули.
"""

# Хранилище заметок находится прямо в этом файле.
notes = []

MENU = """Меню:
1 — добавить заметку
2 — показать заметки
3 — удалить заметку
0 — выход"""


def add_note(text):
    """Добавляет заметку, если её текст не пустой."""
    text = text.strip()
    if not text:
        print("Заметка не может быть пустой.")
        return
    notes.append(text)
    print("Заметка добавлена.")


def show_notes():
    """Выводит все заметки с нумерацией от 1."""
    if not notes:
        print("Список заметок пуст.")
        return
    print("Заметки:")
    for number, note in enumerate(notes, start=1):
        print(f"{number}. {note}")


def delete_note(number):
    """Удаляет заметку по номеру, проверяя его правильность."""
    if number < 1 or number > len(notes):
        print("Неверный номер заметки.")
        return
    removed = notes.pop(number - 1)
    print(f"Заметка удалена: {removed}")


def main():
    """Показывает меню и управляет циклом программы."""
    while True:
        print()
        print(MENU)
        command = input("Выберите команду: ").strip()

        if command == "1":
            add_note(input("Введите текст заметки: "))
        elif command == "2":
            show_notes()
        elif command == "3":
            raw_number = input("Введите номер заметки для удаления: ").strip()
            try:
                number = int(raw_number)
            except ValueError:
                print("Неверный номер заметки.")
                continue
            delete_note(number)
        elif command == "0":
            print("Выход.")
            break
        else:
            print("Неизвестная команда.")


if __name__ == "__main__":
    main()
