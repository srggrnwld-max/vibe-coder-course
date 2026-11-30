"""Точка входа модульного варианта приложения заметок.

Файл показывает меню, читает команды пользователя и управляет циклом.
Работа с данными выполняется функциями из utils.py.
"""

import utils

MENU = """Меню:
1 — добавить заметку
2 — показать заметки
3 — удалить заметку
0 — выход"""


def main():
    """Показывает меню и управляет циклом программы."""
    while True:
        print()
        print(MENU)
        command = input("Выберите команду: ").strip()

        if command == "1":
            utils.add_note(input("Введите текст заметки: "))
        elif command == "2":
            utils.show_notes()
        elif command == "3":
            raw_number = input("Введите номер заметки для удаления: ").strip()
            try:
                number = int(raw_number)
            except ValueError:
                print("Неверный номер заметки.")
                continue
            utils.delete_note(number)
        elif command == "0":
            print("Выход.")
            break
        else:
            print("Неизвестная команда.")


if __name__ == "__main__":
    main()
