import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User

username = 'admin'
email = 'aal.daniloff@gmail.com'
password = '562955vl!'  # Замените на свой сложный пароль

if not User.objects.filter(username=username).exists():
    User.objects.create_superuser(username, email, password)
    print(f"✅ Суперпользователь '{username}' успешно создан!")
else:
    print(f"ℹ️ Пользователь '{username}' уже существует.")