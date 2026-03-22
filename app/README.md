# Async Text Analyzer

Это мой небольшой проект для анализа текста.  
Сервис принимает файл, обрабатывает текст и возвращает отчет в Excel.

## Что умеет

- принимает `.txt` и `.docx` файлы  
- приводит слова к начальной форме  
- пытается определить часть речи  
- убирает лишние слова (предлоги, союзы и т.д.)  
- делает отчет в `.xlsx`  

## Стек

- FastAPI  
- Celery + Redis  
- pymorphy3  
- pandas  
- python-docx  
- Docker  

## Как запустить

1. Клонировать репозиторий:

```bash
    git clone https://github.com/Voppor41/Kaspersky_test_task.git
    cd app

```` 

## Запуск

Запустить через Docker:

```bash
  docker-compose up -d --build
````

После этого:

* API: [http://localhost:8000](http://localhost:8000)
* Swagger: [http://localhost:8000/docs](http://localhost:8000/docs)


## Тест

Есть файл `check_task.py`, можно проверить работу сервиса.

### Что делает

* создает тестовый `.docx`
* отправляет его в API
* ждет результат
* выводит путь к файлу

### Запуск

```bash
  pip install python-docx requests
  python check_task.py
```


## Структура проекта

* `api/` — обработка запросов
* `tasks/` — логика анализа
* `infra/` — настройки Celery и Redis
* `reports/` — готовые отчеты
* `temp_uploads/` — загруженные файлы


## Отчет

В Excel файле есть:

* Словоформа — слово из текста
* Кол-во во всём документе
* Кол-во в каждой из строк


