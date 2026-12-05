from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path
from django.views.generic import TemplateView

from core import views


urlpatterns = [
    path('admin/', admin.site.urls),
    path('robots.txt', TemplateView.as_view(template_name='robots.txt', content_type='text/plain'), name='robots'),
    path('sitemap.xml', views.sitemap, name='sitemap'),
    path('', views.home, name='home'),
    path('uslugi/', views.services_list, name='services'),
    path('gallery/', views.gallery, name='gallery'),
    path('gallery/<slug:slug>/', views.gallery_category, name='gallery_category'),
    path('prices/', views.prices, name='prices'),
    path('callback/', views.callback, name='callback'),
    path('<slug:cat>/<slug:slug>/', views.service_detail, name='service_detail'),
    path('<slug:slug>/', views.category_or_page, name='category_or_page'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)