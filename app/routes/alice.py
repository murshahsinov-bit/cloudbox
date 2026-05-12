from flask import Blueprint, request, jsonify

alice_bp = Blueprint('alice_bp', __name__)


def build_response(text, tts=None, end_session=False, buttons=None):
    response = {
        "version": request.json.get("version", "1.0"),
        "session": request.json.get("session", {}),
        "response": {
            "text": text,
            "end_session": end_session,
        },
    }
    if tts:
        response["response"]["tts"] = tts
    if buttons:
        response["response"]["buttons"] = buttons
    return jsonify(response)


@alice_bp.route('/alice', methods=['POST'])
def webhook():
    data = request.json
    command = data["request"]["original_utterance"].lower().strip()

    # Приветствие
    if any(word in command for word in ["привет", "здравствуй", "запусти навык"]):
        text = (
            "Привет! Я — голосовой помощник CloudBox. "
            "Я могу показать ваши заметки и файлы. "
            "Скажите: 'покажи заметки', 'покажи файлы' или 'что ты умеешь'."
        )
        buttons = [
            {"title": "Что ты умеешь?", "hide": True},
            {"title": "Покажи заметки", "hide": True},
            {"title": "Покажи файлы", "hide": True},
        ]
        return build_response(text, buttons=buttons)

    # Что ты умеешь
    if "что ты умеешь" in command or "помощь" in command:
        text = (
            "Я могу: "
            "1) зачитать последние заметки; "
            "2) перечислить загруженные файлы; "
            "3) подсказать, как загрузить файл. "
            "Скажите, например, 'покажи заметки'."
        )
        return build_response(text)

    # Заметки
    if any(word in command for word in ["заметк", "заметки", "покажи заметк"]):
        import requests
        try:
            resp = requests.get(
                "http://127.0.0.1:5001/api/notes",
                auth=("test@test.ru", "123456"),
                timeout=3
            )
            if resp.status_code == 200:
                notes = resp.json().get("notes", [])
                if notes:
                    note_lines = []
                    for n in notes[:3]:
                        text_part = n["text"][:80] + ("..." if len(n["text"]) > 80 else "")
                        note_lines.append(f"— {text_part} (адрес: {n['address']})")
                    text = "Ваши последние заметки:\n" + "\n".join(note_lines)
                else:
                    text = "У вас пока нет заметок."
            else:
                text = "Не удалось получить заметки."
        except Exception:
            text = "Сервис заметок временно недоступен."
        return build_response(text, buttons=[{"title": "Покажи файлы", "hide": True}])

    # Файлы
    if any(word in command for word in ["файл", "файлы", "покажи файл"]):
        import requests
        try:
            resp = requests.get(
                "http://127.0.0.1:5001/api/files",
                auth=("test@test.ru", "123456"),
                timeout=3
            )
            if resp.status_code == 200:
                files = resp.json().get("files", [])
                if files:
                    file_lines = []
                    for f in files[:5]:
                        size_kb = f["size"] // 1024
                        file_lines.append(f"— {f['original_name']} ({size_kb} КБ)")
                    text = "Ваши последние файлы:\n" + "\n".join(file_lines)
                else:
                    text = "У вас пока нет загруженных файлов."
            else:
                text = "Не удалось получить список файлов."
        except Exception:
            text = "Сервис файлов временно недоступен."
        return build_response(text, buttons=[{"title": "Загрузить файл", "hide": True}])

    # Загрузить файл (подсказка)
    if "загрузи" in command and "файл" in command:
        text = (
            "Чтобы загрузить файл, откройте сайт CloudBox и нажмите кнопку «Загрузить файл». "
            "Вы также можете использовать консольную утилиту."
        )
        return build_response(text)

    # Прощание
    if any(word in command for word in ["спасибо", "хватит", "пока", "выйти"]):
        text = "Всего доброго! Если понадоблюсь, просто скажите «запусти навык CloudBox»."
        return build_response(text, end_session=True)

    # По умолчанию
    text = "Не поняла вас. Скажите «помощь» или «что ты умеешь»."
    return build_response(text)