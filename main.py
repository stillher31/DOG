random_task_generator/
├── models.py          # Модель Task и классы-наследники (ООП)
├── factory.py         # Паттерн Factory (TaskFactory)
├── manager.py         # Управление задачами, очередь истории, JSON
├── view.py            # Консольный ввод/вывод с валидацией
├── main.py            # Точка входа (контроллер)
├── history.json       # Файл для сохранения истории (создаётся автоматически)
├── .gitignore
└── README.md
from abc import ABC, abstractmethod


class Task(ABC):
    """Абстрактный базовый класс задачи (инкапсуляция, полиморфизм)"""

    def __init__(self, description, difficulty):
        self._description = description.strip()
        self._difficulty = self._validate_difficulty(difficulty)

    @staticmethod
    def _validate_difficulty(difficulty):
        """Валидация сложности"""
        if difficulty not in ["Лёгкая", "Средняя", "Сложная"]:
            raise ValueError("Сложность должна быть: Лёгкая, Средняя или Сложная")
        return difficulty

    def get_description(self):
        return self._description

    def get_difficulty(self):
        return self._difficulty

    def get_type(self):
        return self._get_type_name()

    @abstractmethod
    def _get_type_name(self):
        pass

    def to_dict(self):
        return {
            "description": self._description,
            "type": self.get_type(),
            "difficulty": self._difficulty
        }

    @classmethod
    def from_dict(cls, data):
        """Восстановление задачи из словаря (фабричный метод)"""
        from factory import TaskFactory
        return TaskFactory.create_task(
            task_type=data["type"],
            description=data["description"],
            difficulty=data["difficulty"]
        )

    def __str__(self):
        return f"[{self.get_type()}] {self._description} (Сложность: {self._difficulty})"


# Наследование: разные типы задач
class WorkTask(Task):
    def _get_type_name(self):
        return "Работа"


class SportTask(Task):
    def _get_type_name(self):
        return "Спорт"


class StudyTask(Task):
    def _get_type_name(self):
        return "Учёба"
from models import WorkTask, SportTask, StudyTask


class TaskFactory:
    """Фабрика для создания задач разных типов"""

    @staticmethod
    def create_task(task_type, description, difficulty):
        if task_type == "Работа":
            return WorkTask(description, difficulty)
        elif task_type == "Спорт":
            return SportTask(description, difficulty)
        elif task_type == "Учёба":
            return StudyTask(description, difficulty)
        else:
            raise ValueError(f"Неизвестный тип задачи: {task_type}")
import json
import random
from collections import deque
from factory import TaskFactory


class TaskManager:
    """Управление задачами и историей генерации"""

    def __init__(self):
        self._available_tasks = []   # список доступных задач
        self._history = deque()       # очередь истории сгенерированных задач (макс. 20)

    def add_task(self, task):
        self._available_tasks.append(task)

    def remove_task(self, index):
        if 0 <= index < len(self._available_tasks):
            return self._available_tasks.pop(index)
        return None

    def get_all_tasks(self):
        return self._available_tasks.copy()

    def generate_random_task(self):
        """Генерация случайной задачи из доступных"""
        if not self._available_tasks:
            return None
        task = random.choice(self._available_tasks)
        self._add_to_history(task)
        return task

    def _add_to_history(self, task):
        """Добавление задачи в историю (очередь)"""
        self._history.append(task)
        # Ограничиваем историю 20 записями
        if len(self._history) > 20:
            self._history.popleft()

    def get_history(self):
        return list(self._history)

    def filter_by_type(self, task_type):
        return [t for t in self._available_tasks if t.get_type() == task_type]

    def filter_by_difficulty(self, difficulty):
        return [t for t in self._available_tasks if t.get_difficulty() == difficulty]

    def save_history(self, filename="history.json"):
        with open(filename, "w", encoding="utf-8") as f:
            json.dump([t.to_dict() for t in self._history], f, ensure_ascii=False, indent=4)

    def load_history(self, filename="history.json"):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)
                for item in data:
                    task = TaskFactory.create_task(
                        task_type=item["type"],
                        description=item["description"],
                        difficulty=item["difficulty"]
                    )
                    self._add_to_history(task)
        except (FileNotFoundError, json.JSONDecodeError):
            pass  # Если файла нет, просто начинаем с пустой историей
class ConsoleView:
    """Консольный интерфейс с валидацией ввода"""

    @staticmethod
    def show_menu():
        print("\n" + "=" * 50)
        print("🎲 Random Task Generator — Генератор случайных задач")
        print("1. Добавить задачу")
        print("2. Показать все задачи")
        print("3. Удалить задачу")
        print("4. Сгенерировать случайную задачу")
        print("5. Показать историю генерации (очередь)")
        print("6. Фильтр по типу задачи")
        print("7. Фильтр по сложности")
        print("0. Выход")
        print("=" * 50)

    @staticmethod
    def get_task_data():
        """Ввод данных для новой задачи с валидацией"""
        print("\n--- Добавление новой задачи ---")

        # Ввод описания (не пустое)
        while True:
            description = input("Описание задачи: ").strip()
            if description:
                break
            print("❌ Ошибка: описание не может быть пустым!")

        # Ввод типа задачи
        while True:
            print("\nТип задачи:")
            print("1. Работа")
            print("2. Спорт")
            print("3. Учёба")
            type_choice = input("Выберите (1-3): ").strip()
            if type_choice == "1":
                task_type = "Работа"
                break
            elif type_choice == "2":
                task_type = "Спорт"
                break
            elif type_choice == "3":
                task_type = "Учёба"
                break
            else:
                print("❌ Ошибка: выберите 1, 2 или 3!")

        # Ввод сложности
        while True:
            print("\nСложность:")
            print("1. Лёгкая")
            print("2. Средняя")
            print("3. Сложная")
            diff_choice = input("Выберите (1-3): ").strip()
            if diff_choice == "1":
                difficulty = "Лёгкая"
                break
            elif diff_choice == "2":
                difficulty = "Средняя"
                break
            elif diff_choice == "3":
                difficulty = "Сложная"
                break
            else:
                print("❌ Ошибка: выберите 1, 2 или 3!")

        return description, task_type, difficulty

    @staticmethod
    def show_tasks(tasks, title="Список задач"):
        print(f"\n--- {title} ---")
        if not tasks:
            print("Нет задач.")
            return
        for i, task in enumerate(tasks):
            print(f"{i}. {task}")
        print(f"Всего: {len(tasks)} задач")

    @staticmethod
    def get_index(max_idx, action="удаления"):
        while True:
            try:
                idx = int(input(f"Введите индекс задачи для {action} (0-{max_idx-1}): "))
                if 0 <= idx < max_idx:
                    return idx
                print(f"❌ Индекс должен быть от 0 до {max_idx-1}")
            except ValueError:
                print("❌ Введите число!")

    @staticmethod
    def get_filter_type():
        print("\nТип задачи для фильтрации:")
        print("1. Работа")
        print("2. Спорт")
        print("3. Учёба")
        choice = input("Выберите (1-3): ").strip()
        if choice == "1":
            return "Работа"
        elif choice == "2":
            return "Спорт"
        elif choice == "3":
            return "Учёба"
        else:
            print("⚠️ Неверный выбор, показываем все задачи")
            return None

    @staticmethod
    def get_filter_difficulty():
        print("\nСложность для фильтрации:")
        print("1. Лёгкая")
        print("2. Средняя")
        print("3. Сложная")
        choice = input("Выберите (1-3): ").strip()
        if choice == "1":
            return "Лёгкая"
        elif choice == "2":
            return "Средняя"
        elif choice == "3":
            return "Сложная"
        else:
            print("⚠️ Неверный выбор, показываем все задачи")
            return None

    @staticmethod
    def show_message(msg):
        print(f"\n✅ {msg}")

    @staticmethod
    def show_error(msg): print(f"\n❌ {msg}")
from manager import TaskManager
from view import ConsoleView
from factory import TaskFactory


class TaskGeneratorController:
    def __init__(self):
        self.manager = TaskManager()
        self.view = ConsoleView()
        self.load_history()

    def load_history(self):
        self.manager.load_history()
        count = len(self.manager.get_history())
        self.view.show_message(f"Загружено {count} записей истории")

    def save_history(self):
        self.manager.save_history()
        self.view.show_message("История сохранена")

    def run(self):
        while True:
            self.view.show_menu()
            choice = input("Выберите действие: ").strip()

            if choice == "1":
                self._add_task()
            elif choice == "2":
                self._show_all_tasks()
            elif choice == "3":
                self._delete_task()
            elif choice == "4":
                self._generate_task()
            elif choice == "5":
                self._show_history()
            elif choice == "6":
                self._filter_by_type()
            elif choice == "7":
                self._filter_by_difficulty()
            elif choice == "0":
                self.save_history()
                self.view.show_message("До свидания!")
                break
            else:
                self.view.show_error("Неверный пункт меню")

    def _add_task(self):
        description, task_type, difficulty = self.view.get_task_data()
        task = TaskFactory.create_task(task_type, description, difficulty)
        self.manager.add_task(task)
        self.view.show_message(f"Задача добавлена: {task}")

    def _show_all_tasks(self):
        tasks = self.manager.get_all_tasks()
        self.view.show_tasks(tasks)

    def _delete_task(self):
        tasks = self.manager.get_all_tasks()
        if not tasks:
            self.view.show_error("Нет задач для удаления")
            return
        self.view.show_tasks(tasks, "Выберите задачу для удаления")
        idx = self.view.get_index(len(tasks))
        removed = self.manager.remove_task(idx)
        if removed:
            self.view.show_message(f"Удалено: {removed}")

    def _generate_task(self):
        task = self.manager.generate_random_task()
        if task:
            self.view.show_message(f"🎲 Сгенерирована задача:\n   {task}")
        else:
            self.view.show_error("Нет доступных задач. Добавьте хотя бы одну задачу!")

    def _show_history(self):
        history = self.manager.get_history()
        self.view.show_tasks(history, "История сгенерированных задач (очередь, макс. 20)")

    def _filter_by_type(self):
        task_type = self.view.get_filter_type()
        if not task_type:
            self._show_all_tasks()
            return
        filtered = self.manager.filter_by_type(task_type)
        self.view.show_tasks(filtered, f"Задачи типа '{task_type}'")

    def _filter_by_difficulty(self):
        difficulty = self.view.get_filter_difficulty()
        if not difficulty:
            self._show_all_tasks()
            return
        filtered = self.manager.filter_by_difficulty(difficulty)
        self.view.show_tasks(filtered, f"Задачи сложности '{difficulty}'")


if __name__ == "__main__":
    app = TaskGeneratorController()
    app.run()