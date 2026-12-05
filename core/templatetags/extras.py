from django import template
from django.template.defaultfilters import linebreaks
from django.utils.safestring import mark_safe

register = template.Library()

@register.filter
def smart_content(value):
    """Если в тексте HTML-теги — выводим как HTML, иначе как обычный текст."""
    if not value:
        return ''
    if any(tag in value for tag in ('<p', '<div', '<h', '<ul', '<li', '<img')):
        return mark_safe(value)
    return mark_safe(linebreaks(value))