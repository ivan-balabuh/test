# Інтеграційне тестування (Lab 4: Integration Testing)

## 1. Мета роботи
Перевірити взаємодію кількох компонентів застосунку під час виконання повного сценарію: обробку HTTP-запитів через тестовий клієнт [Flask](https://flask.palletsprojects.com/), бізнес-логіку, роботу з базою даних [SQLite](https://www.sqlite.org/) та запис/оновлення JSON-файлу у тимчасовій директорії `tmp_path` за допомогою [pytest](https://docs.pytest.org/) (без використання mock-об'єктів для БД та файлової системи та без втручання у робочі дані).

---

## 2. Налаштування середовища та команди запуску
Для роботи використовувалося віртуальне середовище `.venv` та бібліотеки `flask` і `pytest`[cite: 1].

### Основні команди, використані під час виконання роботи:
```bash
# Перехід до директорії лабораторної роботи та встановлення залежностей
cd /Users/admin/Desktop/testing/lab_4/04_integration_testing
/Users/admin/Desktop/testing/.venv/bin/python -m pip install flask pytest

# Запуск усіх інтеграційних тестів
pytest -v

# Запуск окремого тесту
pytest test_app.py::test_create_task_and_missing_title_400 -v
```
## 3. Результати тестування 
![](/lab_4/image.png)