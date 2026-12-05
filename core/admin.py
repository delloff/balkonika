from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import (BeforeAfter, CallbackRequest, GalleryCategory, GalleryImage,
                     Page, PriceBalcon, PriceExtra, PriceLoggia, PriceOther, Review, Service,
                     ServiceCategory, SiteSettings, VisitStat)


@admin.register(SiteSettings)
class SiteSettingsAdmin(ModelAdmin):
    list_display = ('phone', 'phone2', 'email', 'work_time')


@admin.register(Page)
class PageAdmin(ModelAdmin):
    list_display = ('title', 'slug', 'show_in_menu', 'menu_order', 'published')
    list_editable = ('show_in_menu', 'menu_order', 'published')
    list_filter = ('published', 'show_in_menu')
    search_fields = ('title',)
    prepopulated_fields = {'slug': ('title',)}


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(ModelAdmin):
    list_display = ('name', 'slug', 'icon', 'order')
    list_editable = ('order',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Service)
class ServiceAdmin(ModelAdmin):
    list_display = ('title', 'category','show_on_home', 'order', 'published')
    list_editable = ('order', 'show_on_home', 'published')
    list_filter = ('published', 'show_on_home', 'category')
    search_fields = ('title',)
    prepopulated_fields = {'slug': ('title',)}


@admin.register(PriceOther)
class PriceOtherAdmin(ModelAdmin):
    list_display = ('name', 'price', 'unit', 'order', 'published')
    list_editable = ('price', 'unit', 'order', 'published')


@admin.register(GalleryCategory)
class GalleryCategoryAdmin(ModelAdmin):
    list_display = ('name', 'slug', 'order')
    list_editable = ('order',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(GalleryImage)
class GalleryImageAdmin(ModelAdmin):
    list_display = ('title', 'category', 'order')
    list_editable = ('category', 'order')
    list_filter = ('category',)


@admin.register(BeforeAfter)
class BeforeAfterAdmin(ModelAdmin):
    list_display = ('title', 'order', 'published')
    list_editable = ('order', 'published')
    list_filter = ('published',)


@admin.register(Review)
class ReviewAdmin(ModelAdmin):
    list_display = ('name', 'meta', 'order', 'published')
    list_editable = ('meta', 'order', 'published')
    list_filter = ('published',)
    search_fields = ('name',)


@admin.register(CallbackRequest)
class CallbackRequestAdmin(ModelAdmin):
    list_display = ('phone', 'name', 'comment', 'created_at', 'processed')
    list_editable = ('processed',)
    list_filter = ('processed',)
    readonly_fields = ('name', 'phone', 'comment', 'created_at')


@admin.register(VisitStat)
class VisitStatAdmin(ModelAdmin):
    list_display = ('date', 'path', 'views')
    list_filter = ('date',)


@admin.register(PriceBalcon)
class PriceBalconAdmin(ModelAdmin):
    list_display = ('name', 'price_base', 'price_per_m', 'row_type', 'published', 'order')
    list_editable = ('price_base', 'price_per_m', 'row_type', 'order', 'published')
    list_filter = ('published',)
    search_fields = ('name',)


@admin.register(PriceLoggia)
class PriceLoggiaAdmin(ModelAdmin):
    list_display = ('name', 'price_base', 'price_per_m', 'row_type', 'published', 'order')
    list_editable = ('price_base', 'price_per_m', 'row_type', 'order', 'published')
    list_filter = ('published',)
    search_fields = ('name',)


@admin.register(PriceExtra)
class PriceExtraAdmin(ModelAdmin):
    list_display = ('name', 'price_unit', 'published', 'order')
    list_editable = ('price_unit', 'order', 'published')
    list_filter = ('published',)
    search_fields = ('name',)