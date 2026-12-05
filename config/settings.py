import os
from pathlib import Path

import dj_database_url
from django.urls import reverse_lazy
from django.templatetags.static import static

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-balkonika-local-dev-key'
DEBUG = os.environ.get('DJANGO_DEBUG', 'True') == 'True'
ALLOWED_HOSTS = ['.onrender.com', 'localhost', '127.0.0.1']
LOCALE_PATHS = [BASE_DIR / 'locale']

INSTALLED_APPS = [
    'unfold',          # должен стоять ПЕРЕД django.contrib.admin
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'core',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',   # ← WhiteNoise для статики на Render
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'core.middleware.StatsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'core.context_processors.site_data',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

DATABASES = {
    'default': dj_database_url.config(
        default='sqlite:///db.sqlite3',
        conn_max_age=600
    )
}

AUTH_PASSWORD_VALIDATORS = []

LANGUAGE_CODE = 'ru'
TIME_ZONE = 'Europe/Minsk'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / 'staticfiles'
MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ============================================================
# UNFOLD — оформление и меню админки «БАЛКОНИКА CMS»
# ============================================================
UNFOLD = {
    'SITE_TITLE': 'БАЛКОНИКА CMS',
    'SITE_HEADER': 'БАЛКОНИКА CMS',
    'SITE_URL': '/',
    'SITE_ICON': lambda request: static('images/logo.png'),
    'SHOW_HISTORY': True,
    'SHOW_VIEW_ON_SITE': True,

    'STYLES': [
        lambda request: static('css/unfold_custom.css'),
    ],
    'SCRIPTS': [
        lambda request: static('js/unfold_custom.js'),
    ],

    'COLORS': {
        'primary': {
            '50': '#eef1ff', '100': '#e0e5ff', '200': '#c6cdff', '300': '#a2adff',
            '400': '#7b87ff', '500': '#465fff', '600': '#3c50f5', '700': '#3040e0',
            '800': '#2836b8', '900': '#24308f', '950': '#1a2160',
        },
        'base': {
            '50': '#f1f2f4',
            '100': '#e8eaf0',
            '200': '#d8dce4',
            '300': '#b9c0cc',
            '400': '#939cab',
            '500': '#788292',
            '600': '#5f6877',
            '700': '#4b525d',
            '800': '#2a2b2a',
            '900': '#171817',
            '950': '#171817',
        },
    },

    'SIDEBAR': {
        'show_search': True,
        'show_all_applications': False,
        'navigation': [
            {'title': 'Пользователи и группы', 'separator': True, 'items': [
                {'title': 'Пользователи', 'icon': 'person', 'link': reverse_lazy('admin:auth_user_changelist')},
                {'title': 'Группы', 'icon': 'group', 'link': reverse_lazy('admin:auth_group_changelist')},
            ]},
            {'title': 'Страницы', 'separator': True, 'items': [
                {'title': 'Категории услуг', 'icon': 'category', 'link': reverse_lazy('admin:core_servicecategory_changelist')},
                {'title': 'Услуги', 'icon': 'home_repair_service', 'link': reverse_lazy('admin:core_service_changelist')},
                {'title': 'Галерея: рубрики', 'icon': 'photo_library', 'link': reverse_lazy('admin:core_gallerycategory_changelist')},
                {'title': 'Инфо', 'icon': 'article', 'link': reverse_lazy('admin:core_page_changelist')},
            ]},
            {'title': 'Прайс', 'separator': True, 'items': [
                {'title': 'Балкон', 'icon': 'balcony', 'link': reverse_lazy('admin:core_pricebalcon_changelist')},
                {'title': 'Лоджия', 'icon': 'window', 'link': reverse_lazy('admin:core_priceloggia_changelist')},
                {'title': 'Допы', 'icon': 'add_box', 'link': reverse_lazy('admin:core_priceextra_changelist')},
                {'title': 'Прочее', 'icon': 'more_horiz', 'link': reverse_lazy('admin:core_priceother_changelist')},
            ]},
            {'title': 'Содержимое сайта', 'separator': True, 'items': [
                {'title': 'Отзывы', 'icon': 'rate_review', 'link': reverse_lazy('admin:core_review_changelist')},
            ]},
            {'title': 'Фото', 'separator': True, 'items': [
                {'title': 'Галерея', 'icon': 'image', 'link': reverse_lazy('admin:core_galleryimage_changelist')},
                {'title': 'Слайдеры', 'icon': 'compare', 'link': reverse_lazy('admin:core_beforeafter_changelist')},
            ]},
            {'title': 'Заявки и статистика', 'separator': True, 'items': [
                {'title': 'Заявки с сайта', 'icon': 'call', 'link': reverse_lazy('admin:core_callbackrequest_changelist')},
                {'title': 'Статистика посещений', 'icon': 'monitoring', 'link': reverse_lazy('admin:core_visitstat_changelist')},
            ]},
            {'title': 'Настройки', 'separator': True, 'items': [
                {'title': 'Настройки сайта', 'icon': 'settings', 'link': reverse_lazy('admin:core_sitesettings_changelist')},
            ]},
        ],
    },
}