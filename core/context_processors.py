from .models import GalleryCategory, Page, Service, ServiceCategory, SiteSettings


def site_data(request):
    nav_categories = []
    for c in ServiceCategory.objects.all():
        nav_categories.append({
            'cat': c,
            'services': Service.objects.filter(category=c.name, published=True),
        })
    return {
        'site': SiteSettings.load(),
        'menu_pages': Page.objects.filter(published=True, show_in_menu=True).order_by('menu_order', 'title'),
        'nav_categories': nav_categories,
        'gallery_cats': GalleryCategory.objects.all(),
    }