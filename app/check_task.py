import requests
import time
import os


BASE_URL = "http://localhost:8000"
UPLOAD_ENDPOINT = "/public/report/export"
STATUS_ENDPOINT = "/public/report/status"
FILE_NAME = "test_text.txt"


def run_diagnostic():
    print("=== ЗАПУСК ДИАГНОСТИКИ СИСТЕМЫ ===")

    # 1. Подготовка файла
    if not os.path.exists(FILE_NAME):
        with open(FILE_NAME, "w", encoding="utf-8") as f:
            f.write("мама мыла раму проверка работы анализатора текста")
        print(f"[+] Создан тестовый файл: {FILE_NAME}")


    try:
        requests.get(BASE_URL, timeout=3)
        print("[+] API доступно.")
    except Exception:
        print("[!] ОШИБКА: API недоступно. Проверь: docker ps")
        return

    # 3. Отправка файла
    print(f"[*] Отправка файла на {UPLOAD_ENDPOINT}...")
    try:
        with open(FILE_NAME, "rb") as f:
            files = {"file": (FILE_NAME, f, "text/plain")}
            response = requests.post(f"{BASE_URL}{UPLOAD_ENDPOINT}", files=files)

        if response.status_code != 200:
            print(f"[!] Ошибка загрузки ({response.status_code}): {response.text}")
            return

        # Пытаемся достать ID задачи
        data = response.json()
        task_id = data if isinstance(data, str) else data.get("task_id")
        if not task_id:
            print(f"[!] В ответе нет task_id: {data}")
            return
        print(f"[+] Файл принят. ID задачи: {task_id}")

    except Exception as e:
        print(f"[!] Критическая ошибка при отправке: {e}")
        return

    # 4. Мониторинг воркера
    print("[*] Ожидаем обработки в Celery (до 30 секунд)...")
    start_time = time.time()

    while time.time() - start_time < 30:
        try:
            res = requests.get(f"{BASE_URL}{STATUS_ENDPOINT}/{task_id}")
            if res.status_code == 200:
                status_data = res.json()
                current_status = status_data.get("status")

                print(f"    > [{int(time.time() - start_time)}с] Статус: {current_status}")

                if current_status == "SUCCESS":
                    print(f"\n[WIN] Задача выполнена!")
                    print(f"      Результат: {status_data.get('result')}")
                    return
                elif current_status == "FAILURE":
                    print(f"\n[FAIL] Воркер упал с ошибкой. Проверь: docker logs app-worker-1")
                    return
            else:
                print(f"    > Ошибка проверки статуса: {res.status_code}")
        except Exception as e:
            print(f"    > Ошибка связи: {e}")

        time.sleep(3)

    print("\n[!] Timeout: Воркер слишком долго думает или завис.")


if __name__ == "__main__":
    run_diagnostic()