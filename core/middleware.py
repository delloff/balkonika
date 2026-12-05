class StatsMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        try:
            path = request.path
            ua = request.META.get('HTTP_USER_AGENT', '').lower()
            if (request.method == 'GET' and response.status_code == 200
                    and not path.startswith(('/admin', '/static', '/media', '/callback'))
                    and 'bot' not in ua and 'curl' not in ua):
                from django.db.models import F
                from django.utils import timezone
                from core.models import VisitStat
                stat, created = VisitStat.objects.get_or_create(
                    date=timezone.localdate(), path=path, defaults={'views': 1})
                if not created:
                    VisitStat.objects.filter(pk=stat.pk).update(views=F('views') + 1)
        except Exception:
            pass
        return response