import argparse
import csv
import sys
import requests
from requests.auth import HTTPBasicAuth


def main():
    parser = argparse.ArgumentParser(description="Пакетная загрузка заметок или файлов в CloudBox")
    parser.add_argument("csv_file", help="Путь к CSV-файлу")
    parser.add_argument("--type", choices=["notes", "files"], required=True, help="Тип загружаемых данных")
    parser.add_argument("--server", default="http://127.0.0.1:5000", help="Адрес сервера")
    parser.add_argument("--user", required=True, help="Email пользователя")
    parser.add_argument("--password", required=True, help="Пароль пользователя")
    args = parser.parse_args()

    auth = HTTPBasicAuth(args.user, args.password)
    base_url = args.server.rstrip("/")

    try:
        with open(args.csv_file, newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            if not reader.fieldnames:
                print("Ошибка: CSV-файл не содержит заголовков")
                sys.exit(1)

            for row_num, row in enumerate(reader, start=2):
                try:
                    if args.type == "notes":
                        text = row.get("text", "").strip()
                        address = row.get("address", "").strip()
                        if not text or not address:
                            print(f"Строка {row_num}: пропущено поле text или address")
                            continue
                        payload = {"text": text, "address": address}
                        resp = requests.post(f"{base_url}/api/notes", json=payload, auth=auth, timeout=10)
                        if resp.status_code == 201:
                            print(f"Строка {row_num}: заметка создана (id={resp.json().get('note_id')})")
                        else:
                            print(f"Строка {row_num}: ошибка {resp.status_code} - {resp.json().get('message', resp.text)}")

                    elif args.type == "files":
                        file_path = row.get("file_path", "").strip()
                        if not file_path:
                            print(f"Строка {row_num}: пропущено поле file_path")
                            continue
                        try:
                            with open(file_path, "rb") as f:
                                files = {"file": (file_path.split("/")[-1], f)}
                                resp = requests.post(f"{base_url}/api/files/upload", files=files, auth=auth, timeout=30)
                                if resp.status_code == 200:
                                    print(f"Строка {row_num}: файл загружен (id={resp.json().get('file_id')})")
                                else:
                                    print(f"Строка {row_num}: ошибка {resp.status_code} - {resp.json().get('message', resp.text)}")
                        except FileNotFoundError:
                            print(f"Строка {row_num}: файл не найден: {file_path}")
                        except Exception as e:
                            print(f"Строка {row_num}: ошибка при загрузке файла: {str(e)}")

                except requests.exceptions.RequestException as e:
                    print(f"Строка {row_num}: сетевая ошибка: {str(e)}")

    except FileNotFoundError:
        print(f"CSV-файл не найден: {args.csv_file}")
        sys.exit(1)
    except Exception as e:
        print(f"Ошибка чтения CSV: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()