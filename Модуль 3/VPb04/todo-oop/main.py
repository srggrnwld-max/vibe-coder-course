"""Консольное Todo-приложение: классы Task, Project и User."""

import sys

# Чтобы русский текст корректно выводился и при перенаправлении вывода в файл.
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass


class Task:
    """Отдельная задача с описанием, сроком, приоритетом и признаком выполнения."""

    def __init__(self, title, description, due_date, priority):
        self.title = title
        self.description = description
        self.due_date = due_date
        self.priority = priority
        self.is_done = False

    def mark_as_done(self):
        """Отмечает задачу выполненной."""
        self.is_done = True

    def change_description(self, new_text):
        """Изменяет описание задачи."""
        self.description = new_text

    def change_due_date(self, new_date):
        """Изменяет срок выполнения задачи."""
        self.due_date = new_date

    def change_priority(self, new_priority):
        """Изменяет приоритет задачи."""
        self.priority = new_priority

    def display_info(self):
        """Возвращает понятную информацию о задаче."""
        status = "выполнена" if self.is_done else "не выполнена"
        return (
            f"{self.title}\n"
            f"    Описание: {self.description}\n"
            f"    Срок: {self.due_date}\n"
            f"    Приоритет: {self.priority}\n"
            f"    Статус: {status}"
        )


class Project:
    """Проект, который хранит список задач."""

    def __init__(self, name, description):
        self.name = name
        self.description = description
        self.tasks = []

    def add_task(self, task):
        """Добавляет объект Task. Другие значения не принимаются."""
        if not isinstance(task, Task):
            print("Ошибка: в проект можно добавить только объект Task.")
            return False
        self.tasks.append(task)
        return True

    def remove_task(self, task_number):
        """Удаляет задачу по номеру (нумерация с 1)."""
        index = self._task_index(task_number)
        if index is None:
            return False
        removed = self.tasks.pop(index)
        print(f"Задача «{removed.title}» удалена из проекта.")
        return True

    def _task_index(self, task_number):
        """Проверяет номер задачи и возвращает индекс или None."""
        if not isinstance(task_number, int):
            print("Ошибка: номер задачи должен быть целым числом.")
            return None
        if task_number < 1 or task_number > len(self.tasks):
            print(f"Ошибка: задачи с номером {task_number} не существует.")
            return None
        return task_number - 1

    def show_all_tasks(self):
        """Показывает все задачи проекта."""
        self._show_tasks("Все задачи проекта", self.tasks)
        if not self.tasks:
            print("В проекте пока нет задач.")

    def show_pending_tasks(self):
        """Показывает невыполненные задачи проекта."""
        pending = [task for task in self.tasks if not task.is_done]
        self._show_tasks("Невыполненные задачи проекта", pending)
        if not pending:
            print("Невыполненных задач нет.")

    def show_completed_tasks(self):
        """Показывает выполненные задачи проекта."""
        completed = [task for task in self.tasks if task.is_done]
        self._show_tasks("Выполненные задачи проекта", completed)
        if not completed:
            print("Выполненных задач нет.")

    def _show_tasks(self, header, tasks):
        """Печатает заголовок и пронумерованный список задач."""
        print(f"{header} «{self.name}»:")
        for number, task in enumerate(tasks, start=1):
            print(f"  {number}. {task.display_info()}")

    def completion_percent(self):
        """Возвращает процент выполненных задач (0, если задач нет)."""
        if not self.tasks:
            return 0
        done_count = sum(1 for task in self.tasks if task.is_done)
        return round(done_count * 100 / len(self.tasks))


class User:
    """Пользователь приложения, который хранит свои проекты."""

    def __init__(self, name, email):
        self.name = name
        self.email = email
        self.projects = []

    def create_project(self, name, description):
        """Создаёт новый проект, добавляет его пользователю и возвращает его."""
        project = Project(name, description)
        self.projects.append(project)
        return project

    def add_project(self, project):
        """Добавляет существующий проект. Другие значения не принимаются."""
        if not isinstance(project, Project):
            print("Ошибка: пользователю можно добавить только объект Project.")
            return False
        self.projects.append(project)
        return True

    def show_projects(self):
        """Показывает проекты пользователя."""
        print(f"Проекты пользователя {self.name}:")
        if not self.projects:
            print("  Проектов пока нет.")
            return
        for number, project in enumerate(self.projects, start=1):
            print(f"  {number}. {project.name} — {project.description}")

    def get_project(self, project_number):
        """Возвращает проект по номеру (нумерация с 1) или None."""
        if not isinstance(project_number, int):
            print("Ошибка: номер проекта должен быть целым числом.")
            return None
        if project_number < 1 or project_number > len(self.projects):
            print(f"Ошибка: проекта с номером {project_number} не существует.")
            return None
        return self.projects[project_number - 1]


if __name__ == "__main__":
    # Демонстрационный сценарий из architecture.md
    user = User("Сергей", "sergey@example.com")

    project = user.create_project(
        "Запуск продаж коннекторов",
        "Выход на рынок с новой линейкой коннекторов",
    )

    project.add_task(Task("Подготовить прайс", "Собрать актуальные цены", "05.12.2026", "высокий"))
    project.add_task(Task("Позвонить строительной базе", "Обсудить условия поставки", "07.12.2026", "средний"))
    project.add_task(Task("Отправить коммерческое предложение", "Отправить КП клиенту", "10.12.2026", "низкий"))

    print("=" * 60)
    print(f"Пользователь: {user.name} ({user.email})")
    user.show_projects()
    print("=" * 60)

    project.show_all_tasks()
    print("=" * 60)

    first_task = project.tasks[0]
    first_task.mark_as_done()
    print(f"Задача «{first_task.title}» отмечена выполненной.")
    print("=" * 60)

    project.show_completed_tasks()
    print("-" * 60)
    project.show_pending_tasks()
    print("=" * 60)

    print(f"Процент выполнения проекта «{project.name}»: {project.completion_percent()}%")
