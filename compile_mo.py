import polib
po = polib.pofile('locale/ru/LC_MESSAGES/django.po')
po.save_as_mofile('locale/ru/LC_MESSAGES/django.mo')
print('Перевод скомпилирован!')