import requests
import time
import os
from docx import Document

BASE_URL = "http://localhost:8000"
EXPORT_URL = f"{BASE_URL}/public/report/export"
STATUS_URL = f"{BASE_URL}/public/report/status"


def create_test_docx(filename):
    try:
        doc = Document()
        doc.add_heading('Тестовый документ для анализа текста', 0)

        doc.add_paragraph('Мама мыла раму. Кошки бежали по крышам быстро и красиво.')
        doc.add_paragraph('Проверка работы Celery воркера и интеграции с Redis.')
        doc.add_paragraph('Этот файл был создан автоматически для диагностики системы.')

        doc.save(filename)
        print(f"[+] Тестовый файл создан: {filename}")
    except Exception as e:
        print(f"[-] Ошибка при создании файла: {e}")


def run_test():
    print("\n🚀 ЗАПУСК ТЕСТА: Отправка DOCX на анализ\n" + "=" * 40)

    test_file = "test_check.docx"
    create_test_docx(test_file)

    # 1. Отправляем файл
    print("[*] Шаг 1: Отправка файла в FastAPI...")
    try:
        with open(test_file, "rb") as f:
            files = {"file": (test_file, f, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
            response = requests.post(EXPORT_URL, files=files)

        if response.status_code != 200:
            print(f"[-] Ошибка API: {response.text}")
            return

        task_id = response.json().get("task_id")
        print(f"[+] Файл принят! Task ID: {task_id}")

    except Exception as e:
        print(f"[-] Ошибка связи: {e}")
        return

    print("[*] Шаг 2: Ожидание обработки воркером...")
    start_time = time.time()

    while True:
        try:
            res = requests.get(f"{STATUS_URL}/{task_id}").json()
            status = res.get("status")
            elapsed = int(time.time() - start_time)

            print(f"    > [{elapsed}s] Статус: {status}")

            if status in ["SUCCESS", "Completed"]:
                print(f"\n УСПЕХ! Отчет сформирован.")
                print(f" Ссылка на результат: {res.get('result')}")
                break
            elif status == "FAILURE":
                print(f"\n ОШИБКА: Воркер не смог обработать файл.")
                break

            if elapsed > 60:
                print("\n ТАЙМ-АУТ: Воркер молчит слишком долго.")
                break

            time.sleep(2)
        except Exception as e:
            print(f"[-] Ошибка проверки: {e}")
            break

    # 3. Чистка
    if os.path.exists(test_file):
        os.remove(test_file)
        print(f"\n[+] Временный файл {test_file} удален.")


if __name__ == "__main__":
    run_test()