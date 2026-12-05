import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User

username = 'superadmin'  # Новое имя, чтобы точно не было конфликтов
email = 'aal.daniloff@gmail.com'
password = 'Balkonika#Secure2026!'  # Сложный пароль: буквы, цифры, спецсимволы

user = User.objects.filter(username=username).first()
if user:
    user.set_password(password)
    user.save()
    print(f"🔄 Пароль для '{username}' обновлён!")
else:
    User.objects.create_superuser(username, email, password)
    print(f"✅ Суперпользователь '{username}' создан!")

print(f"Логин: {username}")
print(f"Пароль: {password}")