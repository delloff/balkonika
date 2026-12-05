from django.db import models


class SiteSettings(models.Model):
    phone = models.CharField('Телефон (для ссылки)', max_length=20, default='+375291234567')
    phone_display = models.CharField('Телефон (для показа)', max_length=30, default='+375 (29) 123-45-67')
    phone2 = models.CharField('Телефон 2 (для ссылки)', max_length=20, blank=True, default='+375331234567')
    phone2_display = models.CharField('Телефон 2 (для показа)', max_length=30, blank=True, default='+375 (33) 123-45-67')
    email = models.CharField('Email', max_length=100, blank=True, default='info@balkonika.by')
    address = models.CharField('Адрес', max_length=200, blank=True, default='г. Минск')
    work_time = models.CharField('Режим работы', max_length=100, default='Пн-Сб 9:00-19:00')
    telegram_token = models.CharField('Токен Telegram-бота', max_length=100, blank=True)
    telegram_chat_id = models.CharField('Ваш chat_id', max_length=50, blank=True)

    class Meta:
        verbose_name = 'Настройки сайта'
        verbose_name_plural = 'Настройки сайта'

    def __str__(self):
        return 'Настройки сайта'

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class Page(models.Model):
    title = models.CharField('Заголовок', max_length=200)
    slug = models.SlugField('URL', unique=True)
    content = models.TextField('Содержимое', blank=True)
    show_in_menu = models.BooleanField('Показывать в меню', default=True)
    menu_order = models.IntegerField('Порядок в меню', default=0)
    published = models.BooleanField('Опубликовано', default=True)
    updated = models.DateTimeField('Обновлено', auto_now=True)

    class Meta:
        verbose_name = 'Информация'
        verbose_name_plural = 'Информация'

    def __str__(self):
        return self.title


class ServiceCategory(models.Model):
    name = models.CharField('Название', max_length=100)
    slug = models.SlugField('URL', unique=True)
    icon = models.CharField('Иконка (эмодзи)', max_length=10, blank=True)
    description = models.CharField('Короткое описание', max_length=200, blank=True)
    order = models.IntegerField('Порядок', default=0)

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ('order', 'id')

    def __str__(self):
        return self.name


class Service(models.Model):
    category = models.CharField('Раздел', max_length=100, default='Отделка балконов')
    title = models.CharField('Название', max_length=200)
    slug = models.SlugField('URL', unique=True)
    short = models.CharField('Краткое описание', max_length=300)
    content = models.TextField('Полное описание', blank=True)
    image = models.ImageField('Фото', upload_to='services/', blank=True)
    show_on_home = models.BooleanField('Показывать на главной', default=False)
    order = models.IntegerField('Порядок', default=0)
    published = models.BooleanField('Опубликовано', default=True)

    class Meta:
        verbose_name = 'Услуга'
        verbose_name_plural = 'Услуги'
        ordering = ('order', 'id')

    def __str__(self):
        return self.title

    @property
    def category_slug(self):
        cat = ServiceCategory.objects.filter(name=self.category).first()
        return cat.slug if cat else ''

    @property
    def price_from(self):
        target = PRICE_MAP.get(self.title)
        if not target:
            return ''
        d = get_price_dict()
        if target == '@min_work':
            return f'от {d["min_work"]} BYN' if d.get('min_work') else ''
        key = target.lower()
        if key in d['extras']:
            return f'от {d["extras"][key]} BYN'
        if key in d['other']:
            p, unit = d['other'][key]
            return f'от {p} {unit}'
        prices = [p for p in (d['balcon'].get(key), d['loggia'].get(key)) if p is not None]
        return f'от {min(prices)} BYN' if prices else ''



class GalleryCategory(models.Model):
    name = models.CharField('Название', max_length=100)
    slug = models.SlugField('URL', unique=True)
    order = models.IntegerField('Порядок', default=0)

    class Meta:
        verbose_name = 'Фото'
        verbose_name_plural = 'Фото'
        ordering = ('order', 'id')

    def __str__(self):
        return self.name


class GalleryImage(models.Model):
    image = models.ImageField('Фото', upload_to='gallery/')
    category = models.CharField('Рубрика фото', max_length=100, blank=True, default='')
    title = models.CharField('Подпись', max_length=200, blank=True)
    order = models.IntegerField('Порядок', default=0)

    class Meta:
        verbose_name = 'Фото'
        verbose_name_plural = 'Галерея'
        ordering = ('order', 'id')

    def __str__(self):
        return self.title or f'Фото #{self.id}'


class BeforeAfter(models.Model):
    title = models.CharField('Подпись', max_length=200, blank=True)
    before = models.ImageField('Фото ДО', upload_to='before_after/')
    after = models.ImageField('Фото ПОСЛЕ', upload_to='before_after/')
    order = models.IntegerField('Порядок', default=0)
    published = models.BooleanField('Опубликовано', default=True)

    class Meta:
        verbose_name = 'Слайдер до/после'
        verbose_name_plural = 'Слайдеры до/после'
        ordering = ('order', 'id')

    def __str__(self):
        return self.title or 'До/после'


class CallbackRequest(models.Model):
    name = models.CharField('Имя', max_length=100, blank=True)
    phone = models.CharField('Телефон', max_length=30)
    comment = models.TextField('Комментарий', blank=True)
    created_at = models.DateTimeField('Когда', auto_now_add=True)
    processed = models.BooleanField('Обработано', default=False)

    class Meta:
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки (обратный звонок)'
        ordering = ('-created_at',)

    def __str__(self):
        return f'{self.phone} ({self.created_at:%d.%m %H:%M})'


class VisitStat(models.Model):
    date = models.DateField('Дата')
    path = models.CharField('Страница', max_length=200)
    views = models.IntegerField('Просмотры', default=0)

    class Meta:
        verbose_name = 'Посещение'
        verbose_name_plural = 'Статистика посещений'
        unique_together = ('date', 'path')
        ordering = ('-date', 'path')

    def __str__(self):
        return f'{self.date} {self.path} — {self.views}'


class PriceBalcon(models.Model):
    name = models.CharField('Наименование', max_length=200)
    price_base = models.IntegerField('Цена базовая', default=0)
    price_per_m = models.IntegerField('Цена за 1 м длины', default=0)
    row_type = models.CharField('Калькулятор', max_length=10, choices=(
        ('work', 'Вид работ'),
        ('glazing', 'Вид остекления'),
        ('extra', 'Доп. работа'),
        ), default='work')
    published = models.BooleanField('Опубликовано', default=True)
    order = models.IntegerField('Порядок', default=0)

    class Meta:
        verbose_name = 'Прайс: балкон'
        verbose_name_plural = 'Прайс: балкон'
        ordering = ('order', 'id')

    def __str__(self):
        return self.name


class PriceLoggia(models.Model):
    name = models.CharField('Наименование', max_length=200)
    price_base = models.IntegerField('Цена базовая', default=0)
    price_per_m = models.IntegerField('Цена за 1 м длины', default=0)
    row_type = models.CharField('Калькулятор', max_length=10, choices=(
        ('work', 'Вид работ'),
        ('glazing', 'Вид остекления'),
        ('extra', 'Доп. работа'),
        ), default='work')
    published = models.BooleanField('Опубликовано', default=True)
    order = models.IntegerField('Порядок', default=0)

    class Meta:
        verbose_name = 'Прайс: лоджия'
        verbose_name_plural = 'Прайс: лоджия'
        ordering = ('order', 'id')

    def __str__(self):
        return self.name


class PriceExtra(models.Model):
    name = models.CharField('Наименование', max_length=200)
    price_base = models.IntegerField('Цена базовая', default=0)
    price_unit = models.IntegerField('Цена за 1 единицу', default=0)
    published = models.BooleanField('Опубликовано', default=True)
    order = models.IntegerField('Порядок', default=0)

    class Meta:
        verbose_name = 'Прайс: допы'
        verbose_name_plural = 'Прайс: допы'
        ordering = ('order', 'id')

    def __str__(self):
        return self.name


class PriceOther(models.Model):
    name = models.CharField('Наименование', max_length=200)
    price = models.IntegerField('Цена', default=0)
    unit = models.CharField('Единица', max_length=20, default='BYN')
    published = models.BooleanField('Опубликовано', default=True)
    order = models.IntegerField('Порядок', default=0)

    class Meta:
        verbose_name = 'Прайс: прочее'
        verbose_name_plural = 'Прайс: прочее'
        ordering = ('order', 'id')

    def __str__(self):
        return self.name

    

class Review(models.Model):
    name = models.CharField('Имя', max_length=100)
    meta = models.CharField('Подпись (район · работа)', max_length=200, blank=True)
    text = models.TextField('Текст отзыва')
    order = models.IntegerField('Порядок', default=0)
    published = models.BooleanField('Опубликовано', default=True)

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ('order', 'id')

    def __str__(self):
        return self.name

    @property
    def initials(self):
        return ''.join(p[0] for p in self.name.split())[:2].upper()

# ------------------------------------------------------------------
# Единый источник цен: услуга -> строка прайса
# ------------------------------------------------------------------
PRICE_MAP = {
    'теплое остекление ПВХ': 'теплое остекление ПВХ',
    'Раздвижные рамы алюминий': 'раздвижные рамы алюминий',
    'Раздвижные рамы ОТК': 'раздвижные рамы ОТК',
    'Французские рамы': 'французские рамы',
    'Вынос рамы': 'вынос рамы наружу',
    'Крыши на балкон': 'козырек',
    'Натуральное дерево': 'дерево',
    'Натуральная пробка': 'пробка',
    'Натуральный бамбук': 'бамбук',
    'Наружная обшивка': 'наружная обшивка',
    'Укрепление под раму': 'укрепление под раму',
    'Покраска': 'покраска',
    'Ламинат': 'ламинат',
    'Вагонка': 'вагонка',
    'ЛДСП': 'ЛДСП',
    'Блок-хаус': 'блок-хаус',
    'Декоративный камень': 'декоративный камень',
    'Декоративный кирпич': 'декоративный кирпич',
    'Декоративная штукатурка': 'декоративная штукатурка',
    'Внутренняя отделка': '@min_work',
    'Утепление балкона': 'утепление балкона',
    'Присоединение лоджии': 'объединение с комнатой',
    'Шкафы на балкон': 'шкаф',
}

from django.core.cache import cache
from django.db.models.signals import post_save, post_delete


def get_price_dict():
    d = cache.get('price_dict')
    if d is None:
        balcon = {r.name.lower(): r.price_base for r in PriceBalcon.objects.filter(published=True)}
        loggia = {r.name.lower(): r.price_base for r in PriceLoggia.objects.filter(published=True)}
        extras = {r.name.lower(): r.price_unit for r in PriceExtra.objects.filter(published=True)}
        other = {r.name.lower(): (r.price, r.unit) for r in PriceOther.objects.filter(published=True)}
        work = [r.price_base for r in PriceBalcon.objects.filter(published=True, row_type='work')] + \
               [r.price_base for r in PriceLoggia.objects.filter(published=True, row_type='work')]
        d = {'balcon': balcon, 'loggia': loggia, 'extras': extras, 'other': other,
             'min_work': min(work) if work else None}
        cache.set('price_dict', d, 300)
    return d


def _invalidate_price_cache(sender, **kwargs):
    cache.delete('price_dict')


for _M in (PriceBalcon, PriceLoggia, PriceExtra, PriceOther):
    post_save.connect(_invalidate_price_cache, sender=_M)
    post_delete.connect(_invalidate_price_cache, sender=_M)