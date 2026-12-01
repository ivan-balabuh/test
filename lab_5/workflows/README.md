# Автоматизація за допомогою GitHub Actions (Lab: GitHub Actions CI/CD)

## 1. Мета роботи
Налаштувати автоматизацію виконання коду, перевірок та тестів за допомогою [GitHub Actions](https://docs.github.com/en/actions) у [GitHub](https://github.com): створити workflow із шаблону, налаштувати ручний запуск (`workflow_dispatch`) із вхідними параметрами та запуск за розкладом (`schedule` / `cron`), додати кілька завдань (`jobs`) і умови виконання (`if`), підключити статус-бейдж у `README.md` та за потреби інтегрувати звіт покриття тестів із [Codecov](https://codecov.io/) через [pytest](https://docs.pytest.org/) і `coverage`.

---

## 2. Налаштування середовища та workflow
Workflow описуються у директорії `.github/workflows/` у форматі YAML, а для локальної перевірки Python-коду та тестів використовується середовище Python із `pytest` і `coverage`.

### Основні команди, використані під час виконання роботи:
```bash
# Перехід до робочої директорії та запуск Python-скрипта
cd /path/to/your/repo
python ./lab.py

# Локальний запуск тестів та перевірка покриття коду
pip install pytest coverage
pytest -v
coverage run -m unittest -v
coverage xml
```
## Результати тестування 
![](./img/10.png)
![](./img/11.png)
![](./img/12.png)
![](./img/13.png)

[![Python application](https://github.com/ivan-balabuh/test/actions/workflows/python-app.yml/badge.svg?branch=main)](https://github.com/ivan-balabuh/test/actions/workflows/python-app.yml)
