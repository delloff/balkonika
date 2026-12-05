from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from .models import (BeforeAfter, CallbackRequest, GalleryCategory, GalleryImage, Page,
                     PriceBalcon, PriceLoggia, PriceExtra, Review, Service,
                     ServiceCategory, SiteSettings)
from .telegram_utils import send_application


def home(request):
    calc_data = {
        'balcon': [{'name': i.name, 'base': i.price_base, 'per_m': i.price_per_m, 'type': i.row_type}
                   for i in PriceBalcon.objects.filter(published=True)],
        'loggia': [{'name': i.name, 'base': i.price_base, 'per_m': i.price_per_m, 'type': i.row_type}
                   for i in PriceLoggia.objects.filter(published=True)],
        'extras': [{'name': i.name, 'price': i.price_unit}
                   for i in PriceExtra.objects.filter(published=True)],
    }
    return render(request, 'home.html', {
        'services': Service.objects.filter(published=True, show_on_home=True),
        'home_services': Service.objects.filter(published=True, show_on_home=True),
        'gallery': GalleryImage.objects.all()[:6],
        'before_after': BeforeAfter.objects.filter(published=True).first(),
        'reviews': Review.objects.filter(published=True)[:3],
        'calc_data': calc_data,
    })


def services_list(request):
    categories = []
    for c in ServiceCategory.objects.all():
        categories.append({
            'cat': c,
            'services': Service.objects.filter(category=c.name, published=True),
        })
    return render(request, 'services.html', {'categories': categories})

def services_list(request):
    categories = []
    for c in ServiceCategory.objects.all():
        categories.append({
            'cat': c,
            'services': Service.objects.filter(category=c.name, published=True),
        })
    return render(request, 'services.html', {'categories': categories})

def service_detail(request, cat, slug):
    """Страница конкретной услуги: /<категория>/<услуга>/"""
    category = get_object_or_404(ServiceCategory, slug=cat)
    service = get_object_or_404(Service, slug=slug, category=category.name, published=True)
    return render(request, 'service_detail.html', {'service': service, 'category': category})

def category_or_page(request, slug):
    """Универсальная view: сначала ищет категорию услуг, потом обычную страницу."""
    # 1. Пробуем как категорию услуг
    try:
        category = ServiceCategory.objects.get(slug=slug)
        services = Service.objects.filter(category=category.name, published=True)
        # Если в категории только одна услуга — сразу показываем её страницу
        if services.count() == 1:
            return render(request, 'service_detail.html', {
                'service': services.first(),
                'category': category,
            })
        return render(request, 'category.html', {
            'category': category,
            'services': services,
        })
    except ServiceCategory.DoesNotExist:
        pass

    # 2. Иначе — обычная информационная страница
    page = get_object_or_404(Page, slug=slug, published=True)
    return render(request, 'page.html', {'page': page})


def gallery(request):
    categories = []
    for c in GalleryCategory.objects.all():
        c.photos_count = GalleryImage.objects.filter(category=c.name).count()
        categories.append(c)
    return render(request, 'gallery.html', {
        'images': GalleryImage.objects.all(),
        'categories': categories,
    })

def gallery_category(request, slug):
    category = get_object_or_404(GalleryCategory, slug=slug)
    images = GalleryImage.objects.filter(category=category.name)
    return render(request, 'gallery_category.html', {'category': category, 'images': images})


def prices(request):
    return render(request, 'prices.html', {
        'balcon': PriceBalcon.objects.filter(published=True),
        'loggia': PriceLoggia.objects.filter(published=True),
        'extras': PriceExtra.objects.filter(published=True),
    })


def dynamic_page(request, slug):
    return render(request, 'page.html', {'page': get_object_or_404(Page, slug=slug, published=True)})


@require_POST
def callback(request):
    name = request.POST.get('name', '').strip()
    phone = request.POST.get('phone', '').strip()
    comment = request.POST.get('comment', '').strip()
    ctype = request.POST.get('type', '').strip()
    if ctype:
        comment = (comment + '\n' if comment else '') + 'Тип работ: ' + ctype
    if len(phone) < 5:
        return JsonResponse({'ok': False, 'error': 'Укажите корректный телефон'}, status=400)
    CallbackRequest.objects.create(name=name, phone=phone, comment=comment)
    send_application(name, phone, comment, SiteSettings.load())
    return JsonResponse({'ok': True})


def sitemap(request):
    base = f'{request.scheme}://{request.get_host()}'
    items = [
        ('/', '1.0', 'daily'),
        ('/uslugi/', '0.9', 'weekly'),
        ('/prices/', '0.8', 'monthly'),
        ('/gallery/', '0.8', 'weekly'),
    ]
    for c in ServiceCategory.objects.all():
        items.append((f'/{c.slug}/', '0.9', 'monthly'))
    for s in Service.objects.filter(published=True):
        items.append((f'/{s.category_slug}/{s.slug}/', '0.8', 'monthly'))
    for c in GalleryCategory.objects.all():
        items.append((f'/gallery/{c.slug}/', '0.7', 'monthly'))
    for p in Page.objects.filter(published=True):
        items.append((f'/{p.slug}/', '0.6', 'monthly'))
    xml = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, prio, freq in items:
        xml.append('<url>')
        xml.append(f'<loc>{base}{loc}</loc>')
        xml.append(f'<changefreq>{freq}</changefreq>')
        xml.append(f'<priority>{prio}</priority>')
        xml.append('</url>')
    xml.append('</urlset>')
    return HttpResponse('\n'.join(xml), content_type='application/xml')