import requests

def send_application(name, phone, comment, settings_obj):
    token, chat = settings_obj.telegram_token, settings_obj.telegram_chat_id
    if not token or not chat:
        return False
    text = f'🔔 Обратный звонок (balkonika.by)\n👤 Имя: {name or "—"}\n📞 Телефон: {phone}'
    if comment:
        text += f'\n💬 {comment}'
    try:
        requests.post(f'https://api.telegram.org/bot{token}/sendMessage',
                      json={'chat_id': chat, 'text': text}, timeout=10)
        return True
    except Exception:
        return False